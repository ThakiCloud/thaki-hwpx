# 기존 오픈소스 HWP/HWPX 도구와 비교 (조사일 2026-12-01)

thaki-hwpx 가 이미 있는 도구를 다시 만들지 않도록, 공개 저장소·패키지 페이지를 직접 읽어 확인한 내용만 적었습니다.
페이지에서 확인하지 못한 칸은 `?` 입니다. 다른 프로젝트의 기능은 시간이 지나면 바뀌므로 링크에서 최신 상태를 확인하세요.

표기: ✓ 페이지에서 확인 · ✗ 페이지가 미지원이라고 적었거나 해당 기능이 없음 · ? 확인하지 못함

## 기능표

| 프로젝트 | 언어 · 라이선스 | HWP5 읽기 | HWPX 읽기 | HWPX 새로 만들기 | 기존 HWPX 편집 | 렌더(HTML/SVG/PDF) | 표 | 이미지 | MCP | CLI | 한컴오피스 실기 검증을 공개했나 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| **thaki-hwpx 0.1.0** (이 저장소) | Python · Apache-2.0 | ✗ | 자기 출력 검사·표 되읽기만 | ✓ (제목 + 2열 표 1개) | ✗ | ✗ | ✓ (2열 1개) | ✗ | ✗ | ✓ | ✗ (**미검증**) |
| [python-hwpx](https://github.com/airmang/python-hwpx) | Python · Apache-2.0 | HWP→HWPX 변환 저장 | ✓ | ✓ | ✓ | 동반 패키지 | ✓ | ✓ | 동반 패키지 [python-hwpx-automation](https://github.com/airmang/python-hwpx-automation) | 동반 패키지 | ✓ (macOS 한컴오피스 12.30.0 에서 72개 파일, Windows 는 미확인이라고 명시) |
| [rhwp](https://github.com/edwardkim/rhwp) | Rust/WASM · MIT | ✓ | ✓ | ? | ✓ (제한) | ✓ (SVG·PDF) | ✓ | ✓ | ✓ (`mcp-serve`) | ✓ | ✗ |
| [kordoc](https://github.com/chrisryugj/kordoc) | TypeScript(npm) · MIT | ✓ | ✓ | ✓ (Markdown→HWPX) | ✓ | ✗ (Markdown/JSON 출력) | ? | OCR 입력 | ✓ | ✓ | ✗ |
| [hwp-mcp (treesoop)](https://github.com/treesoop/hwp-mcp) | MIT · rhwp 기반 | ✓ | ✓ | ✓ | ✓ | ✓ | 실험적 | ✓ | ✓ | ? | ✗ |
| [hwpxlib](https://github.com/neolord0/hwpxlib) | Java · Apache-2.0 | ✗ | ✓ | ✓ (빈 파일 생성) | ? | ✗ | ? | ? | ? | ? | ✗ |
| [hwplib](https://github.com/neolord0/hwplib) | Java · Apache-2.0 | ✓ (읽기·쓰기) | ✗ | ✗ | ✗ | ✗ | ? | ? | ? | ? | ✗ |
| [pyhwp](https://github.com/mete0r/pyhwp) | Python · **AGPL-3.0** | ✓ | ✗ | ✗ | ✗ | ✗ | ? | ? | ? | ? | ✗ |
| [hwp.js](https://github.com/hahnlee/hwp.js) | JavaScript · Apache-2.0 | ✓ (뷰어) | ✗ | ✗ | ✗ | ✓ (뷰어) | ? | ? | ? | ? | ✗ |
| [unhwp](https://github.com/iyulab/unhwp) | Rust · MIT | ✓ | ✓ | ✗ | ✗ | ✗ (Markdown/텍스트/JSON) | ✓ | ✓ | ? | ✓ | ✗ |
| [hwpx-owpml-model](https://github.com/hancom-io/hwpx-owpml-model) (한글과컴퓨터) | ? · Apache-2.0 | ? | ✓ (샘플은 첫 구역 텍스트 추출) | ? | ? | ? | ? | ? | ✗ | ? | — |

검색 결과에서만 보고 저장소를 확인하지 못한 것: hwpforge, openhanji, hwpkit, rhwp-python, dayoooun/hwpx-mcp, airmang/hwpx-mcp-server(PyPI 에는 있음).

## 겹치는 부분 (솔직하게)

- "구조화 입력 → HWPX 새로 만들기" 는 python-hwpx · kordoc · hwp-mcp 가 이미 합니다. 기능 범위는 셋 다 thaki-hwpx 보다 넓습니다
  (편집·이미지·여러 표·MCP).
- 한컴오피스 실기 검증 기록을 공개한 곳은 조사 범위에서 python-hwpx 하나였습니다. thaki-hwpx 는 아직 없습니다.
- 그래서 "많은 기능을 가진 HWPX 라이브러리" 로는 thaki-hwpx 를 쓸 이유가 약합니다. 그 용도라면 python-hwpx 를 권합니다.

## thaki-hwpx 가 다르게 하는 것 (0.1.0 에 실제로 구현된 것만)

| 항목 | thaki-hwpx 0.1.0 | 근거 |
|---|---|---|
| 같은 입력 → 같은 바이트 | ✓ (ZIP 타임스탬프·엔트리 순서 고정) | `tests/test_engine.py` 바이트 결정론 테스트 |
| 의존성 | 0 (표준 라이브러리만) | `pyproject.toml` `dependencies = []` |
| 생성기와 따로 구현한 구조 검사기 | ✓ `struct_check` (mimetype 위치·무압축, 필수 엔트리, XML 파싱, manifest/spine, header ID 참조, 표 셀 순서) | `thaki_hwpx/check.py` |
| 표 되읽기로 필드 복원 확인 | ✓ `table_pairs` | `thaki_hwpx/check.py` |
| 모델·네트워크 분리 | 엔진은 LLM·네트워크를 부르지 않음. 모델은 필드 JSON 만 냄 | `docs/API.md` |
| 재현 가능한 배포물 빌드 | ✓ main 에 추가(0.1.0 태그 이후) — 같은 태그를 두 번 빌드하면 sdist·wheel sha256 이 같음 | `tools/build_reproducible.sh`, `.github/workflows/release.yml` |

이 차이는 "감사·재현이 필요한 단순 양식 생성" 에서만 의미가 있습니다. 결정론·의존성 0 이 필요 없으면 python-hwpx 가 더 낫습니다.

## 서로 쓰는 방법 (구현 아님, 사용 예)

- 다른 도구로 만든 HWPX 를 `thaki_hwpx.struct_check` 로 검사할 수 있습니다. 단, 2026-12-01 시험에서 python-hwpx 6.3.0 이 만든 파일은
  `header.xml` 의 `charPrIDRef=4294967295`(0xFFFFFFFF) 참조 11건 때문에 검사가 실패했습니다. 이 값이 OWPML 에서 "없음" 을 뜻하는
  정상 값인지 확인하지 않았으므로, 지금은 thaki-hwpx 검사기를 다른 생성기의 판정 도구로 쓰지 마세요. 표 되읽기(`table_pairs`)는 같은 파일에서 일치했습니다.
- thaki-hwpx 출력은 python-hwpx 6.3.0 으로 열리고 표 값이 일치했습니다(합성 5행).
