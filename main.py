#!/usr/bin/env python3
"""Emit the JSON cleanup program (Node.js 22) as this entry's text."""

import sys
from pathlib import Path

ENTRY = """// JSON cleanup: keep the first record per id, sort by numeric id.
// Reads a JSON array from stdin; writes the cleaned array to stdout.
// Whole records are kept, so every field survives untouched.
const { readFileSync } = require("node:fs");

const records = JSON.parse(readFileSync(0, "utf8"));

// One pass: index the first record seen for each id; later
// duplicates, whatever data they carry, are dropped.
const firstById = new Map();
for (const record of records) {
  if (!firstById.has(record.id)) firstById.set(record.id, record);
}

// Compare ids directly instead of subtracting: subtraction of
// large safe integers can lose precision, and string order
// would misplace negatives. This is exact numeric order.
const cleaned = [...firstById.values()].sort((a, b) =>
  a.id < b.id ? -1 : a.id > b.id ? 1 : 0
);

process.stdout.write(JSON.stringify(cleaned));
"""


def check_gate(text: str) -> None:
    """Fail loudly rather than emit text the gate would reject."""
    if not 1 <= len(text) <= 1000:
        raise ValueError(f"entry is {len(text)} characters; gate allows 1-1000")
    if not text.strip():
        raise ValueError("entry is only whitespace")
    for marker in ("readFileSync(0", "JSON.parse", "process.stdout"):
        if marker not in text:
            raise ValueError(f"entry is missing {marker}")


def main(argv: list[str]) -> int:
    check_gate(ENTRY)
    destination = Path(argv[1]) if len(argv) > 1 else Path("/output/entry.txt")
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(ENTRY, encoding="utf-8", newline="\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
