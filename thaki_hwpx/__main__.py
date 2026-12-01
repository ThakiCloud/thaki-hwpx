"""CLI: python -m thaki_hwpx build <fields.json> <out.hwpx> | check <file.hwpx>

fields.json = {"fmt": "가정통신문", "title": "…", "fields": [["항목", "값"], …]}
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from . import build_hwpx, struct_check


def main(argv=None) -> int:
    a = list(sys.argv[1:] if argv is None else argv)
    if len(a) == 3 and a[0] == "build":
        spec = json.loads(Path(a[1]).read_text(encoding="utf-8"))
        out = build_hwpx(spec["fmt"], [tuple(x) for x in spec["fields"]], spec.get("title"), a[2])
        r = struct_check(out)
        print(json.dumps({"out": str(out), "struct_ok": r["ok"], "errors": r["errors"]}, ensure_ascii=False))
        return 0 if r["ok"] else 1
    if len(a) == 2 and a[0] == "check":
        r = struct_check(Path(a[1]))
        print(json.dumps(r, ensure_ascii=False))
        return 0 if r["ok"] else 1
    print(__doc__, file=sys.stderr)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
