"""테스트용 합성 양식 5종(가상 인물·학교, 외부 데이터 0)."""
from __future__ import annotations

SAMPLES: dict[str, dict] = {
    "gajeong_tongsin": {"fmt": "가정통신문", "title": "2026학년도 겨울방학 생활 안내", "fields": [
        ("notice_no", "통지-2026-4821"), ("recipient", "전 학년 학생 및 학부모"), ("issue_date", "2026-12-15"),
        ("period", "2026-12-24 ~ 2027-02-05"), ("contact", "가상초등학교 행정실 000-0000-0000"),
        ("body", "방학 중 규칙적인 생활과 안전 수칙을 지켜 주시기 바랍니다.")]},
    "award": {"fmt": "상장", "title": "상 장", "fields": [
        ("award_no", "제 2026-017 호"), ("category", "모범상"), ("recipient", "김가상 (3학년 2반)"),
        ("reason", "평소 학업에 성실하고 친구들에게 모범이 되어 이 상장을 수여함"),
        ("issue_date", "2026-12-20"), ("issuer", "가상중학교장 박가상")]},
    "saenggibu": {"fmt": "세부능력 및 특기사항 요약", "title": "교과 세부능력 및 특기사항(요약)", "fields": [
        ("student", "이가상 (2학년 5반 12번)"), ("subject", "국어"),
        ("summary", "토론 수업에서 근거를 들어 주장을 펼치고 상대 의견을 경청하며 논리적으로 반박함."),
        ("growth", "독서 감상문 쓰기 활동을 통해 비판적 읽기 능력이 향상됨."), ("teacher", "최가상")]},
    "gongmun": {"fmt": "공문", "title": "기안문", "fields": [
        ("serial_no", "2026-532"), ("doc_date", "2026-11-29"), ("department", "가상교육지원청 행정지원과"),
        ("recipient", "관내 각급 학교장"), ("title", "2027학년도 방과후학교 운영 계획 제출 안내"),
        ("deadline", "2026-12-18"), ("attachment", "붙임 1. 운영 계획서 서식 1부.  끝.")]},
    "special_chars": {"fmt": "통지서", "title": "특수문자 <시험> & \"인용\" 🎓", "fields": [
        ("notice_no", "통지-2026-0001 & <A>"), ("quote", 'He said "안녕" & left <br/> 그리고 \'작은따옴표\''),
        ("emoji", "합격 🎉🎓 축하해요 👨‍👩‍👧"), ("hanja", "敎育 學校 家庭通信文 金大中"),
        ("amp", "&amp; &lt;tag&gt; ]]> <![CDATA[x]]>"),
        ("long", "가나다라마바사아자차카타파하 " * 40 + "끝"), ("ctrl", "제어\x01문자\x08제거\t탭")]},
}
