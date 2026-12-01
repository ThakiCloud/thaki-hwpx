# thaki-hwpx 공통 API — Structured JSON → HWPX

ThakiCloud 제품(ThakiEdu·CompanyOS·Paxis)이 문서 파일을 만들 때 같은 입력 규격을 쓰도록 정한 계약입니다.
언어 모델은 요청문에서 **필드 JSON 만** 만들고, `.hwpx` 패키지(XML·ZIP)는 이 엔진이 결정론적으로 만듭니다.
모델·네트워크·서드파티 패키지에 의존하지 않습니다.

> ⚠ **한컴오피스(한글) 실기기 호환은 검증하지 않았습니다.** README 의 "검증 범위" 를 보세요.

## 1. 입력 규격 (Structured JSON)

```json
{
  "fmt": "가정통신문",
  "title": "2026학년도 겨울방학 생활 안내",
  "fields": [["발행일", "2026-12-15"], ["대상", "전 학년 학생 및 학부모"]]
}
```

| 키 | 타입 | 필수 | 뜻 |
|---|---|---|---|
| `fmt` | string | ✓ | 서식 이름(예: 가정통신문·공문·표창 추천서). `title` 이 없으면 제목으로 쓴다 |
| `title` | string \| null | | 문서 첫 문단(제목) |
| `fields` | `[[항목, 값], …]` | ✓ | 2열 표의 행. 순서가 그대로 표 순서다. 값은 문자열로 넘긴다(숫자는 호출자가 `str()`) |

규칙
- 값은 XML 이스케이프된다(`<`, `&`, `"` 등). XML 1.0 금지 제어문자는 지우고 탭·개행은 공백으로 바꾼다.
- 엔진은 값을 해석하지 않는다(날짜 정규화·검증 없음). 넘겨준 문자열을 그대로 적는다.
- 같은 입력이면 같은 바이트가 나온다(ZIP 타임스탬프 고정).
- 모델이 `null` 을 낸 필드는 호출자가 빈 문자열로 바꿔 넘긴다(`examples/model_output_to_hwpx.py` 참고).

## 2. Python API

```python
import thaki_hwpx as T

path = T.build_hwpx(fmt, fields, title=None, out_path="out.hwpx")   # -> pathlib.Path
report = T.struct_check(path)                                       # -> {"ok": bool, "errors": [str, ...]}
pairs = T.table_pairs(path)                                         # -> [(항목, 값), ...]  표 되읽기
xml = T.section_xml(fmt, fields, title=None)                        # -> str  Contents/section0.xml 본문
raw = T.render_section(fmt, fields, title=None)                     # -> str  보강 전 최소 section XML
T.__version__                                                       # "0.1.0"
```

| 함수 | 설명 |
|---|---|
| `build_hwpx(fmt, fields, title, out_path)` | `.hwpx` 를 쓰고 경로를 돌려준다. 상위 폴더가 없으면 만든다 |
| `struct_check(path)` | 패키저와 별도로 구현한 구조 검사: mimetype 첫 엔트리·무압축, 필수 엔트리, XML 파싱, manifest/spine 참조, header ID 참조, 표 rowCnt·셀 자식 순서. 오류는 최대 20개 |
| `table_pairs(path)` | `section0.xml` 표에서 (1열, 2열) 텍스트를 되읽는다(패키저 코드 미사용) — 필드 복원 확인용 |
| `section_xml` / `render_section` | 패키지 없이 본문 XML 만 필요할 때 |

`fields` 는 `list[tuple[str, str]]` 이다. JSON 에서 읽었다면 `[tuple(x) for x in spec["fields"]]` 로 바꾼다.

## 3. CLI

```bash
python -m thaki_hwpx build <fields.json> <out.hwpx>   # 생성 + 구조 검사, 표준출력 JSON {"out","struct_ok","errors"}
python -m thaki_hwpx check <file.hwpx>                # 구조 검사만, 표준출력 JSON {"ok","errors"}
```
종료 코드: `0` 통과 · `1` 구조 검사 실패 · `2` 사용법 오류. 콘솔 스크립트는 없으므로 설치 후에도 `python -m thaki_hwpx` 로 부른다.

## 4. 모델과 붙이는 방법

```
요청문 ──▶ 문서 구조화 모델(OpenAI 호환 엔드포인트) ──▶ 스키마 필드 JSON ──▶ 라벨 매핑 ──▶ build_hwpx ──▶ struct_check
```
1. 제품이 서식별 스키마(필드 키 → 한글 라벨)를 갖는다.
2. 모델은 JSON 객체 하나만 낸다. 요청문에 없는 값은 `null`.
3. 호출자가 키를 라벨로 바꿔 `fields` 를 만들고 `build_hwpx` → `struct_check` 순으로 부른다. `ok` 가 `false` 면 파일을 내보내지 않는다.

전체 예시는 `examples/model_output_to_hwpx.py` 에 있다(`--offline` 이면 네트워크 0).

## 5. 출력 범위
제목 문단 1개 + 2열 표 1개로 된 A4 한 쪽. 이미지·각주·머리말/꼬리말·결재란·다중 구역은 없다. 자세한 한계는 README 의 "알려진 한계" 를 보세요.
