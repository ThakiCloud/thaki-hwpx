"""HWPX 구조 자체 검사(표준 라이브러리만). 패키저 코드를 재사용하지 않는 독립 구현이다.

검사: mimetype 첫 엔트리·무압축 · 필수 엔트리 · XML 파싱 · content.hpf manifest/spine · header IDRef 폐쇄성 ·
section0 의 secPr/pagePr/표 필수 요소 · tc 자식 순서. 통과가 한컴오피스 호환을 보증하지 않는다(실기기 미검증).
"""
from __future__ import annotations

import re
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

REQUIRED = ["mimetype", "version.xml", "settings.xml", "META-INF/container.xml", "META-INF/manifest.xml",
            "Contents/content.hpf", "Contents/header.xml", "Contents/section0.xml", "Preview/PrvText.txt"]
IDREF_DEF = {  # 참조 속성 → header.xml 에서 정의하는 요소(localname)
    "charPrIDRef": "charPr", "paraPrIDRef": "paraPr", "styleIDRef": "style", "borderFillIDRef": "borderFill",
    "tabPrIDRef": "tabPr",
}


def _ln(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def norm(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip()


def struct_check(path: Path) -> dict:
    errs: list[str] = []
    try:
        z = zipfile.ZipFile(path)
    except Exception as e:  # noqa: BLE001
        return {"ok": False, "errors": [f"zip 열기 실패: {e}"]}
    with z:
        infos = z.infolist()
        names = [i.filename for i in infos]
        if not infos or infos[0].filename != "mimetype":
            errs.append("mimetype 이 첫 엔트리가 아님")
        else:
            if infos[0].compress_type != zipfile.ZIP_STORED:
                errs.append("mimetype 이 무압축이 아님")
            if z.read("mimetype") != b"application/hwp+zip":
                errs.append("mimetype 내용 불일치")
        for r in REQUIRED:
            if r not in names:
                errs.append(f"필수 엔트리 없음: {r}")
        if len(set(names)) != len(names):
            errs.append("중복 엔트리")
        roots: dict[str, ET.Element] = {}
        for n in names:
            if n.endswith((".xml", ".hpf")):
                try:
                    roots[n] = ET.fromstring(z.read(n))
                except ET.ParseError as e:
                    errs.append(f"XML 파싱 실패 {n}: {e}")
        # content.hpf manifest 대상 존재
        hpf = roots.get("Contents/content.hpf")
        if hpf is not None:
            ids = set()
            for it in hpf.iter():
                if _ln(it.tag) == "item":
                    ids.add(it.get("id"))
                    if it.get("href") not in names:
                        errs.append(f"manifest 대상 없음: {it.get('href')}")
            for it in hpf.iter():
                if _ln(it.tag) == "itemref" and it.get("idref") not in ids:
                    errs.append(f"spine idref 미정의: {it.get('idref')}")
            for need in ("header", "section0"):
                if need not in ids:
                    errs.append(f"manifest 에 {need} 없음")
        # IDRef 폐쇄성
        hdr, sec = roots.get("Contents/header.xml"), roots.get("Contents/section0.xml")
        if hdr is not None and sec is not None:
            defined: dict[str, set] = {v: set() for v in IDREF_DEF.values()}
            for e in hdr.iter():
                if _ln(e.tag) in defined and e.get("id") is not None:
                    defined[_ln(e.tag)].add(e.get("id"))
            for tree, label in ((sec, "section0"), (hdr, "header")):
                for e in tree.iter():
                    for attr, target in IDREF_DEF.items():
                        v = e.get(attr)
                        if v is not None and v not in defined[target]:
                            errs.append(f"{label}: {attr}={v} 가 header 에 정의되지 않음")
            # fontRef → font id
            fids = {e.get("id") for e in hdr.iter() if _ln(e.tag) == "font"}
            for e in hdr.iter():
                if _ln(e.tag) == "fontRef":
                    for k, v in e.attrib.items():
                        if v not in fids:
                            errs.append(f"fontRef {k}={v} 미정의")
            # secPr/pagePr 와 표 필수 요소
            names_in_sec = {_ln(e.tag) for e in sec.iter()}
            for need in ("secPr", "pagePr", "tbl", "sz", "pos", "cellSz", "cellMargin", "cellAddr", "subList"):
                if need not in names_in_sec:
                    errs.append(f"section0 에 {need} 없음")
            first_p = next((e for e in sec if _ln(e.tag) == "p"), None)
            if first_p is None or not any(_ln(e.tag) == "secPr" for e in first_p.iter()):
                errs.append("첫 문단에 secPr 없음")
            for tbl in (e for e in sec.iter() if _ln(e.tag) == "tbl"):
                rows = [e for e in tbl if _ln(e.tag) == "tr"]
                if int(tbl.get("rowCnt", -1)) != len(rows):
                    errs.append("rowCnt 불일치")
                for tr in rows:
                    for tc in tr:
                        if [ _ln(c.tag) for c in tc] != ["subList", "cellAddr", "cellSpan", "cellSz", "cellMargin"]:
                            errs.append("tc 자식 순서 위반")
                            break
    return {"ok": not errs, "errors": errs[:20]}


def table_pairs(path: Path) -> list[tuple[str, str]]:
    """section0.xml 의 표에서 (1열, 2열) 텍스트 쌍을 되읽는다(패키저 코드 미사용)."""
    with zipfile.ZipFile(path) as z:
        sec = ET.fromstring(z.read("Contents/section0.xml"))
    out = []
    for tr in (e for e in sec.iter() if _ln(e.tag) == "tr"):
        cells = ["".join(t.text or "" for t in tc.iter() if _ln(t.tag) == "t") for tc in tr if _ln(tc.tag) == "tc"]
        if len(cells) >= 2:
            out.append((cells[0], cells[1]))
    return out
