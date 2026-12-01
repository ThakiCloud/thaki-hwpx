"""sdist(.tar.gz)를 재현 가능한 바이트로 다시 묶는다. 표준 라이브러리만 쓴다.

setuptools 의 sdist 는 SOURCE_DATE_EPOCH 를 따르지 않는다. 그래서 같은 소스에서 빌드해도
tar 멤버의 mtime·소유자 이름·gzip 헤더 시각이 매번 달라져 sha256 이 바뀐다(2026-12-01 실측: 파일 내용은 같음).
이 스크립트는 내용은 그대로 두고 메타데이터만 고정한다.

- 멤버 순서: 이름순
- mtime: SOURCE_DATE_EPOCH (없으면 오류)
- uid/gid 0, uname/gname 빈 문자열
- 권한: 디렉터리 0o755, 파일 0o644 (실행 비트가 있던 파일은 0o755)
- gzip: 헤더 mtime = SOURCE_DATE_EPOCH, 파일 이름 없음, 압축 수준 9

사용: SOURCE_DATE_EPOCH=$(git log -1 --format=%ct) python tools/normalize_sdist.py dist/*.tar.gz
"""
from __future__ import annotations

import gzip
import io
import os
import sys
import tarfile


def normalize(path: str, epoch: int) -> None:
    with tarfile.open(path, "r:gz") as src:
        members = sorted(src.getmembers(), key=lambda m: m.name)
        payload = []
        for m in members:
            data = src.extractfile(m).read() if m.isfile() else None
            payload.append((m, data))

    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w", format=tarfile.PAX_FORMAT) as dst:
        for m, data in payload:
            info = tarfile.TarInfo(m.name)
            info.type = m.type
            info.mtime = epoch
            info.uid = info.gid = 0
            info.uname = info.gname = ""
            if m.isdir():
                info.mode = 0o755
                dst.addfile(info)
            elif m.isfile():
                info.mode = 0o755 if m.mode & 0o111 else 0o644
                info.size = len(data)
                dst.addfile(info, io.BytesIO(data))
            else:
                raise SystemExit(f"unsupported tar member type in sdist: {m.name}")

    with open(path, "wb") as raw:
        with gzip.GzipFile(filename="", mode="wb", fileobj=raw, compresslevel=9, mtime=epoch) as gz:
            gz.write(buf.getvalue())


def main(argv: list[str]) -> int:
    if not argv:
        print("usage: normalize_sdist.py <sdist.tar.gz> [...]", file=sys.stderr)
        return 2
    sde = os.environ.get("SOURCE_DATE_EPOCH")
    if not sde:
        print("SOURCE_DATE_EPOCH is not set", file=sys.stderr)
        return 2
    for p in argv:
        normalize(p, int(sde))
        print(f"normalized {p}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
