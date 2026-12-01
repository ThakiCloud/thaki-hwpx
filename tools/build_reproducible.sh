#!/usr/bin/env bash
# 재현 가능한 sdist·wheel 빌드.
#   - 빌드 도구 버전: tools/build-constraints.txt 로 고정, --no-isolation (격리 환경이 최신 setuptools 를 받아오지 않게)
#   - 시각: SOURCE_DATE_EPOCH = 빌드하는 커밋의 커밋 시각 (wheel ZIP 타임스탬프)
#   - sdist: tools/normalize_sdist.py 로 tar 메타데이터·gzip 헤더 고정
# 사용: tools/build_reproducible.sh [출력 폴더, 기본 dist]
#   HWPX_SRC=<소스 폴더> 를 주면 그 폴더를 빌드한다(기본: 이 스크립트의 상위 폴더). 예: CI 에서 도구가 없는 옛 태그 빌드
#   사전 조건: python -m pip install -c tools/build-constraints.txt setuptools build
set -euo pipefail
OUT="${1:-dist}"
TOOLS="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "${HWPX_SRC:-$TOOLS/..}" && pwd)"
PY="${PYTHON:-python3}"
if [ -z "${SOURCE_DATE_EPOCH:-}" ]; then
  SOURCE_DATE_EPOCH="$(git -C "$ROOT" log -1 --format=%ct)"
fi
export SOURCE_DATE_EPOCH
export PYTHONHASHSEED=0
umask 022
rm -rf "$OUT" "$ROOT/build" "$ROOT"/*.egg-info
"$PY" -m build --no-isolation --sdist --wheel --outdir "$OUT" "$ROOT"
"$PY" "$TOOLS/normalize_sdist.py" "$OUT"/*.tar.gz
rm -rf "$ROOT/build" "$ROOT"/*.egg-info
echo "SOURCE_DATE_EPOCH=$SOURCE_DATE_EPOCH"
( cd "$OUT" && shasum -a 256 * 2>/dev/null || sha256sum * )
