# -*- coding: utf-8 -*-
"""단단콩 12월 머니 클럽 패스 — PDF 빌더 (크림·샴페인 골드)"""
import os
from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import HexColor
from reportlab.lib.units import mm
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Flowable,
                                Paragraph, PageBreak, NextPageTemplate, Spacer, Table, TableStyle, KeepTogether)

HERE = os.path.dirname(os.path.abspath(__file__))
FONT_DIR = os.path.join(HERE, "..", "..", "digital_products", "fonts")
F = lambda n: os.path.join(FONT_DIR, n)

pdfmetrics.registerFont(TTFont("PlexR", F("IBMPlexSansKR-Regular.ttf")))
pdfmetrics.registerFont(TTFont("PlexM", F("IBMPlexSansKR-Medium.ttf")))
pdfmetrics.registerFont(TTFont("PlexS", F("IBMPlexSansKR-SemiBold.ttf")))
pdfmetrics.registerFont(TTFont("PlexB", F("IBMPlexSansKR-Bold.ttf")))
pdfmetrics.registerFont(TTFont("MyungR", F("NanumMyeongjo-Regular.ttf")))
pdfmetrics.registerFont(TTFont("MyungB", F("NanumMyeongjo-Bold.ttf")))

PAGE_W, PAGE_H = A4
ML = MR = 20 * mm
MT = 19 * mm
MB = 18 * mm
CW = PAGE_W - ML - MR

CREAM = HexColor("#FBF7F0")
CREAM2 = HexColor("#F5EDE1")
INK = HexColor("#2B2622")
SUB = HexColor("#7A6E62")
GOLD = HexColor("#A98650")
GOLD_L = HexColor("#C9A961")
LINE = HexColor("#E3D6C3")
WHITE = HexColor("#FFFFFF")


def esc(t):
    # 본문은 전부 직접 작성한 문장이라 <b> 같은 표기만 남기고 & 만 이스케이프한다.
    return str(t).replace("&", "&amp;")


def nl(t):
    return esc(t).replace("\n", "<br/>")


S = {}
S["body"] = ParagraphStyle("body", fontName="PlexR", fontSize=9.3, leading=15.6, textColor=INK, wordWrap="CJK")
S["body_tight"] = ParagraphStyle("bt", fontName="PlexR", fontSize=8.7, leading=13.6, textColor=INK, wordWrap="CJK")
S["small"] = ParagraphStyle("sm", fontName="PlexR", fontSize=8.0, leading=12.6, textColor=SUB, wordWrap="CJK")
S["h2"] = ParagraphStyle("h2", fontName="PlexB", fontSize=16.5, leading=23, textColor=INK, wordWrap="CJK")
S["h3"] = ParagraphStyle("h3", fontName="PlexS", fontSize=11.2, leading=16.5, textColor=INK, wordWrap="CJK")
S["cell"] = ParagraphStyle("cell", fontName="PlexR", fontSize=8.0, leading=12.4, textColor=INK, wordWrap="CJK")
S["cell_b"] = ParagraphStyle("cellb", fontName="PlexS", fontSize=8.0, leading=12.4, textColor=INK, wordWrap="CJK")
S["cell_h"] = ParagraphStyle("cellh", fontName="PlexM", fontSize=7.6, leading=11.6, textColor=HexColor("#6B5B47"), wordWrap="CJK")
S["quote"] = ParagraphStyle("quote", fontName="MyungR", fontSize=10.4, leading=18, textColor=HexColor("#4A3F33"), wordWrap="CJK")


class Rule(Flowable):
    def __init__(self, thickness=0.7, color=None, space_before=0, space_after=0):
        super().__init__()
        self.t = thickness
        self.color = color or LINE
        self.sb = space_before
        self.sa = space_after
        self.height = thickness + space_before + space_after

    def wrap(self, aw, ah):
        self.width = aw
        return (aw, self.height)

    def draw(self):
        c = self.canv
        c.setStrokeColor(self.color)
        c.setLineWidth(self.t)
        c.line(0, self.sa, self.width, self.sa)


class Card(Flowable):
    """둥근 카드 안에 flowable 묶음"""
    def __init__(self, parts, bg=WHITE, border=LINE, padx=5.4 * mm, pady=4.6 * mm,
                 radius=3.0 * mm, gap=2.6 * mm, bar=None):
        super().__init__()
        self.parts = parts
        self.bg, self.border, self.padx, self.pady = bg, border, padx, pady
        self.radius, self.gap, self.bar = radius, gap, bar

    def wrap(self, aw, ah):
        self.width = aw
        inner = aw - 2 * self.padx
        h = 0
        for i, p in enumerate(self.parts):
            _, ph = p.wrap(inner, ah)
            h += ph + (self.gap if i else 0)
        self.height = h + 2 * self.pady
        return (aw, self.height)

    def draw(self):
        c = self.canv
        c.setFillColor(self.bg)
        c.roundRect(0, 0, self.width, self.height, self.radius, stroke=0, fill=1)
        if self.border is not None:
            c.setStrokeColor(self.border)
            c.setLineWidth(0.6)
            c.roundRect(0, 0, self.width, self.height, self.radius, stroke=1, fill=0)
        if self.bar is not None:
            c.setFillColor(self.bar)
            c.roundRect(0, self.radius, 1.5 * mm, self.height - 2 * self.radius, 0.75 * mm, stroke=0, fill=1)
        y = self.height - self.pady
        for i, p in enumerate(self.parts):
            _, ph = p.wrap(self.width - 2 * self.padx, self.height)
            y -= ph
            p.drawOn(c, self.padx + (2.0 * mm if self.bar else 0), y)
            if i < len(self.parts) - 1:
                y -= self.gap


