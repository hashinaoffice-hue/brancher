import re, sys
from PIL import Image

P = sys.argv[1]
src = open('channels/instagram/posts/001-003-intro/slides.html', encoding='utf-8').read()
svg = re.search(r'<svg viewBox="110\.0 61\.0 686\.5 136\.5".*?</svg>', src, re.S).group(0)
wm = svg.replace('#FFFFFF', '#0F1110').replace('width="180" height="36"', 'width="200" height="40"')
LABEL = '<div class="label">branch 01 ▸ 핸드머니</div>'

# ── 판형 (제작 규칙 · 2026.12.05) ─────────────────────────────────────
# 좌우 · 아래 여백 96 (라벨 자리와 같다). 제목 위 176.
# 안쪽 장의 화면 틀은 모든 장이 같은 높이와 자리: 위 522 · 아래 1254 (높이 732), 가운데 정렬.
#   폭은 장마다 다르다 — 화면을 줄 사이가 아니라 카드 끝 · 빈 바탕에서 자르려고 보여 줄 범위를 고르고,
#   그 범위가 732 높이에 들어가는 폭을 계산한다. (줄 사이에서 자르면 글자가 틀에 붙어 보였다)
# 표지의 화면 조각도 같은 원칙: 위 624 · 아래 1254 (높이 630), 폭은 계산 (최대 888 = 좌우 96)
#   → 그리드에서 세 표지의 화면 조각이 같은 높이 · 같은 줄에 선다.
# 화면 틀의 둥근 모서리(왼쪽 위 · 오른쪽 아래 56) 안쪽에는 내용이 닿지 않게 여백을 남긴다.
# 검수: node tools/check-slides.js (여백 · 틀에 걸린 내용 · 강조 테두리 · 간격 표)
SAFE, BOTTOM = 96, 1254
BOX_TOP, BOX_H = 522, 732
COVER_TOP, COVER_H = 624, 630


def head(title, sub='', kicker=''):
    k = f'<span class="kicker">{kicker}</span>' if kicker else ''
    return f'<div class="head">{k}<h1>{title}</h1>' + (f'<p>{sub}</p>' if sub else '') + '</div>'


def shot(img, box, w, left=None, top=None, bottom=None, hls=(), pad=12):
    """화면 원본(img)에서 box=(x0,y0,x1,y1) 원본 픽셀을 잘라 폭 w 의 틀에 담는다.
    y0 가 음수면 위에 앱 바탕색 여백이 생긴다. hls = 강조할 원본 영역들."""
    nat_w = Image.open(f'{P}/screens/{img}').size[0]
    x0, y0, x1, y1 = box
    s = w / (x1 - x0)
    h = round((y1 - y0) * s)
    if top is None:
        top = bottom - h
    if left is None:
        left = round((1080 - w) / 2)
    extra = ''.join(
        f'<div class="hl" style="left:{(a - x0) * s - pad:.0f}px;top:{(b - y0) * s - pad:.0f}px;'
        f'width:{(c - a) * s + 2 * pad:.0f}px;height:{(d - b) * s + 2 * pad:.0f}px"></div>'
        for a, b, c, d in hls)
    return (f'<div class="phone" style="left:{left}px;top:{top}px;width:{w}px;height:{h}px">'
            f'<img src="screens/{img}" style="width:{nat_w * s:.2f}px;margin-left:{-x0 * s:.2f}px;'
            f'margin-top:{-y0 * s:.2f}px">{extra}</div>')


def box(img, crop, top=BOX_TOP, height=BOX_H, **kw):
    """crop 범위를 정해진 높이에 맞춰 담는다 (폭은 계산, 가운데 정렬)."""
    x0, y0, x1, y1 = crop
    w = round(height * (x1 - x0) / (y1 - y0))
    assert w <= 1080 - 2 * SAFE, (img, w)
    return shot(img, crop, w, top=top, **kw)


def cover_box(img, crop, **kw):
    return box(img, crop, top=COVER_TOP, height=COVER_H, **kw)


def slide(sid, *parts, cls='slide'):
    return f'\n<section class="{cls}" id="{sid}">\n  {LABEL}\n  ' + '\n  '.join(parts) + '\n</section>'


def get(sid):
    return slide(sid, f'''<div class="center" style="padding-bottom:80px">
    <img class="icon" src="screens/app-icon-512.png" alt="">
    <div class="name">핸드머니</div>
    <div class="get">무료 · Google Play에서 '핸드머니'<br><span class="url">handmoney.kr</span></div>
  </div>''', f'<div class="sign">{wm}</div>')


