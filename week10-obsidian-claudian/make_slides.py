#!/usr/bin/env python3
"""옵시디언 노트(5분 발표 슬라이드 내용.md)를 읽어 제안서 PPTX를 만든다.

  python3 make_slides.py            # 검증 기준을 반영한 최종본
  python3 make_slides.py --naive    # 1차 시도 재현: 기본 레이아웃 그대로 (검증 실패 예시)
"""
import re, sys
from pathlib import Path
from pptx import Presentation
from pptx.util import Pt, Inches
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN

NOTE = Path('vault/생성형AI활용/텀프로젝트/03 발표 자료/5분 발표 슬라이드 내용.md')
FONT = '맑은 고딕'
INK, ACCENT, MUTED = RGBColor(0x1E, 0x29, 0x3B), RGBColor(0x4F, 0x46, 0xE5), RGBColor(0x64, 0x74, 0x8B)


def parse(md):
    slides = []
    for block in re.split(r'^## ', md, flags=re.M)[1:]:
        head, *lines = block.strip().splitlines()
        m = re.match(r'슬라이드 (\d+) — (.+?) \((.+)\)', head)
        items = [l[2:].strip() for l in lines if l.startswith('- ')]
        slides.append({'no': int(m[1]), 'section': m[2], 'time': m[3], 'items': items})
    return slides


def text(frame, s, size, color=INK, bold=False, first=True):
    frame.word_wrap = True  # 줄바꿈 없는 상자는 글자 길이에 맞춰 줄어들어 가운데로 보인다
    p = frame.paragraphs[0] if first else frame.add_paragraph()
    p.alignment = PP_ALIGN.LEFT
    r = p.add_run()
    r.text = s
    f = r.font
    f.name, f.size, f.bold, f.color.rgb = FONT, Pt(size), bold, color
    r._r.get_or_add_rPr().get_or_add_latin()  # 동아시아 글꼴도 같은 폰트로
    rpr = r._r.get_or_add_rPr()
    for tag in ('a:ea', 'a:cs'):
        el = rpr.find('{http://schemas.openxmlformats.org/drawingml/2006/main}' + tag.split(':')[1])
        if el is None:
            el = rpr.makeelement('{http://schemas.openxmlformats.org/drawingml/2006/main}' + tag.split(':')[1], {})
            rpr.append(el)
        el.set('typeface', FONT)
    return p


def bullet(p):
    # 글머리표를 문단 속성으로 지정 (글자로 '•'를 넣으면 폰트에 따라 들여쓰기가 달라짐)
    ns = '{http://schemas.openxmlformats.org/drawingml/2006/main}'
    ppr = p._p.get_or_add_pPr()
    ppr.set('marL', str(Inches(0.35))); ppr.set('indent', str(-Inches(0.35)))
    ppr.append(ppr.makeelement(ns + 'buFont', {'typeface': 'Arial'}))
    ppr.append(ppr.makeelement(ns + 'buChar', {'char': '•'}))


def build_naive(slides, out):
    prs = Presentation()
    for s in slides:
        sl = prs.slides.add_slide(prs.slide_layouts[1])  # 제목+내용 레이아웃
        if s['no'] == 1:
            sl.shapes.title.text = s['items'][0].split(': ', 1)[1]
            continue  # 본문 자리표시자를 채우지 않음
        sl.shapes.title.text = s['section']
        sl.placeholders[1].text = '\n'.join(s['items'])
    prs.save(out)


def build(slides, out):
    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
    blank = prs.slide_layouts[6]
    for s in slides:
        sl = prs.slides.add_slide(blank)
        bar = sl.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, Inches(0.25), prs.slide_height)
        bar.fill.solid(); bar.fill.fore_color.rgb = ACCENT; bar.line.fill.background(); bar.name = 'accent-bar'
        if s['no'] == 1:
            title = s['items'][0].split(': ', 1)[1]
            sub = s['items'][1].split(': ', 1)[1]
            tb = sl.shapes.add_textbox(Inches(1), Inches(2.6), Inches(11), Inches(1.2)); tb.name = 'title'
            text(tb.text_frame, title, 36, bold=True)
            tb = sl.shapes.add_textbox(Inches(1), Inches(3.8), Inches(11), Inches(1.6)); tb.name = 'body'
            text(tb.text_frame, sub, 22, MUTED)
            text(tb.text_frame, s['items'][2], 22, MUTED, first=False)
            continue
        tb = sl.shapes.add_textbox(Inches(1), Inches(0.7), Inches(11.3), Inches(1)); tb.name = 'title'
        text(tb.text_frame, s['section'], 36, bold=True)
        tb = sl.shapes.add_textbox(Inches(1), Inches(1.9), Inches(11.3), Inches(4.8)); tb.name = 'body'
        tb.text_frame.word_wrap = True
        for i, item in enumerate(s['items']):
            p = text(tb.text_frame, item, 20, first=(i == 0))
            p.space_after = Pt(14)
            bullet(p)
        tb = sl.shapes.add_textbox(Inches(1), Inches(6.8), Inches(11.3), Inches(0.4)); tb.name = 'footer'
        text(tb.text_frame, f"{s['no']} / {len(slides)}  ·  {s['time']}", 20, MUTED)
    prs.save(out)


if __name__ == '__main__':
    slides = parse(NOTE.read_text(encoding='utf-8'))
    if '--naive' in sys.argv:
        build_naive(slides, 'draft_1차.pptx'); print('draft_1차.pptx 생성')
    else:
        build(slides, '243432_박민서_텀프로젝트_제안서.pptx'); print(f'243432_박민서_텀프로젝트_제안서.pptx 생성 ({len(slides)}장)')
