# -*- coding: utf-8 -*-
"""松山奉天宮諸神參拜手冊 — PDF 產生器"""
import sys
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph,
                                Spacer, Table, TableStyle, PageBreak, KeepTogether,
                                NextPageTemplate, Flowable)

import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from content import *

FONT = '/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc'
pdfmetrics.registerFont(TTFont('CJK', FONT, subfontIndex=0))
pdfmetrics.registerFontFamily('CJK', normal='CJK', bold='CJK', italic='CJK', boldItalic='CJK')
F = 'CJK'

# ---- palette
INK    = colors.HexColor('#241F1B')
RED    = colors.HexColor('#8E2A22')
RED_D  = colors.HexColor('#5C1A15')
GOLD   = colors.HexColor('#A8802C')
GOLD_L = colors.HexColor('#EFE4CC')
CREAM  = colors.HexColor('#FBF8F2')
PAPER  = colors.HexColor('#F3ECDF')
RULE   = colors.HexColor('#D8CDB8')
MUTE   = colors.HexColor('#6E6357')

PW, PH = A4
ML = MR = 19*mm
MT, MB = 22*mm, 18*mm

def S(name, size, leading=None, color=INK, align=TA_JUSTIFY, space_before=0,
      space_after=0, left=0, right=0, first=0, font=F):
    return ParagraphStyle(name, fontName=font, fontSize=size,
                          leading=leading or size*1.72, textColor=color,
                          alignment=align, spaceBefore=space_before,
                          spaceAfter=space_after, leftIndent=left,
                          rightIndent=right, firstLineIndent=first,
                          wordWrap='CJK')

st_body     = S('body', 9.6, 17)
st_body_c   = S('bodyc', 9.6, 17, align=TA_LEFT)
st_lead     = S('lead', 10.4, 19.5, color=colors.HexColor('#3A3128'))
st_h1       = S('h1', 20, 28, color=RED_D, align=TA_LEFT)
st_h1_en    = S('h1en', 7.6, 11, color=GOLD, align=TA_LEFT)
st_h2       = S('h2', 13.5, 20, color=RED_D, align=TA_LEFT)
st_h3       = S('h3', 11, 17, color=RED, align=TA_LEFT)
st_small    = S('small', 8.3, 14, color=MUTE)
st_tiny     = S('tiny', 7.6, 12.5, color=MUTE)
st_card_nm  = S('cardnm', 14, 19, color=colors.white, align=TA_LEFT)
st_card_meta= S('cardmeta', 7.8, 12, color=colors.HexColor('#F0DCC4'), align=TA_LEFT)
st_lbl      = S('lbl', 8.6, 13.5, color=RED_D, align=TA_CENTER)
st_val      = S('val', 9.4, 16.4, color=INK)
st_sc_a     = S('sca', 9.2, 15, color=INK, align=TA_LEFT)
st_sc_b     = S('scb', 9.2, 15, color=RED_D, align=TA_LEFT)
st_sc_c     = S('scc', 8.6, 14, color=MUTE, align=TA_LEFT)


class Rule(Flowable):
    def __init__(self, w, thick=0.7, color=RULE, gap=0):
        Flowable.__init__(self); self.w=w; self.t=thick; self.c=color; self.gap=gap
    def wrap(self, aw, ah): self.w = aw; return (aw, self.t + self.gap)
    def draw(self):
        self.canv.setStrokeColor(self.c); self.canv.setLineWidth(self.t)
        self.canv.line(0, self.gap, self.w, self.gap)


class Ornament(Flowable):
    """small centered diamond divider"""
    def __init__(self, w=0): Flowable.__init__(self); self.w=w
    def wrap(self, aw, ah): self.w=aw; return (aw, 12)
    def draw(self):
        c=self.canv; cx=self.w/2
        c.setStrokeColor(RULE); c.setLineWidth(0.6)
        c.line(0,6,cx-14,6); c.line(cx+14,6,self.w,6)
        c.setFillColor(GOLD); c.setStrokeColor(GOLD)
        c.saveState(); c.translate(cx,6); c.rotate(45)
        c.rect(-2.6,-2.6,5.2,5.2, fill=1, stroke=0); c.restoreState()


