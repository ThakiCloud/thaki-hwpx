#!/usr/bin/env python3
"""예제: 문서 구조화 모델(OpenAI 호환 엔드포인트)의 JSON 출력 → .hwpx.

엔진은 모델과 독립이다. 모델은 요청문에서 스키마 필드 JSON 만 내고, 문서 XML 은 이 엔진이 만든다.
엔드포인트가 없으면 --offline 으로 미리 적어 둔 JSON 출력을 쓴다(네트워크 0).

  python3 examples/model_output_to_hwpx.py --offline out/
  python3 examples/model_output_to_hwpx.py --endpoint http://127.0.0.1:8000/v1 --model <served-name> out/
"""
from __future__ import annotations

import argparse
import json
import sys
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import thaki_hwpx as T  # noqa: E402

LABELS = {"dest": "체험 장소", "trip_date": "체험학습일", "depart_time": "출발 시각", "fee": "참가비",
          "student_count": "참가 인원", "teacher": "인솔 교사", "apply_deadline": "참가 동의서 제출 기한"}
REQUEST = ("[기준일] 2026-10-05(월)\n다음 주 수요일에 가상과학관으로 현장체험학습을 갑니다. 아침 8시 50분까지 정문에 모이고 "
           "참가비는 12,000원, 3학년 학생 54명이 가요. 인솔은 가상교사 선생님, 동의서는 10월 9일까지 받습니다.")
OFFLINE = {"dest": "가상과학관", "trip_date": "다음 주 수요일", "depart_time": "08:50", "fee": 12000,
           "student_count": 54, "teacher": "가상교사", "apply_deadline": "10월 9일"}
SYS = ("문서 필드 추출기다. 사용자 요청문에서 스키마의 필드 값을 읽어 JSON 객체 하나만 출력한다. 설명·코드블록 금지. "
       "요청문에 없는 값을 지어내지 않는다(요청에 없는 필드는 null).")


def ask(endpoint: str, model: str) -> dict:
    schema = "\n".join(f"- {k}: {v}" for k, v in LABELS.items())
    body = {"model": model, "temperature": 0, "max_tokens": 512,
            "messages": [{"role": "system", "content": SYS},
                         {"role": "user", "content": f"[문서 종류] 가정통신문(현장체험학습)\n[스키마]\n{schema}\n\n[요청문]\n{REQUEST}\n\nJSON 객체 하나만 출력하라."}]}
    req = urllib.request.Request(endpoint.rstrip("/") + "/chat/completions", data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=120) as r:
        txt = json.loads(r.read().decode())["choices"][0]["message"]["content"]
    s, e = txt.find("{"), txt.rfind("}")
    return json.loads(txt[s:e + 1])


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("out_dir")
    ap.add_argument("--endpoint")
    ap.add_argument("--model")
    ap.add_argument("--offline", action="store_true")
    a = ap.parse_args()
    obj = OFFLINE if a.offline or not a.endpoint else ask(a.endpoint, a.model)
    fields = [(LABELS[k], "" if obj.get(k) is None else str(obj[k])) for k in LABELS]
    p = T.build_hwpx("가정통신문", fields, "현장체험학습 안내", Path(a.out_dir) / "field_trip.hwpx")
    r = T.struct_check(p)
    print(json.dumps({"file": str(p), "struct_ok": r["ok"], "fields": len(fields)}, ensure_ascii=False))
    return 0 if r["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
