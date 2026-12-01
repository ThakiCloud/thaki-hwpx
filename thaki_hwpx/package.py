"""결정론 HWPX 패키저 — render.render_section 출력을 감싸 한컴오피스용 완전한 .hwpx(zip) 로 만든다.

LLM 불필요·네트워크 불필요. 같은 입력 → 같은 바이트(ZipInfo 시각 고정).

규격 참고(공개 OWPML/HWPX 구조 문서·오픈소스 구조를 참고해 직접 작성 — 제3자 코드 미포함. 한컴오피스 실제 열기는 미검증):
- OWPML(KS X 6101) 네임스페이스 http://www.hancom.co.kr/hwpml/2011/{head,section,paragraph,...}
- hancom-io/hwpx-owpml-model  https://github.com/hancom-io/hwpx-owpml-model
- python-hwpx                 https://github.com/airmang/python-hwpx
- kordoc                      https://github.com/chrisryugj/kordoc
패키지 레이아웃: mimetype(첫 엔트리·STORED) / version.xml / settings.xml / META-INF/{container,manifest}.xml /
Contents/{content.hpf,header.xml,section0.xml} / Preview/PrvText.txt
"""
from __future__ import annotations

import re
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

from . import render as R

XML_DECL = '<?xml version="1.0" encoding="UTF-8" standalone="yes" ?>'
NS_HEAD = "http://www.hancom.co.kr/hwpml/2011/head"
NS_PARA = "http://www.hancom.co.kr/hwpml/2011/paragraph"
NS_SEC = "http://www.hancom.co.kr/hwpml/2011/section"
NS_CORE = "http://www.hancom.co.kr/hwpml/2011/core"
NS_APP = "http://www.hancom.co.kr/hwpml/2011/app"

# A4 (HWPUNIT, 1/7200 inch): 210x297mm
PAGE_W, PAGE_H = 59528, 84186
MARGIN_LR, MARGIN_T, MARGIN_B, MARGIN_HF = 8504, 5668, 4252, 4252
TEXT_W = PAGE_W - 2 * MARGIN_LR          # 42520
ROW_H = 2400
COL_W = (12000, TEXT_W - 12000)

_ILLEGAL = re.compile("[\x00-\x08\x0b\x0c\x0e-\x1f￾￿]")


def clean(s: str) -> str:
    """XML 1.0 에서 허용되지 않는 제어문자 제거(탭·개행은 공백으로)."""
    return _ILLEGAL.sub("", str(s)).replace("\t", " ").replace("\r\n", " ").replace("\n", " ").replace("\r", " ")


# ------------------------------------------------------------------ header.xml
def _fontfaces() -> str:
    langs = ["HANGUL", "LATIN", "HANJA", "JAPANESE", "OTHER", "SYMBOL", "USER"]
    out = []
    for lg in langs:
        out.append(f'<hh:fontface lang="{lg}" fontCnt="1"><hh:font id="0" face="함초롬바탕" type="TTF" isEmbedded="0">'
                   f'<hh:typeInfo familyType="FCAT_GOTHIC" weight="6" proportion="4" contrast="0" strokeVariation="1" '
                   f'armStyle="1" letterform="1" midline="1" xHeight="1"/></hh:font></hh:fontface>')
    return f'<hh:fontfaces itemCnt="{len(langs)}">{"".join(out)}</hh:fontfaces>'


def _border_fills() -> str:
    def bf(i, line):
        side = lambda n: f'<hh:{n} type="{line}" width="0.12 mm" color="#000000"/>'
        return (f'<hh:borderFill id="{i}" threeD="0" shadow="0" centerLine="NONE" breakCellSeparateLine="0">'
                f'<hh:slash type="NONE" Crooked="0" isCounter="0"/><hh:backSlash type="NONE" Crooked="0" isCounter="0"/>'
                f'{side("leftBorder")}{side("rightBorder")}{side("topBorder")}{side("bottomBorder")}'
                f'<hh:diagonal type="SOLID" width="0.1 mm" color="#000000"/></hh:borderFill>')
    return f'<hh:borderFills itemCnt="2">{bf(1, "NONE")}{bf(2, "SOLID")}</hh:borderFills>'


