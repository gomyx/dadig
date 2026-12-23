# suvin

suvin scans Jupyter notebooks for credentials in saved cell outputs, which persist in the .ipynb JSON after the source line is gone.

Because the leak is often in what a cell printed, not in what it says.

## Why

Deleting `print(token)` from a cell does nothing to the output stored beside it until the cell is re-run or cleared. Diffs of notebooks are long and noisy, so a reviewer can easily scroll past a traceback that embeds a full connection string.

## Install

```sh
cargo install --path .
```

## Usage

```sh
suvin analysis.ipynb
suvin --min-entropy 4.2 notebooks/
```

```rust
let findings = suvin::scan_path("analysis.ipynb")?;
for f in &findings {
    println!("cell {} {}", f.cell, f.rule);
}
```

A clean run returns 0. Any finding returns 1, while malformed JSON or an unreadable path returns 2.

## Options

| Flag | Purpose |
|------|---------|
| `--min-entropy N` | Threshold for flagging random-looking strings |
| `--rules FILE` | Extra regular expressions, one named rule per line |
| `--include-source` | Inspect cell source as well as outputs |
| `--strip` | Empty the outputs of offending cells in place |
| `--allow HASH` | Silence a known false positive by its fingerprint |

## Edge cases it handles

- Stream text stored as a list of lines is joined before matching, so a key split across entries is still seen.
- ANSI colour codes inside `error` tracebacks are removed first.
- Both `display_data` and `execute_result` are searched in every textual MIME type, including `text/html` tables.
- Base64 image payloads are excluded from entropy scoring, which would otherwise light up on every plot.

## FAQ

**Will the matched secret show up in my CI log?**
Only a redacted stub with a few leading characters is printed, plus the fingerprint used by `--allow`.

**Is clearing outputs enough after a hit?**
It cleans the file, not the history. Treat the credential as exposed and rotate it.

**Can it read text inside a screenshot?**
It cannot. There is no OCR, so a key visible in a rendered figure goes unnoticed.

## Limitations

Notebook format 4 is the target; older version 3 files are rejected. Entropy checks miss human-chosen passwords and occasionally flag hashes or UUIDs. Secrets stored in widget state or cell metadata are not examined.

Notebooks that were converted to scripts or HTML fall outside its reach as well, so exported copies sitting in the same repository need a separate secret scanner before you can call the tree clean.

## Example report

```text
analysis.ipynb cell 7 stream  aws-access-key  AKIA****
analysis.ipynb cell 12 error  postgres-url    post****
train.ipynb cell 3 display_data  entropy 4.8  9fQz****
3 findings in 2 notebooks
```

## Testing

Run `cargo test`. Fixtures under `tests/nb/` hold fabricated keys for each output type, and one check confirms that `--strip` leaves cell source byte-for-byte equal.

## Changelog

- 0.3: fingerprints can be allow-listed.
- 0.2: traceback escape codes are removed before matching.
- 0.1: stream and result outputs scanned.
