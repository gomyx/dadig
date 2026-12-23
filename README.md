# fosev

fosev catches Protobuf field numbers reused after deletion, which matters because the wire format identifies fields by number, not name.

A freed number is not a free number.

## Why

Old messages linger in queues, logs and clients that have not upgraded. If a new field takes a retired number, those bytes are decoded as the newcomer, sometimes without any error, and the schema compiles happily since nothing in the current file records the past.

## Install

```sh
npm i -D fosev
```

## Usage

```sh
npx fosev --since origin/main proto/
npx fosev --against old/ proto/
```

```typescript
import { compare } from "fosev";

const issues = compare(oldSource, newSource);
for (const i of issues) console.log(i.message, i.field, i.kind);
```

The command exits 0 when history is respected, 1 upon finding reuse or an unreserved removal, and 2 if a `.proto` file fails to parse.

## Options

| Flag | Role |
|------|------|
| `--since REF` | Take the older schema from a git revision |
| `--against DIR` | Take it from a directory instead |
| `--require-reserved` | Fail removals that lack a `reserved` entry |
| `--enums` | Apply the same rule to enum values |
| `--full-history` | Walk every commit that touched each file |

## Edge cases it handles

- Members of a `oneof` share the numbering of the enclosing message and are checked with it.
- Nested messages have independent number spaces, so equal numbers in parent and child are fine.
- Ranges such as `reserved 9 to 11;` and `to max` are expanded correctly.
- A rename that keeps number and type is reported as a note, not as reuse.
- Reserved names are tracked separately from reserved numbers.

## FAQ

**Why does a single snapshot not suffice?**
Once a field and its number are gone without a `reserved` line, only an earlier revision shows they ever existed.

**I changed a field's type but kept the number. Is that flagged?**
It is, unless both types belong to the same wire-compatible group, such as `int32` and `int64`, which earns a warning.

**Does moving a message to another file confuse it?**
Messages are matched by fully qualified name, so the move is harmless while the package stays put.

## Limitations

Renaming a message or package makes it look new, and its history is lost to the comparison. Extensions are not analysed. Shallow clones may hide the commit where a field disappeared, so `--full-history` is only as deep as the clone.

JSON encoding uses field names instead of numbers, so consumers that exchange messages that way face different breakage from renames, which this tool only mentions in passing and does not judge.

## Example report

```text
user.proto:14  User field 4 reused: was phone (string), now age (int32)
user.proto:9   User field 3 removed without reserved
order.proto:22 Status value 2 reused: was HELD, now SHIPPED
3 problems in 2 files
```

## Testing

`npm test` compares pairs of schemas covering oneof moves, nested scopes and reservation ranges.

## Changelog

- 0.9.0: enum support.
- 0.8.0: history walking.
- 0.7.0: directory comparison.