def section_label(kicker):
    return Paragraph(
        '<font name="PlexM" size="7.6" color="#A98650">%s</font>' % esc(kicker.upper()),
        ParagraphStyle("kick", fontName="PlexM", fontSize=7.6, leading=12, textColor=GOLD, wordWrap="CJK"))


def bullets(items, style=None):
    style = style or S["body"]
    out = []
    for it in items:
        out.append(Paragraph('<font color="#A98650">·</font>&nbsp;&nbsp;' + nl(it), style))
        out.append(Spacer(1, 1.4 * mm))
    return out


def table(header, rows, widths, head_bg=CREAM2, zebra=True):
    data = [[Paragraph(esc(h), S["cell_h"]) for h in header]]
    for r in rows:
        data.append([Paragraph(c if c.startswith("<") else esc(c), S["cell"]) for c in r])
    t = Table(data, colWidths=widths, repeatRows=1)
    style = [
        ("BACKGROUND", (0, 0), (-1, 0), head_bg),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 3.0 * mm),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3.0 * mm),
        ("LEFTPADDING", (0, 0), (-1, -1), 2.6 * mm),
        ("RIGHTPADDING", (0, 0), (-1, -1), 2.6 * mm),
        ("LINEBELOW", (0, 0), (-1, -2), 0.4, LINE),
        ("LINEBELOW", (0, -1), (-1, -1), 0.7, GOLD_L),
    ]
    if zebra:
        for i in range(1, len(data)):
            if i % 2 == 0:
                style.append(("BACKGROUND", (0, i), (-1, i), HexColor("#FDFBF7")))
    t.setStyle(TableStyle(style))
    return t


# ------------------------------------------------------------------ page frames
def on_cover(c, doc):
    c.setFillColor(CREAM)
    c.rect(0, 0, PAGE_W, PAGE_H, stroke=0, fill=1)
    # gold frame
    c.setStrokeColor(GOLD_L)
    c.setLineWidth(1.0)
    c.rect(13 * mm, 13 * mm, PAGE_W - 26 * mm, PAGE_H - 26 * mm, stroke=1, fill=0)
    c.setLineWidth(0.4)
    c.rect(15 * mm, 15 * mm, PAGE_W - 30 * mm, PAGE_H - 30 * mm, stroke=1, fill=0)


def on_page(c, doc):
    c.setFillColor(CREAM)
    c.rect(0, 0, PAGE_W, PAGE_H, stroke=0, fill=1)
    # footer
    c.setStrokeColor(LINE)
    c.setLineWidth(0.5)
    c.line(ML, 14 * mm, PAGE_W - MR, 14 * mm)
    c.setFont("PlexR", 7.2)
    c.setFillColor(SUB)
    c.drawString(ML, 10 * mm, "단단콩 머니 클럽 · 2026년 12월 패스")
    c.drawRightString(PAGE_W - MR, 10 * mm, "%02d" % doc.page)


doc = BaseDocTemplate(os.path.join(HERE, "..", "단단콩_12월_머니클럽_패스.pdf"),
                      pagesize=A4, leftMargin=ML, rightMargin=MR,
                      topMargin=MT, bottomMargin=MB,
                      title="단단콩 12월 머니 클럽 패스", author="단단콩")
