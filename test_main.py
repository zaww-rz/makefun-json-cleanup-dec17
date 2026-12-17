"""Self-contained tests: the entry text fits the gate and the JavaScript
program it carries solves the JSON cleanup task on example/edge cases.
Requires Node.js on PATH (the judged program is Node 22 JavaScript).
"""

import json
import shutil
import subprocess

import pytest

import main


def run_js(records, tmp_path):
    node = shutil.which("node")
    if node is None:
        pytest.skip("node not on PATH")
    program = tmp_path / "entry.js"
    program.write_text(main.ENTRY_TEXT, encoding="utf-8")
    proc = subprocess.run(
        [node, str(program)],
        input=json.dumps(records),
        capture_output=True,
        text=True,
        timeout=30,
    )
    assert proc.returncode == 0, proc.stderr
    assert proc.stderr == ""
    return proc.stdout


def test_entry_text_fits_gate():
    text = main.ENTRY_TEXT
    assert 1 <= len(text) <= 1000
    assert text.strip()
    text.encode("utf-8")  # gate requires UTF-8 text


def test_main_writes_entry(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(main.os.path, "isdir", lambda p: False)
    main.main()
    written = (tmp_path / "output" / "entry.txt").read_text(encoding="utf-8")
    assert written == main.ENTRY_TEXT


def test_first_record_per_id_wins_and_fields_preserved(tmp_path):
    records = [
        {"id": 2, "name": "second-id", "nested": {"tags": ["a", "b"]}},
        {"id": 1, "name": "first-id"},
        {"id": 2, "name": "later duplicate, different data"},
        {"id": 1, "name": "later duplicate"},
    ]
    out = run_js(records, tmp_path)
    assert json.loads(out) == [
        {"id": 1, "name": "first-id"},
        {"id": 2, "name": "second-id", "nested": {"tags": ["a", "b"]}},
    ]


def test_negative_and_large_safe_integer_ids_sort_numerically(tmp_path):
    max_safe = 2**53 - 1
    records = [
        {"id": max_safe, "v": "max"},
        {"id": 10, "v": "ten"},
        {"id": -1, "v": "minus one"},
        {"id": 2, "v": "two"},
        {"id": -max_safe, "v": "min"},
        {"id": 0, "v": "zero"},
        {"id": -max_safe, "v": "duplicate dropped"},
    ]
    out = run_js(records, tmp_path)
    assert [r["id"] for r in json.loads(out)] == [
        -max_safe, -1, 0, 2, 10, max_safe,
    ]
    assert json.loads(out)[0]["v"] == "min"


def test_empty_array(tmp_path):
    assert json.loads(run_js([], tmp_path)) == []


def test_output_is_exactly_the_json_array(tmp_path):
    out = run_js([{"id": 1, "name": "ünïcödé ✓"}], tmp_path)
    assert json.loads(out) == [{"id": 1, "name": "ünïcödé ✓"}]
    # Nothing but the JSON array (one trailing newline is allowed).
    assert out.strip().startswith("[") and out.strip().endswith("]")
    assert out.count("\n") <= 1
