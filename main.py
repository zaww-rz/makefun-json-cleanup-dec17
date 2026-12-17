"""Entry for the make.fun JSON Cleanup Sprint bounty.

Writes the judged text -- a Node.js 22 program that keeps the first
record per id, sorts by ascending numeric id and preserves every
field -- to /output/entry.txt (falling back to ./output/entry.txt
when /output is not available, e.g. local runs and tests).
"""

import os
import tempfile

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


def _write_atomically(target: str) -> None:
    """Write ENTRY_TEXT to target without ever leaving a partial file.

    The text goes to a temporary file in the same directory first and
    is then moved over target with os.replace (atomic on the same
    filesystem), so a crash mid-write cannot leave a truncated
    entry.txt behind. newline="" disables newline translation, so the
    bytes written are exactly ENTRY_TEXT on every platform.
    """
    directory = os.path.dirname(target) or "."
    fd, tmp_path = tempfile.mkstemp(
        dir=directory, prefix=".entry-", suffix=".tmp"
    )
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="") as handle:
            handle.write(ENTRY_TEXT)
        # mkstemp creates the file mode 0600; the entry must stay
        # readable by whoever collects it, as with a plain open().
        os.chmod(tmp_path, 0o644)
        os.replace(tmp_path, target)
    except BaseException:
        try:
            os.unlink(tmp_path)
        except OSError:
            pass
        raise


def main() -> None:
    if os.path.isdir("/output"):
        try:
            _write_atomically("/output/entry.txt")
            return
        except OSError:
            # /output exists but is not writable (e.g. a read-only
            # mount): fall through to the local output directory
            # instead of crashing with no entry written at all.
            pass
    os.makedirs("output", exist_ok=True)
    _write_atomically(os.path.join("output", "entry.txt"))


if __name__ == "__main__":
    main()
