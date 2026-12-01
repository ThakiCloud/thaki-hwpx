# 배포 절차 (PyPI Trusted Publishing)

PyPI 업로드는 `.github/workflows/release.yml` 만 합니다. API 토큰·비밀번호를 만들거나 저장소 시크릿에 넣지 않습니다(OIDC).

## 1. 한 번만: PyPI 에 Pending Publisher 등록 (사람이 해야 함)
PyPI 계정으로 로그인 → Account settings → Publishing → "Add a new pending publisher" → GitHub 탭에 아래 값을 그대로 넣습니다.

| 칸 | 값 |
|---|---|
| PyPI Project Name | `thaki-hwpx` |
| Owner | `ThakiCloud` |
| Repository name | `thaki-hwpx` |
| Workflow name | `release.yml` |
| Environment name | `pypi` |

등록 전에는 워크플로가 publish 단계에서 실패합니다(빌드·테스트는 통과해도 업로드 권한이 없음).
첫 업로드가 성공하면 pending publisher 가 정식 publisher 로 바뀌고 PyPI 프로젝트 `thaki-hwpx` 가 생깁니다.

## 2. GitHub environment `pypi`
저장소 Settings → Environments 에 `pypi` 가 있어야 합니다(워크플로의 `environment: pypi`). 업로드 전에 사람 승인을 받으려면
그 environment 에 Required reviewers 를 넣습니다.

## 3. 배포
- **0.1.0** (워크플로가 태그 뒤에 추가됨): Actions → release → Run workflow → `tag` = `v0.1.0`.
  main 의 워크플로가 `v0.1.0` 태그의 소스를 빌드합니다. `dry_run` 을 켜면 업로드 없이 빌드·검사만 합니다.
- **다음 버전부터**: `pyproject.toml` 과 `thaki_hwpx/__init__.py` 의 버전을 올려 main 에 커밋 → `vX.Y.Z` 태그 → GitHub Release 게시.
  태그·`pyproject.toml`·`__version__` 이 다르면 빌드 단계에서 멈춥니다.

워크플로 단계: 태그·버전 일치 검사 → 단위 테스트 → 재현 빌드 2회(sha256 다르면 실패) → `twine check --strict`
→ PyPI 업로드 → 새 venv 에서 `pip install thaki-hwpx==<버전>` → PyPI 파일 sha256 = 빌드 파일 sha256 확인 → 예제·CLI 실행.

## 4. 재현 가능한 빌드
```bash
python -m pip install -c tools/build-constraints.txt setuptools build
tools/build_reproducible.sh dist          # SOURCE_DATE_EPOCH = 현재 커밋 시각
```
- 빌드 도구 버전은 `tools/build-constraints.txt` 로 고정하고 `--no-isolation` 으로 빌드합니다.
- wheel: setuptools 가 `SOURCE_DATE_EPOCH` 를 ZIP 타임스탬프에 씁니다.
- sdist: setuptools 가 `SOURCE_DATE_EPOCH` 를 따르지 않아 `tools/normalize_sdist.py` 가 tar 멤버 시각·소유자·권한·gzip 헤더를 고정합니다(내용은 그대로).

v0.1.0 태그를 이 방법으로 빌드한 값(2026-12-01, macOS, Python 3.12.8, setuptools 80.10.2, zlib 1.2.12):

| 파일 | sha256 |
|---|---|
| `thaki_hwpx-0.1.0-py3-none-any.whl` | `b692b5b043519fbe8ae1ca5856f8654fbe0613d07708db416bad64abb7aceb0e` |
| `thaki_hwpx-0.1.0.tar.gz` | `ff6d7a7741a59c0cac7b937bb33f29fa536497c1b08a85f648c7bdaac55e361a` |

같은 날 GitHub Actions(ubuntu-24.04, Python 3.12.8) dry run(run 46584674321)도 두 번 빌드해 위와 같은 두 값을 냈습니다.
다른 zlib 에서는 압축 바이트가 달라질 수 있습니다. 워크플로는 같은 러너에서 두 번 빌드해 서로 같은지,
그리고 PyPI 에 올라간 파일이 그 빌드와 같은지를 검사합니다. 최초 0.1.0 산출물(태그 전 작업 트리에서 빌드)의 sha256
`0bf874b2…`(sdist)·`55fae57f…`(wheel)은 빌드 시각이 들어 있어 재현할 수 없습니다 — 파일 내용은 위 빌드와 같고 타임스탬프만 다릅니다.
