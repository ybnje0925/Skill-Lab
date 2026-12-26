"""Run the same pytest suite, recording verdicts and raw outputs for the viewer."""
import json
import platform
import re
from pathlib import Path
import hashlib

import pytest

from test_receipts import CASES, FOLDERS, ROOT, load_parser

HERE = Path(__file__).resolve().parent


class Results:
    def __init__(self):
        self.verdicts = {}

    def pytest_runtest_logreport(self, report):
        if report.when == "call":
            key = re.search(r"\[([AB]-\d+)\]$", report.nodeid)[1]
            self.verdicts[key] = report.outcome


def measure():
    results = Results()
    status = pytest.main([str(HERE / "test_receipts.py"), "-q", "-p", "no:cacheprovider",
                          "--tb=no", "-rA"], plugins=[results])
    if status not in (0, 1) or len(results.verdicts) != len(CASES) * len(FOLDERS):
        raise RuntimeError("Incomplete pytest run")
    data = dict(python=platform.python_version(), pytest=pytest.__version__, files={}, cases=[])
    parsers = {k: load_parser(k) for k in FOLDERS}
    for folder in FOLDERS.values():
        for name in ("parser.py", "test_parser.py", "plan.md"):
            path = ROOT / folder / name
            if path.is_file():
                data["files"][folder + "/" + name] = {
                    "lines": len(path.read_text(encoding="utf-8").splitlines()),
                    "sha256": hashlib.sha256(path.read_bytes()).hexdigest()
                }
    for key, category, text, expected in CASES:
        case = dict(id=key, category=category, text=text, expected=expected)
        for group, parse in parsers.items():
            try:
                actual = parse(text)
            except Exception as err:
                actual = repr(err)
            case[group] = dict(status=results.verdicts[group + "-" + key], actual=actual)
        data["cases"].append(case)
    (HERE / "results.json").write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n",
                                        encoding="utf-8")
    return status


if __name__ == "__main__":
    raise SystemExit(measure())
