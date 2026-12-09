#!/usr/bin/env python3
"""제안서 PPTX 검증: 슬라이드 수, 폰트 통일, 허용 크기, 빈 자리표시자·불필요한 도형, 본문 줄 수.
사용: python3 check_slides.py <파일.pptx>   (실패하면 종료 코드 1)"""
import re, sys
from pathlib import Path
from pptx import Presentation
from pptx.util import Pt

NOTE = Path('vault/생성형AI활용/텀프로젝트/03 발표 자료/5분 발표 슬라이드 내용.md')
FONT, SIZES, MAX_LINES = '맑은 고딕', {Pt(36), Pt(22), Pt(20)}, 7
ALLOWED = {'title', 'body', 'footer', 'accent-bar'}

prs = Presentation(sys.argv[1])
expected = len(re.findall(r'^## 슬라이드', NOTE.read_text(encoding='utf-8'), flags=re.M))
problems = []
if len(prs.slides) != expected:
    problems.append(f'슬라이드 수 {len(prs.slides)}장 ≠ 노트 {expected}장')
fonts, sizes = set(), set()
for i, sl in enumerate(prs.slides, 1):
    for sh in sl.shapes:
        if sh.is_placeholder:
            problems.append(f'{i}번: 레이아웃 자리표시자 남음 ({sh.name}{", 비어 있음" if not sh.text_frame.text.strip() else ""})')
        elif sh.name not in ALLOWED:
            problems.append(f'{i}번: 허용되지 않은 도형 {sh.name}')
        if not sh.has_text_frame:
            continue
        lines = [p for p in sh.text_frame.paragraphs if p.text.strip()]
        if sh.name == 'body' and len(lines) > MAX_LINES:
            problems.append(f'{i}번: 본문 {len(lines)}줄 (최대 {MAX_LINES})')
        for p in sh.text_frame.paragraphs:
            for r in p.runs:
                fonts.add(r.font.name or '(테마 기본)')
                sizes.add(r.font.size)
bad_fonts = fonts - {FONT}
bad_sizes = {s for s in sizes if s not in SIZES}
if bad_fonts:
    problems.append(f'지정 폰트 외: {sorted(bad_fonts)}')
if bad_sizes:
    problems.append(f'허용 크기 외: {sorted("자동 맞춤(미지정)" if s is None else f"{s.pt:g}pt" for s in bad_sizes)}')
print(f'슬라이드 {len(prs.slides)}장 · 폰트 {sorted(fonts)} · 크기 {sorted("미지정" if s is None else f"{s.pt:g}pt" for s in sizes)}')
for p in problems:
    print('  ✗', p)
print('✓ 검증 통과' if not problems else f'✗ 문제 {len(problems)}건')
sys.exit(1 if problems else 0)