frame_cover = Frame(20 * mm, 20 * mm, PAGE_W - 40 * mm, PAGE_H - 40 * mm, id="cover",
                    leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
frame_body = Frame(ML, MB, CW, PAGE_H - MT - MB, id="body",
                   leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
doc.addPageTemplates([
    PageTemplate(id="Cover", frames=[frame_cover], onPage=on_cover),
    PageTemplate(id="Body", frames=[frame_body], onPage=on_page),
])

E = []

# ============================================================ 표지
E.append(Spacer(1, 22 * mm))
E.append(Paragraph('<font name="PlexM" size="8.6" color="#A98650">DANDAN MONEY CLUB</font>',
                   ParagraphStyle("cv1", fontName="PlexM", fontSize=8.6, leading=13, alignment=TA_CENTER)))
E.append(Spacer(1, 10 * mm))
E.append(Paragraph('<font name="MyungR" size="15" color="#C9A961">❖ &nbsp;2026 WINTER&nbsp; ❖</font>',
                   ParagraphStyle("cr", fontName="MyungR", fontSize=15, leading=22, alignment=TA_CENTER)))
E.append(Spacer(1, 6 * mm))
E.append(Paragraph("단단콩 머니 클럽", ParagraphStyle(
    "cv2", fontName="MyungB", fontSize=30, leading=38, alignment=TA_CENTER, textColor=INK)))
E.append(Spacer(1, 3 * mm))
E.append(Paragraph("12월 패스", ParagraphStyle(
    "cv3", fontName="MyungR", fontSize=19, leading=27, alignment=TA_CENTER, textColor=GOLD)))
E.append(Spacer(1, 7 * mm))
E.append(Paragraph("지원금 · 공모전 · 부업 · 체험단<br/>한 달 알짜만 골라 담은 실전 리포트",
                   ParagraphStyle("cv4", fontName="PlexR", fontSize=10.4, leading=19,
                                  alignment=TA_CENTER, textColor=SUB)))
E.append(Spacer(1, 16 * mm))
E.append(Paragraph('<font name="PlexM" size="9.4" color="#6B5B47">2026년 12월호 &nbsp;·&nbsp; VOL. 01</font>',
                   ParagraphStyle("cv5", fontName="PlexM", fontSize=9.4, leading=14, alignment=TA_CENTER)))
E.append(Spacer(1, 4 * mm))
E.append(Rule(thickness=0.5, color=GOLD_L))
E.append(Spacer(1, 4 * mm))
E.append(Paragraph("단단콩의 취향기록 · 단단한 일상 꿀머니",
                   ParagraphStyle("cv6", fontName="PlexR", fontSize=8.6, leading=14,
                                  alignment=TA_CENTER, textColor=SUB)))
E.append(NextPageTemplate("Body"))
E.append(PageBreak())

# ============================================================ 목차 + 사용법
E.append(section_label("Contents"))
E.append(Spacer(1, 2.4 * mm))
E.append(Paragraph("이번 호, 이렇게 쓰세요", S["h2"]))
E.append(Spacer(1, 4 * mm))
E.append(Paragraph(
    "돈이 되는 정보는 늘 흩어져 있어요. 이 리포트는 12월 한 달 동안 <b>실제로 열려 있는 것</b>만 "
    "골라서 한 파일에 담았습니다. 읽고 끝내지 말고, 아래 3단계대로 손을 움직여 보세요.", S["body"]))
E.append(Spacer(1, 5 * mm))

E.append(Card([
    Paragraph("STEP 1 &nbsp;오늘 30분 — 내 자격 확인", S["h3"]),
    Paragraph("Part 1의 지원금 표를 보며 '지금 상시로 신청되는 것' 중 내 조건에 맞는 곳을 2개만 표시하세요. "
              "지원금은 대부분 신청 순서·모집 인원이 있어서, 확인한 날 신청까지 끝내는 편이 좋습니다.", S["body_tight"]),
], bg=WHITE, bar=GOLD_L))
E.append(Spacer(1, 3.5 * mm))
E.append(Card([
    Paragraph("STEP 2 &nbsp;이번 주 2시간 — 공모전 1건 접수", S["h3"]),
    Paragraph("Part 2의 마감 캘린더에서 '글·영상으로 1~2시간이면 끝나는 것' 1건을 골라 접수하세요. "
              "큰 상금보다 <b>접수 완료 횟수</b>가 실력을 만듭니다. 하루에 하나씩, 7일이면 7건이에요.", S["body_tight"]),
], bg=WHITE, bar=GOLD_L))
E.append(Spacer(1, 3.5 * mm))
E.append(Card([
    Paragraph("STEP 3 &nbsp;이번 달 1주일 — 부업 첫 물건 올리기", S["h3"]),
    Paragraph("Part 3의 채널 표에서 하나를 골라 <b>9,900원짜리 디지털 상품 1개</b>를 올려 보세요. "
              "완벽한 상품보다 '올라가 있는 상품'이 있어야 링크를 뿌릴 수 있습니다.", S["body_tight"]),
], bg=WHITE, bar=GOLD_L))

E.append(Spacer(1, 7 * mm))
E.append(Rule())
E.append(Spacer(1, 5 * mm))

toc_rows = [
    ["PART 1", "12월 지원금 — 지금 신청되는 돈부터", "청년 지원금 8종 자격·금액 한눈에, 상시 vs 모집 시즌 구분", "03"],
    ["PART 2", "12월 공모전 마감 캘린더", "12-08 ~ 2027-02, 상금·자격·형식·제출물까지", "04"],
    ["PART 3", "부업 채널 6곳 비교", "래피드·크몽·스마트스토어·마플샵·오늘의집·애디움", "06"],
    ["PART 4", "체험단 합격 이후 실수 줄이기", "사진 장수·필수 컷·대가성 문구·정산 서류", "07"],
    ["PART 5", "7일 실행 플랜 + 이번 달 체크리스트", "하루 1개씩, 체크하며 지우는 표", "08"],
]
toc_data = [[Paragraph(esc(a), S["cell_h"]), Paragraph("<b>" + esc(b) + "</b>", S["cell"]),
             Paragraph(esc(c), S["small"]), Paragraph(esc(d), S["cell_h"])] for a, b, c, d in toc_rows]
tt = Table(toc_data, colWidths=[16 * mm, 52 * mm, CW - 16 * mm - 52 * mm - 12 * mm, 12 * mm])
tt.setStyle(TableStyle([
    ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ("TOPPADDING", (0, 0), (-1, -1), 3.2 * mm),
    ("BOTTOMPADDING", (0, 0), (-1, -1), 3.2 * mm),
    ("LEFTPADDING", (0, 0), (-1, -1), 1 * mm),
    ("LINEBELOW", (0, 0), (-1, -2), 0.4, LINE),
    ("ALIGN", (3, 0), (3, -1), "RIGHT"),
]))
E.append(tt)
E.append(Spacer(1, 5 * mm))
E.append(Paragraph("※ 이 리포트의 금액·일정은 2026년 12월 8일 확인 기준입니다. 지원금·공모전은 주최 기관 사정으로 "
                   "바뀔 수 있으니 신청 전 공고를 한 번 더 확인해 주세요.", S["small"]))
E.append(PageBreak())

# ============================================================ PART 1
E.append(section_label("Part 1 · 지원금"))
E.append(Spacer(1, 2.4 * mm))
E.append(Paragraph("12월 지원금 — 지금 신청되는 돈부터", S["h2"]))
E.append(Spacer(1, 4 * mm))
E.append(Paragraph(
    "지원금은 <b>① 상시 신청</b>과 <b>② 모집 기간이 정해진 것</b>으로 나뉩니다. 12월에 바로 움직일 수 있는 건 "
    "상시 신청 쪽이에요. 아래 표에서 '상시'로 표시된 것부터 확인하세요.", S["body"]))
E.append(Spacer(1, 5 * mm))

sup_rows = [
    ["청년도약계좌", "상시", "만 19~34세 · 개인소득 7,500만원 이하 · 가구소득 중위 180% 이하",
     "5년 만기, 정부기여금 + 이자소득 비과세", "은행 앱에서 가입"],
    ["국민취업지원제도", "상시", "구직 중인 만 15~69세 (1유형은 만 18~34세)",
     "구직촉진수당 월 50만원 × 6개월 + 취업성공수당", "고용24 온라인"],
    ["청년전용 버팀목 전세자금", "상시", "만 34세 이하 무주택 · 부부합산 연소득 5천만원 이하",
     "전세보증금 최대 2억원, 저금리", "기금e든든 / 은행"],
    ["주거급여(임차료)", "상시", "소득인정액 기준 중위 48% 이하 임차 가구",
     "지역·가구원별 기준임대료만큼 매달", "주민센터 · 복지로"],
    ["청년 마음건강 지원", "지자체별", "만 19~34세 청년 (지자체 모집 인원)",
     "전문 심리상담 바우처 회당 지원", "복지로 · 보건소"],
    ["문화누리카드", "연중", "기초생활수급자 · 차상위",
     "연간 문화·여행·체육 이용권", "주민센터 · 앱"],
    ["에너지바우처", "모집 시즌", "수급자·차상위 등 취약계층 (세대원 특성별)",
     "여름·겨울 에너지 비용 지원", "에너지바우처 누리집"],
    ["청년월세 지원", "3월 모집 예상", "만 19~34세 · 무주택 · 월세 거주 · 중위 60% 이하",
     "월 최대 20만원 × 최대 24개월", "복지로 (2026년은 5/29 마감)"],
]
E.append(table(["지원금", "신청", "자격 (핵심)", "받는 것", "어디서"], sup_rows,
               [30 * mm, 18 * mm, CW - 30 * mm - 18 * mm - 36 * mm - 24 * mm, 36 * mm, 24 * mm]))

E.append(Spacer(1, 6 * mm))
E.append(Paragraph("신청 전에 꼭 확인할 3가지", S["h3"]))
E.append(Spacer(1, 2.5 * mm))
E.extend(bullets([
    "<b>소득 기준은 '가구'로 봅니다.</b> 청년월세·내일저축계좌는 내 소득만이 아니라 원가구(부모) 소득까지 봐요. "
    "가족 합산 소득을 모르면 복지로 모의계산으로 먼저 확인하세요.",
    "<b>'상시'와 '모집 기간'을 구분하세요.</b> 청년월세·청년내일저축계좌는 보통 3~6월에만 모집합니다. "
    "지금 안 되는 게 아니라 <b>때가 아닌 것</b>이니, 캘린더에 3월·5월을 미리 적어 두면 놓치지 않아요.",
    "<b>신청은 '내 통장'으로.</b> 대리 신청·수수료를 받는 업체는 대부분 사기입니다. 정부 지원금은 "
    "복지로·고용24·기금e든든 같은 공식 창구에서 본인 인증만으로 무료 신청됩니다.",
]))
E.append(Spacer(1, 5 * mm))
E.append(Card([
    Paragraph('<font name="PlexM" size="8.2" color="#A98650">이번 달 먼저 할 일</font>',
              ParagraphStyle("c1", fontName="PlexM", fontSize=8.2, leading=13, textColor=GOLD)),
    Spacer(1, 1.6 * mm),
    Paragraph("1) 복지로 '모의계산'으로 우리 집 소득 구간 확인 → 2) 청년도약계좌 가입 가능 여부 확인 → "
              "3) 구직 중이면 고용24에서 국민취업지원제도 1유형 신청. 이 세 개면 12월 지원금 점검은 끝입니다.",
              S["body_tight"]),
], bg=WHITE, bar=GOLD))
E.append(PageBreak())

# ============================================================ PART 2 공모전
E.append(section_label("Part 2 · 공모전"))
E.append(Spacer(1, 2.4 * mm))
E.append(Paragraph("12월 공모전 마감 캘린더", S["h2"]))
E.append(Spacer(1, 4 * mm))
E.append(Paragraph(
    "2026년 12월 6일 기준, <b>마감이 남았고 · 참가비 0원 · 개인 참가 가능 · 상금이 있는</b> 건만 모았습니다. "
    "AI 영상 공모전이 유난히 많은 달이라, 영상 편집이 익숙하다면 이번 달이 기회예요.", S["body"]))
E.append(Spacer(1, 5 * mm))

cal_rows = [
    ["12-08 (화) 23:59", "삼색이수 브랜드 홍보 AI 숏폼", "총 100만", "15~60초 세로 영상"],
    ["12-10 (목) 18:00", "홍인삼과 함께하는 인삼 숏폼", "총 300만", "15~60초 세로 + 구글폼"],
    ["12-10 (목) 23:59", "춘천MBC AI영상 공모전", "총 490만", "주제 6개 중 택1, 이메일"],
    ["12-12 (토) 밤", "VIVID RE:PLAY AI 영상", "총 2,000만", "30~120초 + 프롬프트"],
    ["12-13 (일)", "사회연대경제 AI 뮤직비디오", "상품권 22점", "2분 내외 16:9"],
    ["12-15 (화)", "RAYPLE AI 콘텐츠 공모전", "편당 20~100만", "숏폼 20편 선정"],
    ["12-15 (화)", "통일공감 창작노래", "총 800만", "2분 이상 곡 + 악보 PDF"],
    ["12-16 (수) 16:00", "AI가 상상하는 중국 영상", "총 110만", "2~5분 16:9, 이메일"],
    ["12-17 (목)", "제60회 단종문화제 슬로건", "총 200만", "슬로건 10자 + 의미 300자"],
    ["12-18 (금) 18:00", "미디어아트 영상공모전", "총 300만", "30초~3분 4K"],
    ["12-18 (금) 18:00", "경기도한의사회 한의약 콘텐츠", "총 750만", "롱폼 3분 + 숏폼 1분"],
    ["12-23 (수)", "부산 미래 직업 AI 영상", "총 210만", "15~60초 16:9"],
    ["12-25 (금)", "월간 「삶의 온기」 원고", "원고료 3만", "A4 1장 수필"],
    ["12-29 (화) 23:59", "한국벤처투자 AI 숏폼", "총 500만 상품권", "1분 내외 세로"],
    ["12-31 (목) 23:59", "여성정책 숏폼 공모전", "총 2,300만", "45초 세로, 수상 16점"],
    ["12-31 (목)", "푸슐랭 짧은 글 공모전", "총 100만", "'나에게 맛집이란?' 500자"],
    ["12-31 (목)", "우리가 쓰는 국민추천제 문구", "소액 상품권", "20자 + 사유 300자"],
    ["2027-01-30", "스토리리그 AI 영상 예고편", "총 400만", "2분 이내 예고편"],
    ["2027-02-15", "제22회 좋은생각 생활문예대상", "총 2,250만", "생활수필 A4 1장"],
]
E.append(table(["마감", "공모전", "상금", "형식"], cal_rows, [32 * mm, CW - 32 * mm - 30 * mm - 42 * mm, 30 * mm, 42 * mm]))
E.append(PageBreak())

E.append(section_label("Part 2 · 공모전"))
E.append(Spacer(1, 2.4 * mm))
E.append(Paragraph("상금 큰 3건, 이렇게 노리세요", S["h2"]))
E.append(Spacer(1, 5 * mm))

pick = [
    ("TOP 1 · 2026 여성정책 숏폼 공모전", "총 2,300만원 · 12-31 마감 · 수상 16명",
     "대상 300만 · 최우수 200만×5 · 우수 100만×10. 45초 세로 영상 하나면 끝나고 AI 활용도 허용됩니다. "
     "일상에서 겪은 불편(주거·육아·야간 귀가 등)을 45초로 담으면 되고, 영상 편집이 익숙하다면 가장 승률이 높은 건입니다."),
    ("TOP 2 · 제22회 좋은생각 생활문예대상", "총 2,250만원 · 2027-02-15 · 수상 61명+입선 100명",
     "자격 제한이 없고 생활수필 A4 1장이면 됩니다. 상금 총액 대비 수상 인원이 압도적으로 많아 "
     "'일단 써서 내는' 사람에게 유리한 구조예요. 마감일 접속 폭주가 있으니 1월 중순 이전 제출을 권합니다."),
    ("TOP 3 · VIVID RE:PLAY AI 영상", "총 2,000만원 · 실질 12-12 밤 · 인기상 18명",
     "1등 500만, 2등 200만×3, 인기상 50만×18명. 완성도가 조금 낮아도 이름을 올릴 확률이 구조적으로 높습니다. "
     "30~120초 영상 + 프롬프트 파일을 함께 내야 하고, 프롬프트 공개 동의가 필수예요."),
]
for title, meta, body in pick:
    E.append(Card([
        Paragraph(esc(title), S["h3"]),
        Paragraph('<font name="PlexM" size="8.0" color="#A98650">%s</font>' % esc(meta),
                  ParagraphStyle("pm", fontName="PlexM", fontSize=8.0, leading=12.6, textColor=GOLD)),
        Paragraph(esc(body), S["body_tight"]),
    ], bg=WHITE, bar=GOLD_L))
    E.append(Spacer(1, 4 * mm))

E.append(Spacer(1, 2 * mm))
E.append(Paragraph("접수 전 30초 점검", S["h3"]))
E.append(Spacer(1, 2.5 * mm))
E.extend(bullets([
    "참가비가 있는지 — 이 리스트는 전부 0원이지만, 비슷한 이름의 유료 공모전이 많습니다.",
    "제출 형식(해상도·길이·용량) — 규격 미달은 심사 전에 자동 탈락합니다.",
    "AI 사용 표기 — 대부분 허용하지만 'AI 사용 시 수상 불가'인 공모전(예: 뉴스일기)도 있어요.",
    "접수 확인 메일·캡처 — 접수 후 확인 메일을 꼭 보관하세요. 마감 직전 접수는 누락 분쟁이 생깁니다.",
]))
E.append(Spacer(1, 8 * mm))
E.append(Card([
    Paragraph("이번 주에 딱 1건 고르는 법", S["h3"]),
    Paragraph("① 내가 2시간 안에 만들 수 있는 형식인가 → ② 마감이 5일 이상 남았나 → ③ 상금보다 수상 인원이 많은가. "
              "세 개 다 '예'인 것 중에서 하나만 고르세요. 완벽한 작품을 오래 준비하는 것보다, 이번 달에 3건을 "
              "접수해 보는 편이 다음 달 실력을 훨씬 빠르게 올립니다.", S["body_tight"]),
], bg=CREAM2, bar=GOLD))
E.append(PageBreak())

# ============================================================ PART 3 부업
E.append(section_label("Part 3 · 부업"))
E.append(Spacer(1, 2.4 * mm))
E.append(Paragraph("부업 채널 6곳, 수수료부터 비교", S["h2"]))
E.append(Spacer(1, 4 * mm))
E.append(Paragraph(
    "부업은 '무엇을 팔까'보다 <b>어디에 올릴까</b>에서 갈립니다. 같은 PDF 한 개도 채널에 따라 수수료·정산일·"
    "노출 방식이 완전히 달라요. 2026년 12월 기준, 실제로 써 본 채널만 정리했습니다.", S["body"]))
E.append(Spacer(1, 5 * mm))

ch_rows = [
    ["래피드", "PDF·템플릿·구독", "4.5% (VAT 별도)", "월 10만원 → 판매자 등록 시 100만원",
     "가입 즉시 판매, 파일 자동 전달, 링크 하나로 끝"],
    ["크몽", "전문 서비스·전자책", "카테고리별 (15~20%대)", "심사 후 판매",
     "단가를 높게 받을 수 있지만 승인 심사·FAQ 관리 필요"],
    ["스마트스토어", "디지털·실물", "결제 수수료 약 3~4%", "사업자·통신판매업 신고",
     "노출·검색이 가장 강하지만 세팅 난이도 높음"],
    ["마플샵", "굿즈(의류·폰케이스)", "제작 원가 차감 후 정산", "디자인만 올리면 됨",
     "재고·배송 없이 굿즈 판매, 디자인 승인 필요"],
    ["오늘의집", "리빙 콘텐츠·제휴", "3% 리워드", "피드 게시 후 링크",
     "리빙 사진·글이 강점이면 자연 유입으로 수익"],
    ["애디움", "블로그·SNS 통합 정산", "15.4% (50만까지) → 8.8% → 4.4%", "채널 심사 후 정산",
     "여러 채널 수익을 한 번에 정산, 출금 수수료 있음"],
]
E.append(table(["채널", "잘 맞는 상품", "수수료", "시작 조건", "한 줄"], ch_rows,
               [22 * mm, 30 * mm, 30 * mm, CW - 22 * mm - 30 * mm - 30 * mm - 46 * mm, 46 * mm]))

E.append(Spacer(1, 6 * mm))
E.append(Paragraph("첫 상품, 이렇게 만들면 팔립니다", S["h3"]))
E.append(Spacer(1, 2.5 * mm))
E.extend(bullets([
    "<b>가격은 9,900원부터.</b> 1만원 아래는 '부담 없이 사 볼 수 있는 선'입니다. 처음부터 3만원을 부르면 결제 전환이 거의 안 나옵니다.",
    "<b>표지 1장 + 미리보기 3~4장.</b> 래피드는 파일 첫 4페이지를 자동 공개합니다. 첫 4장에 '목차·샘플·결과물'이 보이게 만드세요.",
    "<b>상품명에 검색어를 넣으세요.</b> 예: '2027 가계부 PDF', '체험단 신청 멘트 30선'처럼 사는 사람이 검색할 단어를 앞에 둡니다.",
    "<b>올린 뒤 3일 안에 링크를 3곳에 뿌리세요.</b> 블로그 글 1개, 인스타 프로필 링크, 오픈채팅 공지. 안 뿌린 상품은 팔리지 않습니다.",
]))
E.append(Spacer(1, 4 * mm))
E.append(Paragraph("정산은 언제 들어오나", S["h3"]))
E.append(Spacer(1, 2.5 * mm))
E.append(Paragraph(
    "래피드는 파일형·멤버십 모두 <b>월~일 판매분을 다음 주 금요일</b>에 정산합니다. 9,900원 상품 1건이 팔리면 "
    "수수료(VAT 포함) 약 490원을 빼고 <b>9,410원 안팎</b>이 들어와요. 10건이면 9만원대, 이게 첫 달 현실적인 목표입니다.",
    S["body"]))
E.append(PageBreak())

# ============================================================ PART 4 체험단
E.append(section_label("Part 4 · 체험단"))
E.append(Spacer(1, 2.4 * mm))
E.append(Paragraph("합격보다 중요한 '마감 사고' 줄이기", S["h2"]))
E.append(Spacer(1, 4 * mm))
E.append(Paragraph(
    "체험단은 합격보다 <b>제출·정산에서 실수하지 않는 것</b>이 수익을 지킵니다. 한 번의 미제출은 다음 선정에 "
    "그대로 영향을 줍니다. 12월에 바로 점검할 4가지만 정리했어요.", S["body"]))
E.append(Spacer(1, 5 * mm))

tips = [
    ("① 사진 장수·필수 컷은 시작 전에 숫자로 확인",
     "가이드를 받으면 '몇 장, 어떤 컷이 필수인지'를 먼저 세어 보세요. 10장 요구에 7장만 있으면 "
     "크롭·확대컷·비교컷으로 채우되, 부족하면 담당자에게 미리 물어보는 게 안전합니다."),
    ("② 대가성 문구는 본문 최상단",
     "'이 글은 ○○에서 제품을 제공받아 작성했습니다'를 맨 위에 넣으세요. 아래에 있으면 심사에서 지적받고, "
     "없으면 통째로 반려될 수 있습니다."),
    ("③ 원본 사진 제출·보관",
     "블로그에 올린 사진과 별도로 원본을 요구하는 곳이 많습니다. 촬영 후 원본을 폴더 하나에 모아 두면 "
     "정산·재제출 때 시간이 크게 줄어요."),
    ("④ 정산 서류는 미리 준비",
     "3.3% 원천징수용 신분증·계좌 사본을 요구하는 곳이 있습니다. 캠페인 시작할 때 미리 물어보고 준비하면 "
     "마감일에 쫓기지 않습니다."),
]
for t, b in tips:
    E.append(Card([
        Paragraph(esc(t), S["h3"]),
        Paragraph(esc(b), S["body_tight"]),
    ], bg=WHITE, bar=GOLD_L))
    E.append(Spacer(1, 3.2 * mm))

E.append(Spacer(1, 2 * mm))
E.append(Card([
    Paragraph("검색 누락은 '재제보'로 잡습니다", S["h3"]),
    Paragraph("발행 후 3~7일이 지나도 네이버에서 글이 안 보이면, 블로그 고객센터의 '검색 누락 신고'에 "
              "글 URL을 넣어 제보하세요. 한 번에 여러 편을 넣지 말고 5편 이하로 나눠서, 하루 간격을 두고 "
              "제보하는 편이 처리율이 좋습니다.", S["body_tight"]),
], bg=CREAM2, bar=GOLD))
E.append(PageBreak())

# ============================================================ PART 5 7일 플랜
E.append(section_label("Part 5 · 실행"))
E.append(Spacer(1, 2.4 * mm))
E.append(Paragraph("7일 실행 플랜", S["h2"]))
E.append(Spacer(1, 4 * mm))
E.append(Paragraph("하루 30분~1시간. 체크하며 지워 보세요. 7일 뒤에는 '신청한 것 3개, 올린 상품 1개, 접수한 공모전 1개'가 남습니다.",
                   S["body"]))
E.append(Spacer(1, 5 * mm))

plan = [
    ["DAY 1", "복지로 모의계산으로 가구 소득 구간 확인", "지원금 후보 2개 표시"],
    ["DAY 2", "청년도약계좌·국민취업지원제도 신청 가능 여부 확인", "신청 1건 완료"],
    ["DAY 3", "공모전 리스트에서 1건 고르고 공고 원문 읽기", "제출 형식 메모"],
    ["DAY 4", "공모전 초안 작성 (글 1장 또는 영상 스토리보드)", "초안 1개"],
    ["DAY 5", "공모전 접수 + 확인 메일 보관", "접수 완료"],
    ["DAY 6", "부업 채널 1곳 가입, 판매자 정보 등록", "한도 100만원 확보"],
    ["DAY 7", "9,900원 상품 1개 등록 + 링크 3곳 배포", "판매 페이지 공개"],
]
plan_rows = [[Paragraph(esc(a), S["cell_b"]), Paragraph(esc(b), S["cell"]), Paragraph(esc(c), S["cell"])] for a, b, c in plan]
pt = Table(plan_rows, colWidths=[18 * mm, CW - 18 * mm - 40 * mm, 40 * mm])
pt.setStyle(TableStyle([
    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ("TOPPADDING", (0, 0), (-1, -1), 3.4 * mm),
    ("BOTTOMPADDING", (0, 0), (-1, -1), 3.4 * mm),
    ("LEFTPADDING", (0, 0), (-1, -1), 2.4 * mm),
    ("LINEBELOW", (0, 0), (-1, -2), 0.4, LINE),
    ("BACKGROUND", (0, 0), (0, -1), CREAM2),
]))
E.append(pt)

E.append(Spacer(1, 7 * mm))
E.append(Paragraph("이번 달 체크리스트", S["h3"]))
E.append(Spacer(1, 3 * mm))
checks = [
    "지원금 2건 신청 완료",
    "공모전 1건 접수 완료",
    "부업 채널 1곳 판매자 정보 등록",
    "9,900원 상품 1개 공개",
    "상품 링크 3곳 배포",
    "체험단 마감 3건 캘린더 등록",
    "정산 예정일 확인 (다음 주 금요일)",
]
chk_rows = [[Paragraph("☐", S["cell_b"]), Paragraph(esc(c), S["cell"])] for c in checks]
ct = Table(chk_rows, colWidths=[10 * mm, CW - 10 * mm])
ct.setStyle(TableStyle([
    ("TOPPADDING", (0, 0), (-1, -1), 2.4 * mm),
    ("BOTTOMPADDING", (0, 0), (-1, -1), 2.4 * mm),
    ("LEFTPADDING", (0, 0), (-1, -1), 2 * mm),
    ("LINEBELOW", (0, 0), (-1, -2), 0.3, LINE),
]))
E.append(ct)
E.append(PageBreak())

# ============================================================ 마무리
E.append(section_label("Letter"))
E.append(Spacer(1, 2.4 * mm))
E.append(Paragraph("12월, 딱 하나만 바꾼다면", S["h2"]))
E.append(Spacer(1, 8 * mm))
E.append(Paragraph(
    "돈이 되는 정보를 모으는 데 시간을 다 쓰면 정작 신청은 못 하게 됩니다.<br/>"
    "이번 달은 정보를 더 찾지 말고, 이미 아는 것 하나를 <b>오늘 접수</b>해 보세요.", S["quote"]))
E.append(Spacer(1, 8 * mm))
E.append(Paragraph(
    "12월호는 여기까지예요. 다음 호(1월호)에서는 새해에 열리는 지원금 모집 일정과 2027년 공모전 캘린더를 "
    "미리 정리해 올게요. 이 리포트가 도움이 됐다면, 같은 고민을 하는 친구에게 링크 한 번만 보내 주세요. "
    "그 한 번이 다음 호를 만드는 힘이 됩니다.", S["body"]))
E.append(Spacer(1, 14 * mm))
E.append(Rule(thickness=0.5, color=GOLD_L))
E.append(Spacer(1, 6 * mm))
E.append(Paragraph("단단콩 드림", ParagraphStyle("sg", fontName="MyungR", fontSize=11, leading=18, textColor=GOLD)))
E.append(Spacer(1, 12 * mm))
E.append(Card([
    Paragraph("다음 호 예고 — 2027년 1월호", S["h3"]),
    Paragraph("· 2027년에 새로 열리는 청년 지원금 모집 일정 총정리<br/>"
              "· 2027년 상반기 공모전 캘린더 (1~6월)<br/>"
              "· 부업 첫 달에 실제로 팔린 상품 3개의 공통점", S["body_tight"]),
], bg=CREAM2, bar=GOLD))
E.append(Spacer(1, 5 * mm))
E.append(Card([
    Paragraph("멤버 전용 페이지", S["h3"]),
    Paragraph("이번 호의 무료 샘플과 다음 호 안내는 <b>dandankong95.github.io/dandan-vip</b> 에서 볼 수 있어요. "
              "12월 패스 구매자는 다음 호를 9,900원에 이어서 받을 수 있습니다.", S["body_tight"]),
], bg=WHITE, bar=GOLD_L))
E.append(Spacer(1, 10 * mm))
E.append(Paragraph(
    "이 파일은 구매자 본인 열람용입니다. 재판매·재배포·단체 공유는 삼가 주세요. "
    "수록된 지원금·공모전 정보는 2026년 12월 8일 확인 기준이며, 신청 전 각 기관 공고를 다시 확인하시기 바랍니다.",
    S["small"]))

doc.build(E)
print("done")
