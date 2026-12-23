# vocox

vocox finds Go replace directives that point at local directories, targets that are written as filesystem paths and carry no version.

Keep your laptop's folder layout out of the released module.

## Why

A `replace` pointing to `../mylib` is handy while editing two modules together, and easy to forget. Builds keep passing on the author's machine, then fail on a runner that has no sibling checkout; consumers of your module never see the directive at all, because Go applies replacements only from the main module.

## Install

```sh
pipx install .
```

## Usage

```sh
vocox go.mod
vocox --recursive .
```

```python
import vocox

hits = vocox.scan("go.mod")
for h in hits:
    print(h.line, h.module, h.target)
```

Status 0 signals that nothing local was found. Status 1 means at least one directive needs attention, and 2 covers missing or unparseable files.

## Options

| Flag | Meaning |
|------|---------|
| `-r`, `--recursive` | Visit every `go.mod` below a directory |
| `--allow-within-repo` | Permit paths that stay inside the repository root |
| `--include-gowork` | Also inspect `go.work` files |
| `--skip GLOB` | Exclude matching directories, such as fixtures |
| `--format json` | Emit structured records instead of text |

## Edge cases it handles

- Both the single-line form and the parenthesised `replace ( ... )` block are parsed.
- Targets beginning with `./`, `../` or a filesystem root count as local; a module path followed by a version does not.
- Commented-out directives are ignored, while a trailing comment on a live line is preserved in the output.
- A left-hand side may name a specific version, and that version is reported with the hit.

## FAQ

**Our monorepo relies on relative replaces. Is every one an error?**
Not with `--allow-within-repo`, which accepts targets that resolve inside the checkout and still rejects escapes.

**Does a fork replacement get flagged?**
No. Pointing at another module at a tagged or pseudo version is reproducible, so vocox leaves it alone.

**Should `go.work` be committed at all?**
That is a team choice. vocox merely reports local replacements in it when asked.

## Limitations

vocox does not run the Go toolchain, so it cannot tell whether a target directory actually builds. It reads text only and makes no attempt to check `vendor/modules.txt`. Symlinks are followed when deciding whether a path leaves the repository, which may surprise layouts built around them.

It also leaves your files untouched: removing a directive, choosing a released version for the dependency and running the tidy step afterwards remain your job, ideally before the tag is created.

## Example report

```text
go.mod:21  example.org/lib => ../lib
go.mod:22  example.org/auth v1.4.0 => /home/dev/auth
tools/go.mod:9  example.org/gen => ../../gen
3 local replacements in 2 files
```

## Testing

`python -m pytest` exercises block syntax, quoted paths and nested modules using temporary directory trees.

## Changelog

- 0.4: `go.work` inspection.
- 0.3: in-repository allowance.
- 0.2: recursive walking.
