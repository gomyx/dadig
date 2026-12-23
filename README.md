# xipof

xipof inspects built wheels for a missing Requires-Python header, without which pip treats a release as fit for any interpreter version.

Check the artifact you ship, not the config you believe produced it.

## Why

A project may declare a minimum version in one place while the backend actually reads another, and the built METADATA ends up silent. Once such a wheel is published, users on an old interpreter can receive it and discover the problem only as a syntax error at import.

## Install

```sh
cargo install --path . --locked
```

## Usage

```sh
xipof dist/*.whl
xipof --expect ">=3.9" dist/
```

```rust
let meta = xipof::read_wheel("dist/pkg-1.0-py3-none-any.whl")?;
if meta.requires_python.is_none() {
    eprintln!("{} has no interpreter bound", meta.name);
}
```

Exit codes: 0 means all wheels declare a range, 1 means one or more do not (or disagree with `--expect`), and 2 marks a broken archive.

## Options

| Flag | Use |
|------|-----|
| `--expect SPEC` | Fail unless the declared specifier matches this one |
| `--forbid-upper-bound` | Also flag ranges that cap the Python version |
| `--consistent` | Require identical values across wheels of one release |
| `--recurse` | Descend into subdirectories for `.whl` files |
| `--json` | One object per wheel on standard output |

## Edge cases it handles

- METADATA is read from the top-level `*.dist-info` directory, so vendored packages inside the wheel are not confused with it.
- Parsing stops at the first blank line, which keeps a README in the description body from posing as a header.
- A header that is present but empty counts as missing.
- Specifiers are compared as sets of clauses, so spacing and order do not matter.

## FAQ

**Does it open source distributions?**
Wheels only. An sdist's metadata may be regenerated during the build, so it is a weaker witness.

**Is anything unpacked to disk?**
No files are extracted; the single entry needed is read from the zip in memory.

**What about the `Programming Language` classifiers?**
They are descriptive labels and installers do not use them to filter, so they cannot substitute for the header.

## Limitations

xipof cannot determine whether the declared floor is truthful; a wheel claiming 3.8 while using newer syntax passes. It does not query any package index. Specifiers are checked for presence and equality, not against the interpreters you actually test.

## Example report

```text
dist/acme-2.1.0-py3-none-any.whl       MISSING Requires-Python
dist/acme_cli-2.1.0-py3-none-any.whl   ok >=3.9
dist/acme_ext-2.1.0-cp312-cp312-linux_x86_64.whl  MISSING Requires-Python
2 of 3 wheels lack the field
```

## Testing

With `cargo test`, small zip fixtures are generated at run time, covering folded headers and archives holding no dist-info at all.

## Changelog

- 0.2.1: empty values now fail.
- 0.2.0: release-wide consistency mode.
- 0.1.0: presence check.