def _char_props() -> str:
    def cp(i, height, bold):
        return (f'<hh:charPr id="{i}" height="{height}" textColor="#000000" shadeColor="none" useFontSpace="0" useKerning="0" '
                f'symMark="NONE" borderFillIDRef="1"><hh:fontRef hangul="0" latin="0" hanja="0" japanese="0" other="0" symbol="0" user="0"/>'
                f'<hh:ratio hangul="100" latin="100" hanja="100" japanese="100" other="100" symbol="100" user="100"/>'
                f'<hh:spacing hangul="0" latin="0" hanja="0" japanese="0" other="0" symbol="0" user="0"/>'
                f'<hh:relSz hangul="100" latin="100" hanja="100" japanese="100" other="100" symbol="100" user="100"/>'
                f'<hh:offset hangul="0" latin="0" hanja="0" japanese="0" other="0" symbol="0" user="0"/>'
                f'{"<hh:bold/>" if bold else ""}'
                f'<hh:underline type="NONE" shape="SOLID" color="#000000"/><hh:strikeout shape="NONE" color="#000000"/>'
                f'<hh:outline type="NONE"/><hh:shadow type="NONE" color="#C0C0C0" offsetX="10" offsetY="10"/></hh:charPr>')
    return f'<hh:charProperties itemCnt="2">{cp(0, 1000, False)}{cp(1, 1600, True)}</hh:charProperties>'


def _para_props() -> str:
    def pp(i, align):
        return (f'<hh:paraPr id="{i}" tabPrIDRef="0" condense="0" fontLineHeight="0" snapToGrid="1" suppressLineNumbers="0" checked="0">'
                f'<hh:align horizontal="{align}" vertical="BASELINE"/><hh:heading type="NONE" idRef="0" level="0"/>'
                f'<hh:breakSetting breakLatinWord="KEEP_WORD" breakNonLatinWord="KEEP_WORD" widowOrphan="0" keepWithNext="0" '
                f'keepLines="0" pageBreakBefore="0" lineWrap="BREAK"/><hh:autoSpacing eAsianEng="0" eAsianNum="0"/>'
                f'<hh:margin><hc:intent value="0" unit="HWPUNIT"/><hc:left value="0" unit="HWPUNIT"/><hc:right value="0" unit="HWPUNIT"/>'
                f'<hc:prev value="0" unit="HWPUNIT"/><hc:next value="0" unit="HWPUNIT"/></hh:margin>'
                f'<hh:lineSpacing type="PERCENT" value="160" unit="HWPUNIT"/>'
                f'<hh:border borderFillIDRef="1" offsetLeft="0" offsetRight="0" offsetTop="0" offsetBottom="0" connect="0" ignoreMargin="0"/></hh:paraPr>')
    return f'<hh:paraProperties itemCnt="2">{pp(0, "JUSTIFY")}{pp(1, "CENTER")}</hh:paraProperties>'


def _styles() -> str:
    def st(i, name, en, pp, cp):
        return (f'<hh:style id="{i}" type="PARA" name="{name}" engName="{en}" paraPrIDRef="{pp}" charPrIDRef="{cp}" '
                f'nextStyleIDRef="{i}" langID="1042" lockForm="0"/>')
    return f'<hh:styles itemCnt="2">{st(0, "바탕글", "Normal", 0, 0)}{st(1, "제목", "Title", 1, 1)}</hh:styles>'


def header_xml() -> str:
    return (f'{XML_DECL}<hh:head xmlns:hh="{NS_HEAD}" xmlns:hc="{NS_CORE}" xmlns:hp="{NS_PARA}" xmlns:hs="{NS_SEC}" '
            f'version="1.4" secCnt="1"><hh:beginNum page="1" footnote="1" endnote="1" pic="1" tbl="1" equation="1"/>'
            f'<hh:refList>{_fontfaces()}{_border_fills()}{_char_props()}'
            f'<hh:tabProperties itemCnt="1"><hh:tabPr id="0" autoTabLeft="0" autoTabRight="0"/></hh:tabProperties>'
            f'{_para_props()}{_styles()}</hh:refList>'
            f'<hh:compatibleDocument targetProgram="HWP2018"><hh:layoutCompatibility/></hh:compatibleDocument>'
            f'<hh:docOption><hh:linkinfo path="" pageInherit="0" footnoteInherit="0"/></hh:docOption></hh:head>')


# ------------------------------------------------------------------ section 후처리
SEC_PR = (f'<hp:secPr id="" textDirection="HORIZONTAL" spaceColumns="1134" tabStop="8000" tabStopVal="4000" tabStopUnit="HWPUNIT" '
          f'outlineShapeIDRef="0" memoShapeIDRef="0" textVerticalWidthHead="0" masterPageCnt="0">'
          f'<hp:grid lineGrid="0" charGrid="0" wonggojiFormat="0"/><hp:startNum pageStartsOn="BOTH" page="0" pic="0" tbl="0" equation="0"/>'
          f'<hp:visibility hideFirstHeader="0" hideFirstFooter="0" hideFirstMasterPage="0" border="SHOW_ALL" fill="SHOW_ALL" '
          f'hideFirstPageNum="0" hideFirstEmptyLine="0" showLineNumber="0"/>'
          f'<hp:pagePr landscape="WIDELY" width="{PAGE_W}" height="{PAGE_H}" gutterType="LEFT_ONLY">'
          f'<hp:margin header="{MARGIN_HF}" footer="{MARGIN_HF}" gutter="0" left="{MARGIN_LR}" right="{MARGIN_LR}" '
          f'top="{MARGIN_T}" bottom="{MARGIN_B}"/></hp:pagePr></hp:secPr>'
          f'<hp:ctrl><hp:colPr id="" type="NEWSPAPER" layout="LEFT" colCount="1" sameSz="1" sameGap="0"/></hp:ctrl>')


