"""thaki-hwpx — 구조화 필드(JSON) → HWPX(OWPML) 문서 결정론 엔진. 표준 라이브러리만 쓴다.

⚠ 한컴오피스(한글) 실기기에서 열리는지는 검증하지 않았다. README 의 '검증 범위' 를 보라.
"""
from .check import struct_check, table_pairs
from .package import build_hwpx, section_xml
from .render import render_section

__version__ = "0.1.0"
__all__ = ["build_hwpx", "section_xml", "render_section", "struct_check", "table_pairs", "__version__"]
