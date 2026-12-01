#!/usr/bin/env python3
"""예제: JSON 필드 → .hwpx 생성 → 구조 검사 → 표 되읽기. 모든 이름·학교는 가상이다.

  python3 examples/build_example.py [출력 폴더]
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import thaki_hwpx as T  # noqa: E402


def main() -> int:
    out_dir = Path(sys.argv[1] if len(sys.argv) > 1 else "out")
    spec = json.loads((Path(__file__).with_name("gajeong_tongsin.json")).read_text(encoding="utf-8"))
    fields = [tuple(x) for x in spec["fields"]]
    p = T.build_hwpx(spec["fmt"], fields, spec["title"], out_dir / "gajeong_tongsin.hwpx")
    r = T.struct_check(p)
    back = T.table_pairs(p)
    ok = r["ok"] and back == fields
    print(json.dumps({"file": str(p), "bytes": p.stat().st_size, "struct_ok": r["ok"], "fields_roundtrip": back == fields}, ensure_ascii=False))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
