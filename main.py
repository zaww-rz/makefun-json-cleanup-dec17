"""Entry for the make.fun JSON Cleanup Sprint bounty.

Writes the judged text -- a Node.js 22 program that keeps the first
record per id, sorts by ascending numeric id and preserves every
field -- to /output/entry.txt (falling back to ./output/entry.txt
when /output is not available, e.g. local runs and tests).
"""

import os

ENTRY_TEXT = """\
// Keep the first record for each id, then sort by numeric id.
const fs = require("node:fs");

// Read all of stdin: the input is one JSON array of records.
const records = JSON.parse(fs.readFileSync(0, "utf8"));

// One pass: the first record seen for an id wins; later
// duplicates are dropped even if their other fields differ.
const firstById = new Map();
for (const record of records) {
  if (!firstById.has(record.id)) {
    firstById.set(record.id, record);
  }
}

// Compare ids as numbers (negatives and large safe integers
// included), never as strings. The sign form cannot overflow.
const cleaned = [...firstById.values()].sort(
  (a, b) => (a.id > b.id) - (a.id < b.id)
);

// Exactly the resulting JSON array, nothing else.
process.stdout.write(JSON.stringify(cleaned) + "\\n");
"""


def main() -> None:
    if os.path.isdir("/output"):
        target = "/output/entry.txt"
    else:
        os.makedirs("output", exist_ok=True)
        target = os.path.join("output", "entry.txt")
    with open(target, "w", encoding="utf-8") as handle:
        handle.write(ENTRY_TEXT)


if __name__ == "__main__":
    main()
