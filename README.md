# thaki-hwpx 0.1.0 — 구조화 필드 → HWPX 문서 엔진

구조화된 필드(JSON)를 받아 HWPX(OWPML) 문서 파일(`.hwpx`)을 만드는 결정론 엔진입니다.
LLM 을 부르지 않고 네트워크도 쓰지 않으며, Python 표준 라이브러리만 사용합니다. 같은 입력이면 같은 바이트가 나옵니다.

> ⚠ **한컴오피스(한글) 실기기 호환은 검증하지 않았습니다.**
> 이 엔진이 만든 파일을 한컴오피스 한글에서 실제로 열어 본 적이 없습니다. 아래 "검증 범위" 의 제3자 도구(rhwp·kordoc) 통과는
> 한컴오피스 호환을 보증하지 않습니다. 업무에 쓰기 전에 사용하는 한글 버전에서 직접 열어 확인하세요.

## 무엇을 하나
- 입력: 서식 이름, 제목, `(항목, 값)` 목록
- 출력: 제목 문단 1개 + 2열 표(항목 | 값) 로 된 한 쪽짜리 A4 `.hwpx`
- 패키지 구성: `mimetype`(첫 엔트리, 무압축) · `version.xml` · `settings.xml` · `META-INF/{container,manifest}.xml` ·
  `Contents/{content.hpf, header.xml, section0.xml}` · `Preview/PrvText.txt`
- 값은 XML 이스케이프하고 XML 1.0 금지 제어문자는 지웁니다(탭·개행은 공백).

문서 구조화 모델과는 독립입니다. 모델은 요청문에서 필드 JSON 만 내고, 문서 XML 은 이 엔진이 만듭니다.

## 설치·실행
설치할 의존성이 없습니다. Python 3.10 이상.

```bash
pip install git+https://github.com/ThakiCloud/thaki-hwpx@v0.1.0   # 또는 클론한 폴더에서 pip install .
```

공통 입력 규격(Structured JSON)·Python API·CLI 종료 코드는 [`docs/API.md`](docs/API.md) 에 있습니다.

```bash
python3 -m thaki_hwpx build examples/gajeong_tongsin.json out/notice.hwpx   # 생성 + 구조 검사
python3 -m thaki_hwpx check out/notice.hwpx                                  # 구조 검사만
python3 examples/build_example.py out/                                       # 생성 → 검사 → 표 되읽기
python3 examples/model_output_to_hwpx.py --offline out/                      # 모델 JSON 출력 → .hwpx (네트워크 0)
python3 examples/model_output_to_hwpx.py --endpoint http://127.0.0.1:8000/v1 --model <served-name> out/
```

```python
import thaki_hwpx as T
p = T.build_hwpx("가정통신문", [("발행일", "2026-12-15"), ("대상", "전 학년 학부모")], "겨울방학 안내", "out/a.hwpx")
assert T.struct_check(p)["ok"]
```

## 테스트
```bash
python3 -m unittest discover -s tests -v
```
구조 검사(5종 합성 양식) · mimetype 위치/무압축 · 바이트 결정론 · 표 되읽기 · 특수문자 이스케이프·제어문자 제거 ·
version.xml 속성 철자 · 깨진 패키지 탐지 · CLI.

## 검증 범위 (있는 그대로)
| 검사 | 결과 | 비고 |
|---|---|---|
| 자체 구조 검사(`thaki_hwpx.check`, 패키저와 독립 구현) | 합성 양식 5/5 | 통과가 한컴 호환을 뜻하지 않음 |
| kordoc(제3자 HWPX 파서) 되읽기 | 필드 31/31 | 엔진 개발 저장소에서 측정(2026-11-29) |
| rhwp(제3자 한컴 호환 지향 구현) 열기·HTML 렌더·HWP 5 재저장 후 재열기 | 5/5, 필드 31/31 | 엔진 개발 저장소에서 측정(2026-11-30). 이 패키지 출력은 그때 엔진과 바이트 동일 |
| 대조군: 한컴오피스 한글 12·13 이 저장한 공개 HWPX 5개를 같은 rhwp 로 열기 | 5/5 | 도구 동작 확인용 |
| **한컴오피스 한글 실기기에서 열기** | **미검증** | 검증 환경 없음 |
| OWPML XSD 스키마 검증 | 미수행 | |
| 레이아웃 시각 동일성(열 폭·줄바꿈·쪽 나눔) | 미측정 | 쪽 수만 확인(전부 1쪽) |

## 알려진 한계
- 한컴이 저장한 파일에 있고 이 엔진 출력에 없는 것: header 의 문단 번호(numberings)·채우기(fillBrush)·호환 분기(switch/case)·
  변경 추적 설정, 패키지의 `META-INF/container.rdf`·`Preview/PrvImage.png`. 한컴오피스가 이 중 무엇을 필수로 요구하는지는 모릅니다.
- 표 1열에는 넘겨준 항목 이름을 그대로 씁니다. 실제 공문·가정통신문 양식 레이아웃(결재란·로고·머리글)은 재현하지 않습니다.
- 날짜 해석·값 검증은 하지 않습니다. 넘겨준 문자열을 그대로 적습니다.
- 한 구역·한 표만 만듭니다. 이미지·각주·머리말/꼬리말은 없습니다.

## 문서
- [`docs/API.md`](docs/API.md) — 입력 규격·Python API·CLI
- [`docs/COMPARISON.md`](docs/COMPARISON.md) — 기존 오픈소스 HWP/HWPX 도구와 비교(겹치는 부분 포함)
- [`docs/ROADMAP.md`](docs/ROADMAP.md) — 로드맵 **제안**(구현되지 않음)
- [`docs/RELEASING.md`](docs/RELEASING.md) — PyPI Trusted Publishing 배포·재현 가능한 빌드

PyPI 배포는 준비 중입니다. 업로드가 끝나기 전까지는 위의 `git+https` 설치를 쓰세요.

## 라이선스
Apache License 2.0 (`LICENSE`). 제3자 코드를 포함하지 않습니다(`NOTICE` 참고).
