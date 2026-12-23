# tidiw

tidiw lists CODEOWNERS patterns that match no tracked file, rules that can never request a review because nothing falls under them.

Renamed a folder? Find out which owners were left pointing at air.

## Why

Ownership rules do not move when code does, and a stale line raises no complaint. The files it used to cover silently fall to an earlier, broader pattern or to nobody, so the right team stops being asked while the file still looks reassuringly complete.

## Install

```sh
npm install --save-dev tidiw
```

## Usage

```sh
npx tidiw
npx tidiw --file .github/CODEOWNERS --shadowed
```

```typescript
import { findDeadPatterns } from "tidiw";

const dead = await findDeadPatterns({ root: "." });
dead.forEach((d) => console.log(d.line, d.pattern));
```

Zero means every rule covers something. One indicates at least one orphan, and two is reserved for a missing CODEOWNERS file or a failed `git` call.

## Options

| Flag | Description |
|------|-------------|
| `--file PATH` | Use a specific CODEOWNERS file |
| `--shadowed` | Also list rules fully overridden by later ones |
| `--dialect NAME` | Choose `github` or `gitlab` syntax |
| `--allow PATTERN` | Keep a placeholder rule that is empty on purpose |
| `--annotate` | Print findings as workflow annotations |

## Edge cases it handles

- A leading slash anchors a pattern to the repository root; without it, a name such as `build/` matches at any depth.
- `docs/*` covers direct children only, so it is orphaned if everything moved into subfolders.
- Under the GitHub dialect, `!` negation and `[ ]` ranges are flagged as unsupported rather than guessed at.
- GitLab section headers like `[Database]` are recognised and not treated as paths.
- Escaped spaces in a path stay part of the pattern.

## FAQ

**Which files count as existing?**
Those returned by `git ls-files`. Build output and ignored directories therefore cannot keep a rule alive.

**Are owner handles verified?**
No, tidiw looks at the left column alone and performs no account lookups.

**My pattern targets an empty directory. Why is it reported?**
Git tracks files rather than folders, so there is nothing there to own.

## Limitations

A rule matching a single leftover file is considered healthy, however outdated it may be. Sparse checkouts still consult the index, but a shallow copy lacking submodules will not see paths inside them. Matching is case-sensitive.

Branch protection settings decide whether an owner's approval is mandatory, and those live outside the repository, so a healthy report says nothing about whether reviews are actually enforced.

## Example report

```text
.github/CODEOWNERS:8   /services/billing/   matches 0 files
.github/CODEOWNERS:15  *.proto              matches 0 files
.github/CODEOWNERS:22  docs/*               matches 0 files
3 orphaned patterns out of 27
```

## Testing

`npm test` builds throwaway repositories and compares tidiw's verdicts with expected line numbers for each dialect.

## Changelog

- 1.3.0: annotation output.
- 1.2.0: shadowed-rule listing.
- 1.1.0: GitLab sections.
