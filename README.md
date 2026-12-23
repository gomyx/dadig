# zepid

zepid lints Kubernetes manifests for containers lacking resource limits; without a memory limit, one pod can exhaust its whole node.

It names the exact container, not merely the file.

## Why

Limits are set per container, so a tidy main container can hide an unbounded sidecar or init step in the same pod. Some clusters fill gaps through a LimitRange and others do not, which makes identical YAML behave differently from one namespace to the next.

## Install

```sh
cargo install --locked --path .
```

## Usage

```sh
zepid deploy/
helm template ./chart | zepid -
```

```rust
let report = zepid::lint_str(&yaml)?;
for miss in report.missing() {
    println!("{} {}", miss.container, miss.resource);
}
```

The process ends with 0 for fully limited input, 1 when a limit is absent, and 2 when a document cannot be decoded.

## Options

| Flag | Behaviour |
|------|-----------|
| `--require memory` | Demand only the named resources; default is cpu and memory |
| `--skip-init` | Leave `initContainers` out of the check |
| `--ignore NAME` | Exempt containers with this name |
| `--limitrange FILE` | Treat defaults from a LimitRange as present in its namespace |
| `--quiet` | Print only the summary line |

## Edge cases it handles

- Multi-document streams separated by `---` are checked one object at a time.
- The pod template of a CronJob sits under `spec.jobTemplate.spec.template.spec`, and zepid looks there.
- Objects of kind `List` are unpacked into their items.
- Ephemeral containers are not reported, because Kubernetes does not allow resources to be set on them.

## FAQ

**Why insist on a CPU limit when some teams avoid them?**
Throttling is a fair concern. Pass `--require memory` and CPU is no longer demanded.

**Is a request without a limit acceptable?**
It is still reported. Requests guide scheduling, whereas limits cap consumption.

**Can it lint raw Helm templates?**
Not directly. Render the chart first and feed the result on standard input.

## Limitations

zepid never contacts an API server, so mutating admission webhooks that inject values are unknown to it. Custom resources which create pods through their own operators are skipped. It checks that a limit exists, not that the number is sensible.

Namespace quotas are a separate mechanism and are not evaluated either, so a manifest can pass this lint and still be refused at admission because the namespace has no room left for what it asks, or because a policy there demands stricter figures.

## Example report

```text
deploy/api.yaml Deployment/api  sidecar  missing memory, cpu
deploy/job.yaml CronJob/report  fetch    missing memory
deploy/db.yaml  StatefulSet/db  init-fs  missing cpu
3 containers without full limits
```

## Testing

`cargo test` feeds each workload kind through the linter, along with anchored YAML and an empty document between separators.

## Changelog

- 0.5.0: LimitRange awareness.
- 0.4.0: reads standard input.
- 0.3.0: CronJob templates covered.