def zone(inner):
    """글자 블록(인용 · 표)은 제목 아래 남은 자리(522–1254)의 가운데에 둔다."""
    return f'<div class="zone">{inner}</div>'


CSS = '''
@font-face { font-family: Pretendard; font-weight: 400; src: url(../../../../brand/fonts/Pretendard-Regular.woff2) format("woff2"); }
@font-face { font-family: Pretendard; font-weight: 600; src: url(../../../../brand/fonts/Pretendard-SemiBold.woff2) format("woff2"); }
@font-face { font-family: Pretendard; font-weight: 700; src: url(../../../../brand/fonts/Pretendard-Bold.woff2) format("woff2"); }
/* 가지 색: 핸드머니 public/css/tokens.css 그대로 */
:root { --bg:#FFFFFF; --sub-bg:#F2F4F7; --ink:#131415; --ink-2:#4B5666; --point:#1153ED; --line:#DBE1E8; }
* { box-sizing: border-box; margin: 0; padding: 0; }
body { background: #888; font-family: Pretendard, sans-serif; color: var(--ink); -webkit-font-smoothing: antialiased; }
.slide { position: relative; width: 1080px; height: 1350px; background: var(--bg); overflow: hidden; margin: 0 0 40px; }
/* 브랜처 틀: 라벨 — 모든 장 같은 자리 */
.label { position: absolute; left: 96px; top: 88px; font-weight: 600; font-size: 30px; letter-spacing: -0.01em; color: var(--ink-2); }
.head { position: absolute; left: 96px; right: 96px; top: 176px; text-align: center; }
.head h1 { font-weight: 700; font-size: 80px; line-height: 1.25; letter-spacing: -0.02em; }
.head p { margin-top: 28px; font-weight: 400; font-size: 36px; line-height: 1.5; color: var(--ink-2); }
.cover .head h1 { font-size: 92px; }
.kicker { display: block; margin-bottom: 24px; font-weight: 600; font-size: 34px; line-height: 1.2; letter-spacing: -0.01em; color: var(--point); }
/* 화면 틀: 대각 라운드(왼쪽 위 · 오른쪽 아래), 그림자 없음 */
.phone { position: absolute; overflow: hidden; border: 3px solid var(--line); border-radius: 56px 0 56px 0; background: var(--sub-bg); }
.phone img { display: block; max-width: none; }
.hl { position: absolute; border: 5px solid var(--point); border-radius: 16px 0 16px 0; }
.zone { position: absolute; left: 96px; right: 96px; top: 522px; bottom: 96px; display: flex; flex-direction: column; justify-content: center; }
.center { position: absolute; inset: 0; display: flex; flex-direction: column; align-items: center; justify-content: center; text-align: center; }
.icon { width: 160px; height: 160px; border-radius: 37px; display: block; }
.name { margin-top: 40px; font-weight: 700; font-size: 88px; line-height: 1.2; letter-spacing: -0.02em; }
.get { margin-top: 40px; font-weight: 600; font-size: 44px; line-height: 1.6; letter-spacing: -0.01em; }
.get .url { color: var(--point); }
.rows { list-style: none; border-top: 3px solid var(--ink); }
.rows li { display: flex; justify-content: space-between; align-items: baseline; padding: 44px 8px; border-bottom: 2px solid var(--line); }
.rows b { font-weight: 700; font-size: 46px; letter-spacing: -0.02em; }
.rows span { font-weight: 400; font-size: 34px; color: var(--ink-2); }
.quote { padding: 64px 64px 72px; background: var(--sub-bg); border-radius: 56px 0 56px 0; }
.quote .q-label { font-weight: 600; font-size: 30px; color: var(--point); }
.quote .q-text { margin-top: 32px; font-weight: 600; font-size: 52px; line-height: 1.45; letter-spacing: -0.02em; }
.quote .q-note { margin-top: 40px; font-weight: 400; font-size: 30px; color: var(--ink-2); }
.sign { position: absolute; left: 0; right: 0; bottom: 96px; display: flex; justify-content: center; }
'''

S = []
# 004 · 출시 — 표지 후킹: 스스로 묻게 한다 → 답은 4장(검토)
S.append('\n<!-- 004 · 출시 -->')
S.append(slide('p004-1', head('이번 달 계획,<br>몇 개 지켰나요?', '핸드머니는 월말에 점 하나로 알려 줍니다.', '새로 나온 가계부 · 핸드머니'),
               cover_box('04-review-light.png', (0, 150, 1170, 1100)), cls='slide cover'))