def section_head(num, zh, en):
    t = Table([[Paragraph(num, S('n', 26, 30, color=colors.HexColor('#C6A972'), align=TA_LEFT)),
                Paragraph(zh, st_h1)],
               ['', Paragraph(en, st_h1_en)]],
              colWidths=[20*mm, None], rowHeights=[None, None])
    t.setStyle(TableStyle([
        ('VALIGN',(0,0),(-1,-1),'BOTTOM'),
        ('LEFTPADDING',(0,0),(-1,-1),0), ('RIGHTPADDING',(0,0),(-1,-1),0),
        ('TOPPADDING',(0,0),(-1,-1),0), ('BOTTOMPADDING',(0,0),(0,0),0),
        ('BOTTOMPADDING',(1,0),(1,0),3), ('SPAN',(0,0),(0,1)),
    ]))
    return [t, Spacer(1,4), Rule(0, 1.6, RED), Spacer(1, 11)]


def kv_table(rows, label_w=22*mm, label_bg=PAPER, body_style=st_val):
    data=[]
    for k,v in rows:
        data.append([Paragraph(k, st_lbl), Paragraph(v, body_style)])
    t=Table(data, colWidths=[label_w, None])
    t.setStyle(TableStyle([
        ('VALIGN',(0,0),(-1,-1),'TOP'),
        ('BACKGROUND',(0,0),(0,-1), label_bg),
        ('TEXTCOLOR',(0,0),(0,-1), RED_D),
        ('LEFTPADDING',(0,0),(0,-1),3), ('RIGHTPADDING',(0,0),(0,-1),3),
        ('LEFTPADDING',(1,0),(1,-1),7), ('RIGHTPADDING',(1,0),(1,-1),4),
        ('TOPPADDING',(0,0),(-1,-1),5.5), ('BOTTOMPADDING',(0,0),(-1,-1),5.5),
        ('LINEBELOW',(0,0),(-1,-2),0.5, RULE),
        ('BOX',(0,0),(-1,-1),0.7, RULE),
        ('LINEAFTER',(0,0),(0,-1),0.7, RULE),
    ]))
    return t


def deity_card(d):
    name, alias, hall, bday, origin, skill, like, dislike, when = d
    meta = f"{hall}　·　聖誕 {bday}"
    if alias:
        meta = f"{alias}<br/>{meta}"
    hdr = Table([[Paragraph(name, st_card_nm), Paragraph(meta, st_card_meta)]],
                colWidths=[46*mm, None])
    hdr.setStyle(TableStyle([
        ('BACKGROUND',(0,0),(-1,-1), RED),
        ('VALIGN',(0,0),(0,0),'MIDDLE'), ('VALIGN',(1,0),(1,0),'MIDDLE'),
        ('LEFTPADDING',(0,0),(0,0),9), ('LEFTPADDING',(1,0),(1,0),0),
        ('RIGHTPADDING',(-1,0),(-1,0),9),
        ('TOPPADDING',(0,0),(-1,-1),6), ('BOTTOMPADDING',(0,0),(-1,-1),6),
    ]))
    body = kv_table([
        ("來歷", origin),
        ("祂管什麼", skill),
        ("祂喜歡", like),
        ("祂不喜歡", dislike),
        ("何時來找祂", when),
    ])
    return KeepTogether([hdr, body, Spacer(1, 9)])


def huaji_card(h):
    title, star, gap, main, sub, how, act = h
    gan, name = title.split('　')
    hdr = Table([[Paragraph(name, st_card_nm), Paragraph(gan, S('g', 9, 13, color=colors.HexColor('#F0DCC4'), align=TA_LEFT))]],
                colWidths=[52*mm, None])
    hdr.setStyle(TableStyle([
        ('BACKGROUND',(0,0),(-1,-1), RED_D),
        ('VALIGN',(0,0),(-1,-1),'MIDDLE'),
        ('LEFTPADDING',(0,0),(0,0),9), ('LEFTPADDING',(1,0),(1,0),0),
        ('RIGHTPADDING',(-1,0),(-1,0),9),
        ('TOPPADDING',(0,0),(-1,-1),6), ('BOTTOMPADDING',(0,0),(-1,-1),6),
    ]))
    body = kv_table([
        ("星曜本質", star),
        ("化忌之後缺什麼", gap),
        ("主拜", f"<font color='#8E2A22'>{main}</font>"),
        ("副拜", sub),
        ("怎麼拜", how),
        ("現實裡要做的事", act),
    ], label_w=26*mm, label_bg=GOLD_L)
    return KeepTogether([hdr, body, Spacer(1, 9)])


