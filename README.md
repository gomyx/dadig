# kulaf

kulaf reads GitLab CI files and reports jobs whose rules can never add them, since the first matching rule alone decides a job's fate.

A dead job looks exactly like a healthy one in the YAML.

## Why

`rules` stop at the first match, so an early broad clause with `when: never` can swallow everything written beneath it. No error is raised; the job simply never appears in any pipeline, and a security scan can vanish that way for months.

## Install

```sh
pip install .
```

## Usage

```sh
kulaf .gitlab-ci.yml
kulaf --var DEPLOY_ENV=staging,prod .gitlab-ci.yml
```

```python
from kulaf import analyze

for job in analyze(".gitlab-ci.yml").unreachable:
    print(job.name, job.reason)
```

You get exit code 0 if each job has some route into a pipeline, 1 if at least one has none, and 2 for YAML that will not load.

## Options

| Option | What it changes |
|--------|-----------------|
| `--var NAME=V1,V2` | Limit a variable to the listed values |
| `--source SRC` | Consider only the given `CI_PIPELINE_SOURCE` values |
| `--no-workflow` | Ignore the top-level `workflow:rules` gate |
| `--job PATTERN` | Analyse matching job names only |
| `--explain` | Show which clause shadows each dead rule |

## Edge cases it handles

- Hidden jobs, whose names begin with a dot, are templates and are never reported on their own.
- With `extends`, a child that declares `rules` replaces the parent's list outright; arrays are not merged.
- `!reference` tags are expanded before conditions are evaluated.
- `workflow:rules` can exclude a pipeline type entirely, which makes jobs written for that type unreachable.

## FAQ

**What happens with `changes:` or `exists:` clauses?**
kulaf assumes they might be either true or false, because it has no commit to compare against.

**Why is my manual job not flagged?**
`when: manual` still places the job in the pipeline; somebody merely has to start it.

**Are included files followed?**
Local includes are resolved from the repository root. Remote and project includes are listed as skipped.

## Limitations

The analysis is deliberately cautious: whenever a condition cannot be decided, the job counts as reachable. Legacy `only` and `except` keywords are not analysed. Variables set in project settings are invisible unless you describe them with `--var`, and complex regular expression comparisons are treated as unknown.

Treat a clean result as the absence of provable dead ends rather than proof that every job will run, since a branch name, tag or commit message can still keep a job out of any particular pipeline.

## Example report

```text
.gitlab-ci.yml: 14 jobs examined
NEVER  nightly-audit   workflow excludes schedule pipelines
NEVER  deploy-canary   rule 2 shadowed by rule 1 (when: never)
2 unreachable jobs
```

## Testing

The suite runs with `pytest`. Each fixture pairs a small pipeline with the exact set of job names expected to be dead, so a change in evaluation order shows up immediately.

## Changelog

- 1.2: `!reference` expansion.
- 1.1: added `--explain`.
- 1.0: rule shadowing and workflow gating.
