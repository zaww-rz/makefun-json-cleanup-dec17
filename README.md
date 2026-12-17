# JSON Cleanup Sprint: One Program, Perfect Output

[![make.fun](https://make.fun/badge/u-kiencx-json-cleanup-sprint-one-program-perfect-7c6c2a88.svg)](https://make.fun/bounty/u-kiencx-json-cleanup-sprint-one-program-perfect-7c6c2a88)
[![rank](https://make.fun/badge/u-kiencx-json-cleanup-sprint-one-program-perfect-7c6c2a88/zaww-rz/makefun-json-cleanup-dec17/rank.svg)](https://make.fun/bounty/u-kiencx-json-cleanup-sprint-one-program-perfect-7c6c2a88)
[![reward](https://make.fun/badge/u-kiencx-json-cleanup-sprint-one-program-perfect-7c6c2a88/zaww-rz/makefun-json-cleanup-dec17/reward.svg)](https://make.fun/bounty/u-kiencx-json-cleanup-sprint-one-program-perfect-7c6c2a88)

Entry for the make.fun bounty above. `main.py` writes the judged text —
the source of a Node.js 22 program — to `/output/entry.txt` (794
characters, inside the 1–1000 gate).

## The program

The JavaScript program reads a JSON array of records from stdin, keeps
the **first** record for each `id` (later duplicates are dropped even
when their other fields differ), sorts the survivors by ascending
**numeric** id — negatives and large safe integers included, never as
strings — and writes exactly the resulting JSON array to stdout, with
every field of each surviving record preserved. An empty array returns
an empty array.

How it stays correct and fast:

- One pass with a `Map` keyed by `id`: a record is stored only when its
  id has not been seen, so the first occurrence wins by construction
  and nothing is quadratic on large inputs.
- The sort comparator uses the sign form
  `(a.id > b.id) - (a.id < b.id)`, which orders safe integers exactly
  and cannot overflow the way a subtraction could be suspected to.
- Standard library only (`node:fs` to read stdin whole), no logging,
  output is exactly the JSON array plus a trailing newline.

## Verify

```sh
python -m pytest -q        # gate size + runs the JS via node on edge cases
python3 -P -s main.py      # writes output/entry.txt locally
echo '[{"id":2,"v":"b"},{"id":-1},{"id":2,"v":"dup"}]' | node output/entry.txt
# [{"id":-1},{"id":2,"v":"b"}]
```

## License

MIT — see [LICENSE](LICENSE).