def enrich_tables(sec: str) -> str:
    """render_section 의 표를 한컴이 요구하는 최소 속성(sz/pos/inMargin, tc 의 subList·cellAddr·cellSpan·cellSz·cellMargin 순서)으로 보강."""
    pid = [0]

    def nid() -> int:
        pid[0] += 1
        return 1000000 + pid[0]

    # 1) 셀 재구성: <hp:tc><hp:cellAddr/><hp:subList>..</hp:subList></hp:tc>
    def tc(m):
        col, row, inner = m.group(1), m.group(2), m.group(3)
        w = COL_W[int(col)] if int(col) < len(COL_W) else COL_W[-1]
        return (f'<hp:tc name="" header="0" hasMargin="0" protect="0" editable="0" dirty="0" borderFillIDRef="2">'
                f'<hp:subList id="" textDirection="HORIZONTAL" lineWrap="BREAK" vertAlign="CENTER" linkListIDRef="0" '
                f'linkListNextIDRef="0" textWidth="0" textHeight="0" hasTextRef="0" hasNumRef="0">{inner}</hp:subList>'
                f'<hp:cellAddr colAddr="{col}" rowAddr="{row}"/><hp:cellSpan colSpan="1" rowSpan="1"/>'
                f'<hp:cellSz width="{w}" height="{ROW_H}"/><hp:cellMargin left="510" right="510" top="141" bottom="141"/></hp:tc>')
    sec = re.sub(r'<hp:tc><hp:cellAddr colAddr="(\d+)" rowAddr="(\d+)"/><hp:subList>(.*?)</hp:subList></hp:tc>', tc, sec, flags=re.S)

    # 2) 표 시작 태그
    def tbl(m):
        rows, cols = int(m.group(1)), int(m.group(2))
        return (f'<hp:tbl id="{nid()}" zOrder="0" numberingType="TABLE" textWrap="TOP_AND_BOTTOM" textFlow="BOTH_SIDES" lock="0" '
                f'dropcapstyle="None" pageBreak="CELL" repeatHeader="0" rowCnt="{rows}" colCnt="{cols}" cellSpacing="0" '
                f'borderFillIDRef="2" noAdjust="0"><hp:sz width="{TEXT_W}" widthRelTo="ABSOLUTE" height="{ROW_H * max(rows, 1)}" heightRelTo="ABSOLUTE" protect="0"/>'
                f'<hp:pos treatAsChar="1" affectLSpacing="0" flowWithText="1" allowOverlap="0" holdAnchorAndSO="0" '
                f'vertRelTo="PARA" horzRelTo="PARA" vertAlign="TOP" horzAlign="LEFT" vertOffset="0" horzOffset="0"/>'
                f'<hp:outMargin left="0" right="0" top="0" bottom="0"/><hp:inMargin left="510" right="510" top="141" bottom="141"/>')
    sec = re.sub(r'<hp:tbl rowCnt="(\d+)" colCnt="(\d+)">', tbl, sec)

    # 3) 문단·런 속성 보강 (표를 담는 문단은 속성 없음)
    sec = sec.replace('<hp:p><hp:run>', '<hp:p paraPrIDRef="0" styleIDRef="0"><hp:run charPrIDRef="0">')
    def para(m):
        return (f'<hp:p id="{nid()}" paraPrIDRef="{m.group(1)}" styleIDRef="{m.group(2)}" pageBreak="0" columnBreak="0" merged="0">')
    sec = re.sub(r'<hp:p paraPrIDRef="(\d+)" styleIDRef="(\d+)">', para, sec)
    return sec


def section_xml(fmt: str, fields: list[tuple[str, str]], title: str | None = None) -> str:
    fields = [(clean(k), clean(v)) for k, v in fields]
    raw = R.render_section(clean(fmt), fields, clean(title) if title else None)
    # 루트 네임스페이스에 hc/hh 도 선언(secPr 하위 참조 대비) — 문자열 후처리
    raw = raw.replace(f'<hs:sec {R.NS}>', f'<hs:sec {R.NS}>', 1)
    body = enrich_tables(raw)
    # 첫 문단(제목) 첫 run 에 secPr 삽입 — 한컴은 섹션 첫 문단의 secPr 로 용지 설정을 읽는다
    body, n = re.subn(r'(<hp:run charPrIDRef="0">)(<hp:t>)', lambda m: m.group(1) + SEC_PR + m.group(2), body, count=1)
    if n != 1:
        raise ValueError("첫 문단 run 을 찾지 못함")
    return XML_DECL + body