# ------------------------------------------------------------------ pages
def cover_page(canv, doc):
    canv.saveState()
    canv.setFillColor(CREAM); canv.rect(0,0,PW,PH, fill=1, stroke=0)
    # top red block
    canv.setFillColor(RED_D); canv.rect(0, PH-118*mm, PW, 118*mm, fill=1, stroke=0)
    canv.setFillColor(RED); canv.rect(0, PH-118*mm, PW, 3*mm, fill=1, stroke=0)
    canv.setFillColor(GOLD); canv.rect(0, PH-121*mm, PW, 1.2*mm, fill=1, stroke=0)
    # vertical gold hairlines
    canv.setStrokeColor(colors.HexColor('#8A5F22')); canv.setLineWidth(0.5)
    for x in (24*mm, PW-24*mm):
        canv.line(x, PH-118*mm+8*mm, x, PH-14*mm)
    canv.setFillColor(colors.HexColor('#E9D5B4'))
    canv.setFont(F, 10); canv.drawCentredString(PW/2, PH-40*mm, '台 北 · 四 獸 山 虎 山')
    canv.setFillColor(colors.white)
    canv.setFont(F, 42); canv.drawCentredString(PW/2, PH-62*mm, '松山奉天宮')
    canv.setFillColor(colors.HexColor('#E9D5B4'))
    canv.setFont(F, 17); canv.drawCentredString(PW/2, PH-78*mm, '諸神參拜全解')
    canv.setStrokeColor(GOLD); canv.setLineWidth(0.8)
    canv.line(PW/2-30*mm, PH-86*mm, PW/2+30*mm, PH-86*mm)
    canv.setFont(F, 9.5); canv.setFillColor(colors.HexColor('#D9BE95'))
    canv.drawCentredString(PW/2, PH-96*mm, '二十六尊神明．職司．供養．禁忌．情境')
    canv.drawCentredString(PW/2, PH-104*mm, '附　紫微斗數十化忌補運對應')
    # ---- lower half (below the red band, which ends at y = 176mm)
    canv.setFillColor(RED_D); canv.setFont(F, 12)
    canv.drawCentredString(PW/2, 162*mm, '北 台 灣 規 模 最 大 的 天 公 廟')
    canv.setFillColor(MUTE); canv.setFont(F, 9)
    y = 152*mm
    for line in ['主祀　玉皇上帝　（俗稱天公廟）',
                 '台北市信義區福德街221巷12號　·　02-2727-9765',
                 '創建於民國四十三年　·　源自清同治年間虎山石洞香火']:
        canv.drawCentredString(PW/2, y, line); y -= 6.4*mm

    # ornament divider
    canv.setFillColor(GOLD)
    canv.saveState(); canv.translate(PW/2, 124*mm); canv.rotate(45)
    canv.rect(-3.2,-3.2,6.4,6.4, fill=1, stroke=0); canv.restoreState()
    canv.setStrokeColor(RULE); canv.setLineWidth(0.6)
    canv.line(PW/2-42*mm, 124*mm, PW/2-8*mm, 124*mm)
    canv.line(PW/2+8*mm, 124*mm, PW/2+42*mm, 124*mm)

    # chapter index
    chapters = [
        ('一', '怎麼用這本手冊'), ('二', '松山奉天宮總覽'),
        ('三', '諸神詳解　二樓　十二尊'), ('四', '諸神詳解　一樓　十四尊'),
        ('五', '情境速查　我現在這樣，該找誰'),
        ('六', '紫微斗數十化忌　補運對應'), ('七', '說明與資料來源'),
    ]
    y = 112*mm
    for num, tt in chapters:
        canv.setFillColor(GOLD); canv.setFont(F, 9)
        canv.drawString(PW/2-46*mm, y, num)
        canv.setFillColor(colors.HexColor('#4A3F33')); canv.setFont(F, 9.5)
        canv.drawString(PW/2-36*mm, y, tt)
        y -= 8*mm

    canv.setStrokeColor(RULE); canv.setLineWidth(0.6)
    canv.line(PW/2-46*mm, 46*mm, PW/2+46*mm, 46*mm)
    canv.setFillColor(MUTE); canv.setFont(F, 7.6)
    canv.drawCentredString(PW/2, 37*mm, '廟宇沿革、殿宇配置、參拜動線與供養禮儀，整理自宮方公開資料')
    canv.drawCentredString(PW/2, 30*mm, '供養偏好與禁忌為台灣民間習俗歸納；化忌對應為詮釋性配對')
    canv.drawCentredString(PW/2, 23*mm, '實際祭儀請以松山奉天宮現場公告為準')
    canv.restoreState()


