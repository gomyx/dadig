# jalaj

jalaj compares Terraform state files with a saved ledger of serials, flagging resources that changed while the serial did not advance.

Catch a state snapshot whose contents moved but whose counter stayed put.

## Why

Terraform keeps one `serial` per state file, not one per resource, so a hand edit or a clumsy restore can rewrite attributes without touching the number. Anyone who trusts the counter alone will believe two differing snapshots are identical.

## Install

```sh
go install ./cmd/jalaj
```

## Usage

```sh
jalaj record prod.tfstate          # write the baseline ledger
jalaj check prod.tfstate           # compare against it
```

```go
rep, err := jalaj.Check("prod.tfstate", ".jalaj.ledger")
if err != nil {
    log.Fatal(err)
}
fmt.Println(len(rep.Drifted))
```

Exit status is `0` when everything agrees, `1` when drift turns up, and `2` if a file cannot be read or parsed.

## Options

| Flag | Effect |
|------|--------|
| `--ledger PATH` | Where baseline serials and fingerprints live |
| `--ignore-attr NAME` | Leave a noisy attribute out of the hash (repeatable) |
| `--allow-rollback` | Accept a serial lower than the recorded one |
| `--module ADDR` | Restrict the comparison to one module address |
| `--json` | Machine-readable report on standard output |

## Edge cases it handles

- Each resource expanded through `count` or `for_each` is matched on its `index_key`, so a reordered array is not reported as a change.
- A different `lineage` means an unrelated state, which jalaj reports as such instead of listing every resource.
- Data sources (`"mode": "data"`) are skipped, since each refresh may legitimately rewrite them.
- Deposed objects left by `create_before_destroy` are tracked separately from the current instance.

## FAQ

**Does jalaj contact my cloud provider?**
No. It only reads JSON from disk, so it cannot tell you whether real infrastructure still matches the state.

**What about a remote backend?**
Pipe the output of `terraform state pull` into a file and point jalaj at that.

**Are secrets printed?**
Attribute values are hashed for comparison and never appear in the report, only addresses and attribute names.

## Limitations

Only state format version 4 is understood. Encrypted state has to be decrypted first. A change made and then fully reverted between two runs leaves no trace, and the ledger is only as trustworthy as whoever is allowed to overwrite it.

Provider upgrades that migrate the schema of a resource can rewrite many attributes at once, so expect a noisy report after one; record a fresh ledger once you have reviewed those lines and are satisfied that nothing else moved.

## Example report

```text
prod.tfstate serial 48 (ledger 48) lineage ok
DRIFT aws_instance.web[0]: instance_type, tags
DRIFT module.net.aws_route.default: gateway_id
2 drifted, 31 unchanged
```

## Testing

`go test ./...` runs table tests over paired state fixtures, including a reordered `for_each` map and a lowered serial.

## Changelog

- 0.3.0: deposed objects get their own entries.
- 0.2.0: added `--module` filtering.
- 0.1.0: first cut with `record` and `check`.