# ------------------------------------------------------------------ 패키지
def _content_hpf(title: str) -> str:
    return (f'{XML_DECL}<opf:package xmlns:opf="http://www.idpf.org/2007/opf/" xmlns:dc="http://purl.org/dc/elements/1.1/" '
            f'version="" unique-identifier="" id=""><opf:metadata><opf:title>{escape(title)}</opf:title><opf:language>ko</opf:language></opf:metadata>'
            f'<opf:manifest><opf:item id="header" href="Contents/header.xml" media-type="application/xml"/>'
            f'<opf:item id="section0" href="Contents/section0.xml" media-type="application/xml"/>'
            f'<opf:item id="settings" href="settings.xml" media-type="application/xml"/></opf:manifest>'
            f'<opf:spine><opf:itemref idref="header" linear="yes"/><opf:itemref idref="section0" linear="yes"/></opf:spine></opf:package>')


def _manifest_xml() -> str:
    return (f'{XML_DECL}<odf:manifest xmlns:odf="urn:oasis:names:tc:opendocument:xmlns:manifest:1.0">'
            f'<odf:file-entry odf:full-path="/" odf:media-type="application/hwp+zip"/>'
            f'<odf:file-entry odf:full-path="Contents/content.hpf" odf:media-type="application/hwpml-package+xml"/>'
            f'<odf:file-entry odf:full-path="Contents/header.xml" odf:media-type="application/xml"/>'
            f'<odf:file-entry odf:full-path="Contents/section0.xml" odf:media-type="application/xml"/>'
            f'<odf:file-entry odf:full-path="settings.xml" odf:media-type="application/xml"/>'
            f'<odf:file-entry odf:full-path="Preview/PrvText.txt" odf:media-type="text/plain"/></odf:manifest>')


CONTAINER = (f'{XML_DECL}<ocf:container xmlns:ocf="urn:oasis:names:tc:opendocument:xmlns:container" '
             f'xmlns:hpf="http://www.hancom.co.kr/schema/2011/hpf"><ocf:rootfiles>'
             f'<ocf:rootfile full-path="Contents/content.hpf" media-type="application/hwpml-package+xml"/>'
             f'<ocf:rootfile full-path="Preview/PrvText.txt" media-type="text/plain"/></ocf:rootfiles></ocf:container>')
# 속성명 철자 'tagetApplication' 은 한컴오피스 한글 12·13 이 저장한 HWPX 5개 전부와 같다(OWPML 원래 철자, 오타 아님).
# 1130 rhwp 대조 검사(bench/hwpx_rhwp_check.py struct_diff)에서 'targetApplication' 은 한컴 파일에 없는 속성으로 나왔다.
VERSION = (f'{XML_DECL}<hv:HCFVersion xmlns:hv="http://www.hancom.co.kr/hwpml/2011/version" tagetApplication="WORDPROCESSOR" '
           f'major="5" minor="1" micro="0" buildNumber="0" os="1" xmlVersion="1.4" application="thaki-eduos" appVersion="1.0"/>')
SETTINGS = (f'{XML_DECL}<ha:HWPApplicationSetting xmlns:ha="{NS_APP}" xmlns:config="urn:oasis:names:tc:opendocument:xmlns:config:1.0">'
            f'<ha:CaretPosition listIDRef="0" paraIDRef="0" pos="0"/></ha:HWPApplicationSetting>')

_FIXED_TIME = (2026, 11, 29, 0, 0, 0)


def build_hwpx(fmt: str, fields: list[tuple[str, str]], title: str | None = None, out_path: str | Path = "out.hwpx") -> Path:
    fields = [(clean(k), clean(v)) for k, v in fields]
    ttl = clean(title or fmt)
    prv = "\n".join([ttl] + [f"{k}: {v}" for k, v in fields]) + "\n"
    entries = [
        ("Contents/content.hpf", _content_hpf(ttl)),
        ("Contents/header.xml", header_xml()),
        ("Contents/section0.xml", section_xml(fmt, fields, title)),
        ("META-INF/container.xml", CONTAINER),
        ("META-INF/manifest.xml", _manifest_xml()),
        ("version.xml", VERSION),
        ("settings.xml", SETTINGS),
        ("Preview/PrvText.txt", prv),
    ]
    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out, "w") as z:
        zi = zipfile.ZipInfo("mimetype", _FIXED_TIME)
        zi.compress_type = zipfile.ZIP_STORED
        z.writestr(zi, "application/hwp+zip")
        for name, data in entries:
            zi = zipfile.ZipInfo(name, _FIXED_TIME)
            zi.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(zi, data.encode("utf-8"))
    return out
