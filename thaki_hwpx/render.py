"""결정론 HWPX(OWPML) section 렌더러 — 구조화 필드(JSON) → section XML. LLM 은 필드만 채우고 XML 은 코드가 만든다.

출력은 OWPML section 네임스페이스(hs/hp)의 최소 본문: 제목 문단 + 필드 표(2열) . 값은 XML 이스케이프 → 항상 well-formed.
"""
from __future__ import annotations

import re
from xml.sax.saxutils import escape

NS = ('xmlns:hs="http://www.hancom.co.kr/hwpml/2011/section" '
      'xmlns:hp="http://www.hancom.co.kr/hwpml/2011/paragraph"')


def _p(text: str, style: int = 0) -> str:
    return f'<hp:p paraPrIDRef="{style}" styleIDRef="{style}"><hp:run charPrIDRef="0"><hp:t>{escape(str(text))}</hp:t></hp:run></hp:p>'


def _cell(text: str, col: int, row: int) -> str:
    return (f'<hp:tc><hp:cellAddr colAddr="{col}" rowAddr="{row}"/><hp:subList>{_p(text)}</hp:subList></hp:tc>')


def render_section(fmt: str, fields: list[tuple[str, str]], title: str | None = None) -> str:
    rows = "".join(f"<hp:tr>{_cell(k, 0, i)}{_cell(v, 1, i)}</hp:tr>" for i, (k, v) in enumerate(fields))
    tbl = f'<hp:p><hp:run><hp:tbl rowCnt="{len(fields)}" colCnt="2">{rows}</hp:tbl></hp:run></hp:p>'
    return f"<hs:sec {NS}>{_p(title or fmt, 1)}{tbl}</hs:sec>"


SPEC_RE = re.compile(r"-\s*([A-Za-z_][A-Za-z0-9_]*)\s*:\s*(.*?)(?=\s+-\s*[A-Za-z_][A-Za-z0-9_]*\s*:|\s+생성된 XML|$)")


def parse_spec(prompt: str):
    """봉인 hwpx 프롬프트(공백 정규화됨)의 [서식]·[필드] 를 코드로 읽는다 → (fmt, [(k,v)])."""
    m = re.search(r"\[서식\]\s*(\S+)", prompt)
    fmt = m.group(1) if m else "문서"
    body = prompt.split("[필드]", 1)[1] if "[필드]" in prompt else ""
    return fmt, [(k, v.strip()) for k, v in SPEC_RE.findall(body)]
