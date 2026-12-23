# wogur

wogur reads plain Postgres dumps to spot sequences set below a table's largest id, a gap that makes later inserts hit duplicate keys.

Spot the collision before the restored database takes its first write.

## Why

A dump carries row data and sequence positions as separate statements, and editing, filtering or merging the file can leave them out of step. The restore itself succeeds, because explicit ids bypass the sequence, and trouble begins only when the application inserts.

## Install

```sh
python -m pip install .
```

## Usage

```sh
wogur backup.sql
pg_restore -f - backup.dump | wogur -
```

```python
from wogur import check_dump

with open("backup.sql", encoding="utf-8") as fh:
    for bad in check_dump(fh):
        print(bad.sequence, bad.next_value, bad.max_id)
```

Return code 0 reports sequences safely ahead, 1 reports a lagging one, and 2 means the input could not be understood as a SQL dump.

## Options

| Flag | Effect |
|------|--------|
| `--schema NAME` | Check only objects in one schema |
| `--map SEQ=TABLE.COL` | Declare a link the dump does not express |
| `--emit-fix` | Write corrective `setval` statements |
| `--margin N` | Require this much headroom above the maximum |
| `--strict` | Fail when a sequence cannot be tied to any column |

## Edge cases it handles

- The third argument of `setval` matters: with `false`, the stored number itself is handed out next.
- Rows are streamed from `COPY ... FROM stdin` blocks up to the `\.` terminator, with `\N` read as null.
- Links come from `OWNED BY`, `nextval` defaults and identity column definitions.
- Quoted, mixed-case identifiers keep their capitalisation.
- Descending sequences are compared against the column minimum instead.

## FAQ

**Can it read a custom-format archive directly?**
It expects SQL text, so convert with `pg_restore` as shown above.

**Does it need a running server?**
None at all. Everything is derived from the file, which is why it works on a CI machine without Postgres.

**Are `INSERT`-style dumps supported?**
Yes, though parsing them is noticeably slower than reading `COPY` blocks.

## Limitations

Ids produced by functions or triggers cannot be associated automatically. A data-only dump often omits ownership, leaving `--map` as the remedy. Non-integer keys such as UUIDs are irrelevant and ignored, and compressed input must be expanded beforehand.

A generated fix is a suggestion to read before running: applications that reserve blocks of ids or share one sequence between several tables may deliberately keep values that look odd from the file alone.

## Example report

```text
public.users_id_seq    next 1001  max(id) 1450  LAGGING
public.orders_id_seq   next 88    max(id) 88    LAGGING
public.tags_id_seq     next 40    max(id) 39    ok
2 of 3 sequences will collide
```

## Testing

Run `pytest`; fixtures include both `is_called` settings, an empty table and a schema whose name needs quoting.

## Changelog

- 0.6: identity columns.
- 0.5: `--emit-fix`.
- 0.4: reads from a pipe.