S.append(slide('p004-2', head('월급이 들어오면,<br>먼저 나눕니다.', '저축과 소비로. 남는 돈까지.'), box('03-plan-light.png', (0, 0, 1170, 1132))))
S.append(slide('p004-3', head('쓴 돈은<br>그날 달력에.', '하루하루 쓴 돈이 달력 칸에 보입니다.'), box('01-record-light.png', (0, 0, 1170, 1150))))
S.append(slide('p004-4', head('월말에는<br>점 하나로.', '초록은 계획대로, 빨강은 어긋난 곳.'), box('04-review-light.png', (48, 1100, 1122, 2075))))
S.append(get('p004-5'))

# 005 · 적는 순간 남은 예산 — 표지 후킹: 일상의 장면 하나
# 장마다 다른 화면: 표지 = 기록 창 / 2 = 계획(항목의 출처) / 3 = 정기구독 / 4 = 위젯
S.append('\n<!-- 005 · 적는 순간 -->')
S.append(slide('p005-1', head('이 점심,<br>먹어도 될까?', '금액을 적는 순간, 이번 달 식비가 얼마 남는지 보입니다.', '직접 적는 가계부 · 핸드머니'),
               cover_box('02-record-entry-light.png', (3, 776, 1167, 1602),
                         hls=[(62, 1158, 554, 1194)], pad=14), cls='slide cover'))
S.append(slide('p005-2', head('항목은<br>내 계획 그대로.', '계획에 적은 항목이 그대로 기록 칸이 됩니다.'),
               box('03-plan-light.png', (40, 1118, 1130, 2110), hls=[(96, 1342, 1074, 1439)], pad=4)))
S.append(slide('p005-3', head('매달 나가는 돈은<br>한 번만 적습니다.', "정기구독은 결제일에, '매월 반복'은 다음 달부터 알아서."),
               box('05-subs-light.png', (0, 140, 1170, 1555))))
S.append(slide('p005-4', head('바탕화면에서<br>바로 적습니다.', "앱을 열지 않아도, 홈 화면 위젯의 '+ 기록'으로."),
               shot('widget-from-store.png', (0, 0, 644, 589), 800, top=BOX_TOP)))
S.append(get('p005-5'))

# 006 · 자산관리의 힘 — 표지 후킹: 진행률 숫자 (달성한 것 + 앱이 강조하는 다음 목표)
# 초안: 저축 · 랭킹 화면은 스토어 합성(10월, 1배)에서 잘라 씀 → 11월 원본이 오면 교체하고 숫자도 맞춘다
S.append('\n<!-- 006 · 자산관리의 힘 -->')
S.append(slide('p006-1', head('비상금은 달성.<br>다음 목표는 29%.', '모은 돈이 다음 목표의 몇 %인지 보여 줍니다.', '셀프자산관리 · 핸드머니'),
               cover_box('draft-ranking-oct.png', (0, 343, 664, 870)), cls='slide cover'))
S.append(slide('p006-2', head('흩어진 돈을<br>한눈에.', '적금 · 주식 · 청약 · 현금, 6개월 흐름까지.'),
               box('draft-savings-oct.png', (0, -12, 664, 960))))
S.append(slide('p006-3', head('에어팟부터<br>내 집 마련까지.', '모은 돈으로 10개 목표를 하나씩 달성합니다.'),
               box('draft-ranking-oct.png', (0, 130, 664, 880))))
S.append(slide('p006-4', head('하루 하나,<br>절약 습관.', '매일 바뀌는 오늘의 절약팁. 금융상품 권유 없이, 습관만.'),
               zone('<div class="quote"><div class="q-label">오늘의 절약팁</div>'
                    '<div class="q-text">“월급날 저축부터 자동이체해 두면,<br>남는 돈으로 생활하는<br>습관이 생겨요.”</div>'
                    '<div class="q-note">27가지 중 하나 · 앱 메뉴에서</div></div>')))
rows = [('계좌번호 · 카드번호 · 실명', '받지 않음'), ('은행 · 카드 연결', '없음'), ('이메일 · 닉네임', '암호화 저장'), ('새 기기 로그인', '이메일 인증')]
S.append(slide('p006-5', head('민감한 정보는<br>받지 않습니다.', '직접 적는 가계부라, 처음부터 필요 없습니다.'),
               zone('<ul class="rows">' + ''.join(f'<li><b>{a}</b><span>{b}</span></li>' for a, b in rows) + '</ul>')))
S.append(get('p006-6'))

html = ('<!doctype html>\n<html lang="ko"><head><meta charset="utf-8">\n<title>brancher — posts 004–006 · 핸드머니</title>\n<style>'
        + CSS + '</style></head><body>\n' + '\n'.join(S) + '\n</body></html>\n')
open(f'{P}/slides.html', 'w', encoding='utf-8').write(html)