def inner_page(canv, doc):
    """background only — drawn before the frame content"""
    canv.saveState()
    canv.setFillColor(CREAM); canv.rect(0, 0, PW, PH, fill=1, stroke=0)
    canv.restoreState()


def inner_page_end(canv, doc):
    """header/footer — drawn after content so the section name is current"""
    canv.saveState()
    # header
    canv.setStrokeColor(RULE); canv.setLineWidth(0.6)
    canv.line(ML, PH-MT+7*mm, PW-MR, PH-MT+7*mm)
    canv.setFillColor(MUTE); canv.setFont(F, 7.4)
    canv.drawString(ML, PH-MT+9.5*mm, '松山奉天宮　諸神參拜全解')
    canv.drawRightString(PW-MR, PH-MT+9.5*mm, getattr(doc, 'section_name', ''))
    # footer
    canv.setStrokeColor(RULE)
    canv.line(ML, MB-5*mm, PW-MR, MB-5*mm)
    canv.setFillColor(GOLD); canv.setFont(F, 8.5)
    canv.drawCentredString(PW/2, MB-10.5*mm, '— %d —' % (canv.getPageNumber()-1))
    canv.restoreState()


class Doc(BaseDocTemplate):
    def __init__(self, fn):
        BaseDocTemplate.__init__(self, fn, pagesize=A4,
                                 leftMargin=ML, rightMargin=MR,
                                 topMargin=MT, bottomMargin=MB,
                                 title='松山奉天宮 諸神參拜全解',
                                 author='松山奉天宮參拜手冊',
                                 subject='諸神職司、供養禁忌、情境對應與紫微斗數化忌補運')
        fr = Frame(ML, MB, PW-ML-MR, PH-MT-MB, id='n',
                   leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
        self.addPageTemplates([
            PageTemplate(id='cover', frames=[fr], onPage=cover_page),
            PageTemplate(id='inner', frames=[fr], onPage=inner_page,
                         onPageEnd=inner_page_end),
        ])
        self.section_name = ''
    def afterFlowable(self, flowable):
        if hasattr(flowable, '_sect'):
            self.section_name = flowable._sect


class Marker(Spacer):
    def __init__(self, name):
        Spacer.__init__(self, 1, 0); self._sect = name


# ------------------------------------------------------------------ build
def build(out):
    doc = Doc(out)
    s = []
    s += [NextPageTemplate('inner'), PageBreak()]

    # ---------- 目錄 ----------
    s.append(Marker('目錄'))
    s += section_head('目', '目錄', 'CONTENTS')
    toc = [
        ('一', '怎麼用這本手冊', '把力氣花在對的殿'),
        ('二', '松山奉天宮總覽', '沿革、格局、參拜動線、供養禮儀'),
        ('三', '諸神詳解　二樓', '玉皇上帝、三官、日月、東華、金母、斗姥、太歲、月老、五斗、文昌、財神、華陀'),
        ('四', '諸神詳解　一樓', '五年千歲、保生大帝、霜位相公、太子爺、雷祖、媽祖、觀音、彌勒、註生、關帝、呂祖、灶君、土地公、虎爺、馬爺'),
        ('五', '情境速查', '我現在這樣，該找誰'),
        ('六', '紫微斗數十化忌補運對應', '甲太陽　乙太陰　丙廉貞　丁巨門　戊天機　己文曲　庚天同　辛文昌　壬武曲　癸貪狼'),
        ('七', '說明與資料來源', '哪些是查證的，哪些是詮釋的'),
    ]
    data = [[Paragraph(a, S('t1', 11, 15, color=GOLD, align=TA_CENTER)),
             Paragraph(b, S('t2', 11.5, 16, color=RED_D, align=TA_LEFT)),
             Paragraph(c, st_sc_c)] for a,b,c in toc]
    t = Table(data, colWidths=[12*mm, 46*mm, None])
    t.setStyle(TableStyle([
        ('VALIGN',(0,0),(-1,-1),'MIDDLE'),
        ('LEFTPADDING',(0,0),(-1,-1),0), ('RIGHTPADDING',(0,0),(-1,-1),6),
        ('TOPPADDING',(0,0),(-1,-1),8), ('BOTTOMPADDING',(0,0),(-1,-1),8),
        ('LINEBELOW',(0,0),(-1,-2),0.5, RULE),
    ]))
    s.append(t)
    s.append(Spacer(1, 14)); s.append(Ornament())
    s.append(Spacer(1, 10))
    s.append(Paragraph('這座廟的神明分工非常細——健康、平安、功名分屬三位千歲，'
                       '文書與爭取分屬兩條不同的線，連「在地商運」都有專屬的神。'
                       '所以與其一路拜過去，不如先想清楚自己要什麼，再決定站在哪一座香爐前面。',
                       st_lead))

    # ---------- 一、怎麼用 ----------
    s.append(PageBreak()); s.append(Marker('怎麼用這本手冊'))
    s += section_head('一', '怎麼用這本手冊', 'HOW TO USE')
    for p in [
        '這本手冊按實際的參拜動線編排：先總覽，再二樓、後一樓，最後是兩份對照表。'
        '如果你是第一次來，建議照著第二章的動線走一趟；如果你有明確的事情要求，直接翻第五章「情境速查」，找到對應的殿再回頭看那尊神明的詳解。',
        '每一尊神明底下有五個欄位。「來歷」講祂是誰、從哪來——這不是掉書袋，'
        '知道一尊神的來歷，你才會知道該用什麼態度對祂說話。'
        '「祂管什麼」是職司範圍，也就是「找對人」。'
        '「祂喜歡」與「祂不喜歡」整理自台灣民間普遍的供養慣例與各信仰圈的傳統禁忌；'
        '要特別說明的是，奉天宮採道教六供養，以香、花、燈、茶、果、齋為本，並不主張殺牲——'
        '所以在這座廟裡，素果鮮花永遠不會錯。「何時來找祂」是情境判斷，也是這本手冊最實用的一欄。',
        '最後一章的紫微斗數化忌對應，是全書唯一屬於「詮釋」而非「查證」的部分。'
        '我用星曜的象徵屬性去對應神明的職司，配出一份補運地圖。'
        '它有內在邏輯，但它不是任何門派或宮方的定論——請把它當成參考，不是規則。',
    ]:
        s.append(Paragraph(p, st_body)); s.append(Spacer(1, 7))

    s.append(Spacer(1, 6))
    s.append(Paragraph('三句話先講在前面', st_h3)); s.append(Spacer(1, 5))
    box = kv_table([
        ('第一句', '第一炷香永遠留給天公。這是道教廟宇的通則，在奉天宮尤其如此——這座廟的起點就是虎山石洞裡那只寫著「玉皇上帝暨列位尊神」的石香爐。'),
        ('第二句', '講清楚你是誰、你要什麼、你願意做什麼。神明不是搜尋引擎。這個「講清楚」的過程，一半是禮貌，另一半是逼自己想明白。'),
        ('第三句', '許了願就要還。這是台灣民間信仰裡最實在的一條規矩，也是最多人忘記的一條。'),
    ], label_w=18*mm)
    s.append(box)

    # ---------- 二、總覽 ----------
    s.append(PageBreak()); s.append(Marker('松山奉天宮總覽'))
    s += section_head('二', '松山奉天宮總覽', 'THE TEMPLE')
    s.append(kv_table([
        ('廟名', '松山奉天宮（俗稱天公廟、台北天公廟）'),
        ('主祀', '玉皇上帝'),
        ('地址', TEMPLE['addr']),
        ('電話', TEMPLE['tel']),
        ('備註', TEMPLE['note']),
    ], label_w=18*mm))
    s.append(Spacer(1, 14))

    s.append(Paragraph('沿革　一只石香爐開始的事', st_h2)); s.append(Spacer(1, 3))
    s.append(Rule(0, 0.8, GOLD)); s.append(Spacer(1, 8))
    s.append(kv_table([(a, b) for a, b in HISTORY], label_w=30*mm))
    s.append(Spacer(1, 14))

    s.append(Paragraph('殿宇格局', st_h2)); s.append(Spacer(1, 3))
    s.append(Rule(0, 0.8, GOLD)); s.append(Spacer(1, 8))
    s.append(Paragraph('廟分上下兩層。二樓是天的層次——玉皇上帝、三官、日月、星斗；'
                       '一樓是人的層次——健康、平安、功名、家宅、財富。這個上下分層本身就是一張地圖。',
                       st_body))
    s.append(Spacer(1, 8))
    s.append(kv_table([(a, b) for a, b in LAYOUT], label_w=36*mm))
    s.append(Spacer(1, 14))

    s.append(Paragraph('參拜動線（依宮方公告）', st_h2)); s.append(Spacer(1, 3))
    s.append(Rule(0, 0.8, GOLD)); s.append(Spacer(1, 8))
    for i, r in enumerate(ROUTE, 1):
        s.append(Paragraph(f'<font color="#A8802C">{i}.</font>　{r}', st_body))
        s.append(Spacer(1, 5))
    s.append(Spacer(1, 10))

    s.append(Paragraph('供養與禮儀', st_h2)); s.append(Spacer(1, 3))
    s.append(Rule(0, 0.8, GOLD)); s.append(Spacer(1, 8))
    s.append(kv_table([(a, b) for a, b in ETIQUETTE], label_w=24*mm))

    # ---------- 三/四、諸神 ----------
    upstairs = [d for d in DEITIES if d[2].startswith('二樓')]
    downstairs = [d for d in DEITIES if d[2].startswith('一樓')]

    s.append(PageBreak()); s.append(Marker('諸神詳解 · 二樓'))
    s += section_head('三', '諸神詳解　二樓', 'UPPER FLOOR · 12 DEITIES')
    s.append(Paragraph('二樓是天的層次。凌霄寶殿正中是玉皇上帝，兩側依序是三官大帝與日月二星君，'
                       '龍邊東華帝君、虎邊西王金母——男仙與女仙的兩位總管，對稱地站在天公兩旁。'
                       '龍邊側殿是太歲殿與月老殿，虎邊側殿是光明殿與華陀殿。'
                       '上樓走右梯，下樓走左梯。', st_body))
    s.append(Spacer(1, 12))
    for d in upstairs:
        s.append(deity_card(d))

    s.append(PageBreak()); s.append(Marker('諸神詳解 · 一樓'))
    s += section_head('四', '諸神詳解　一樓', 'LOWER FLOOR · 14 DEITIES')
    s.append(Paragraph('一樓是人的層次。正殿主祀五年千歲，三位千歲分職健康、平安、功名——'
                       '這是全台少見、分工講得如此清楚的配置。龍邊是保生大帝、霜位相公與中壇元帥，'
                       '虎邊是九天雷祖。兩側側殿分別供奉媽祖觀音一系，與關帝呂祖灶君土地公一系。'
                       '由右側進廟，龍邊入、虎邊出。', st_body))
    s.append(Spacer(1, 12))
    for d in downstairs:
        s.append(deity_card(d))

    # ---------- 五、情境速查 ----------
    s.append(PageBreak()); s.append(Marker('情境速查'))
    s += section_head('五', '情境速查', 'WHICH DEITY, WHEN')
    s.append(Paragraph('左欄是你現在的處境，中欄是該去的殿，右欄是操作要點。'
                       '同一件事出現兩尊以上神明時，順序是有意義的——通常前面那位定調，後面那位處理細節。',
                       st_body))
    s.append(Spacer(1, 10))
    hdr = [Paragraph('你現在的處境', S('th', 9, 13, color=colors.white, align=TA_LEFT)),
           Paragraph('該找誰', S('th', 9, 13, color=colors.white, align=TA_LEFT)),
           Paragraph('要點', S('th', 9, 13, color=colors.white, align=TA_LEFT))]
    rows = [hdr] + [[Paragraph(a, st_sc_a), Paragraph(b, st_sc_b), Paragraph(c, st_sc_c)]
                    for a, b, c in SCENARIOS]
    t = Table(rows, colWidths=[47*mm, 62*mm, None], repeatRows=1)
    style = [('VALIGN',(0,0),(-1,-1),'TOP'),
             ('BACKGROUND',(0,0),(-1,0), RED),
             ('LEFTPADDING',(0,0),(-1,-1),6), ('RIGHTPADDING',(0,0),(-1,-1),6),
             ('TOPPADDING',(0,0),(-1,-1),6), ('BOTTOMPADDING',(0,0),(-1,-1),6),
             ('LINEBELOW',(0,0),(-1,-1),0.5, RULE),
             ('BOX',(0,0),(-1,-1),0.7, RULE),
             ('LINEAFTER',(0,0),(-2,-1),0.5, RULE)]
    for i in range(1, len(rows)):
        if i % 2 == 0:
            style.append(('BACKGROUND',(0,i),(-1,i), colors.HexColor('#F6F1E6')))
    t.setStyle(TableStyle(style))
    s.append(t)

    # ---------- 六、化忌 ----------
    s.append(PageBreak()); s.append(Marker('紫微斗數十化忌補運'))
    s += section_head('六', '紫微斗數十化忌　補運對應', 'TEN AFFLICTED STARS')
    for p in HUAJI_INTRO:
        s.append(Paragraph(p, st_body)); s.append(Spacer(1, 6))
    s.append(Spacer(1, 6))

    # quick reference table
    s.append(Paragraph('一頁速查', st_h3)); s.append(Spacer(1, 5))
    qhdr = [Paragraph(x, S('q', 8.6, 12.5, color=colors.white, align=TA_CENTER))
            for x in ['年干', '化忌星', '主拜', '副拜']]
    qrows = [qhdr]
    for title, star, gap, main, sub, how, act in HUAJI:
        gan, nm = title.split('　')
        qrows.append([
            Paragraph(gan.replace('年',''), S('q1', 9.5, 13, color=GOLD, align=TA_CENTER)),
            Paragraph(nm.replace('化忌',''), S('q2', 9.5, 13, color=RED_D, align=TA_CENTER)),
            Paragraph(main.split('（')[0], S('q3', 9, 13, color=INK, align=TA_LEFT)),
            Paragraph(sub, S('q4', 8.2, 12.5, color=MUTE, align=TA_LEFT)),
        ])
    qt = Table(qrows, colWidths=[12*mm, 18*mm, 32*mm, None], repeatRows=1)
    qstyle = [('VALIGN',(0,0),(-1,-1),'MIDDLE'),
              ('BACKGROUND',(0,0),(-1,0), RED_D),
              ('LEFTPADDING',(0,0),(-1,-1),5), ('RIGHTPADDING',(0,0),(-1,-1),5),
              ('TOPPADDING',(0,0),(-1,-1),5), ('BOTTOMPADDING',(0,0),(-1,-1),5),
              ('LINEBELOW',(0,0),(-1,-1),0.5, RULE),
              ('BOX',(0,0),(-1,-1),0.7, RULE),
              ('LINEAFTER',(0,0),(-2,-1),0.5, RULE)]
    for i in range(1, len(qrows)):
        if i % 2 == 0:
            qstyle.append(('BACKGROUND',(0,i),(-1,i), colors.HexColor('#F6F1E6')))
    qt.setStyle(TableStyle(qstyle))
    s.append(qt)
    s.append(Spacer(1, 14))

    for h in HUAJI:
        s.append(huaji_card(h))

    s.append(Spacer(1, 6)); s.append(Ornament()); s.append(Spacer(1, 8))
    s.append(Paragraph('補運的幾個原則', st_h3)); s.append(Spacer(1, 5))
    for i, p in enumerate(HUAJI_HOWTO, 1):
        s.append(Paragraph(f'<font color="#A8802C">{i}.</font>　{p}', st_body))
        s.append(Spacer(1, 5))

    # ---------- 七、說明 ----------
    s.append(PageBreak()); s.append(Marker('說明與資料來源'))
    s += section_head('七', '說明與資料來源', 'NOTES & SOURCES')
    for p in DISCLAIMER:
        s.append(Paragraph('<font color="#A8802C">·</font>　' + p, st_body))
        s.append(Spacer(1, 7))
    s.append(Spacer(1, 10))
    s.append(Paragraph('資料來源', st_h3)); s.append(Spacer(1, 5))
    s.append(kv_table([(a, b) for a, b in SOURCES], label_w=44*mm, body_style=st_small))
    s.append(Spacer(1, 16)); s.append(Ornament()); s.append(Spacer(1, 12))
    s.append(Paragraph('拜拜這件事，說到底是把散掉的注意力重新收攏一次。'
                       '你在香爐前把事情從頭講一遍，講的過程裡自己就先聽見了一些東西。'
                       '神明給的是力氣，方向還是要自己走。',
                       S('end', 10.5, 20, color=RED_D, align=TA_CENTER)))

    doc.build(s)
    return out


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else 'out.pdf'
    build(out)
    print('built', out)
