import re, sys
from PIL import Image

P = sys.argv[1]
src = open('channels/instagram/posts/001-003-intro/slides.html', encoding='utf-8').read()
svg = re.search(r'<svg viewBox="110\.0 61\.0 686\.5 136\.5".*?</svg>', src, re.S).group(0)
wm = svg.replace('#FFFFFF', '#0F1110').replace('width="180" height="36"', 'width="200" height="40"')
LABEL = '<div class="label">branch 01 ▸ 핸드머니</div>'

# ── 판형 (제작 규칙 · 2026.12.05) ─────────────────────────────────────
# 좌우 · 아래 여백 96 (라벨 자리와 같다). 제목 위 176.
# 화면 틀은 '자리(zone)' 안에 최대 크기로 넣고 가운데에 둔다.
#   안쪽 장: 자리 522–1254 · 최대 888 × 732 / 표지: 자리 624–1254 · 최대 888 × 630
# 틀 안쪽 여백은 네 변이 같다 (tidy): 틀 테두리에서 처음 보이는 것(글자 · 선 · 카드 가장자리)까지의
#   거리를 원본 픽셀로 재서 가장 작은 변에 맞춘다. 바탕과 다른 색 띠가 테두리에 얇게 남지 않게 한다.
#   (2026.12.05 사용자 지적: 표지 왼쪽에 회색 띠 8px · 오른쪽 2px · 아래 17px — 들쭉날쭉)
# 화면 틀의 둥근 모서리(왼쪽 위 · 오른쪽 아래 56) 안쪽에는 내용이 닿지 않는다.
# 검수: node tools/check-slides.js (여백 · 틀에 걸린 내용 · 안쪽 여백 · 강조 테두리 · 간격 표)
import numpy as np

SAFE, BOTTOM = 96, 1254
MAX_W = 1080 - 2 * SAFE
ZONE = (522, BOTTOM, 732)        # 안쪽 장: 위, 아래, 최대 높이
COVER_ZONE = (624, BOTTOM, 630)  # 표지


def head(title, sub='', kicker=''):
    k = f'<span class="kicker">{kicker}</span>' if kicker else ''
    return f'<div class="head">{k}<h1>{title}</h1>' + (f'<p>{sub}</p>' if sub else '') + '</div>'


def shot(img, box, w, left=None, top=None, hls=(), pad=12, bg=None):
    """화면 원본(img)에서 box=(x0,y0,x1,y1) 원본 픽셀을 잘라 폭 w 의 틀에 담는다.
    원본 밖(음수 등)은 틀 바탕(bg = 앱 바탕색)으로 보인다. hls = 강조할 원본 영역들."""
    nat_w = Image.open(f'{P}/screens/{img}').size[0]
    x0, y0, x1, y1 = box
    s = w / (x1 - x0)
    h = round((y1 - y0) * s)
    if left is None:
        left = round((1080 - w) / 2)
    extra = ''.join(
        f'<div class="hl" style="left:{(a - x0) * s - pad:.0f}px;top:{(b - y0) * s - pad:.0f}px;'
        f'width:{(c - a) * s + 2 * pad:.0f}px;height:{(d - b) * s + 2 * pad:.0f}px"></div>'
        for a, b, c, d in hls)
    bgs = f';background:{bg}' if bg else ''
    # 틀 테두리(3px)는 바깥에 더한다 — 안쪽 w × h 가 그대로 잘라 낸 화면 (테두리가 화면을 먹지 않게)
    return (f'<div class="phone" style="left:{left - 3}px;top:{top - 3}px;width:{w + 6}px;height:{h + 6}px{bgs}">'
            f'<img src="screens/{img}" style="width:{nat_w * s:.2f}px;margin-left:{-x0 * s:.2f}px;'
            f'margin-top:{-y0 * s:.2f}px">{extra}</div>')


def _arr(img):
    return np.asarray(Image.open(f'{P}/screens/{img}').convert('RGB')).astype(int)


def tidy(img, crop, extend=False, cap=64, tol=4, extra=()):
    """crop 의 네 변 안쪽 여백을 같게 맞춘 새 crop 과 바탕색을 돌려준다.
    extend=True 면 원본 밖을 앱 바탕색으로 채운 것으로 보고 바깥으로도 넓힐 수 있다 (전체 화면용).
    cap = 여백 상한(원본 픽셀)."""
    a = _arr(img)
    H0, W0 = a.shape[:2]
    padn = 400 if extend else 0
    bgc = a[2, 2] if extend else None
    if extend:
        a = np.pad(a, ((padn, padn), (padn, padn), (0, 0)), mode='constant')
        a[:padn, :] = bgc; a[-padn:, :] = bgc; a[:, :padn] = bgc; a[:, -padn:] = bgc
    g = a.mean(axis=2)
    x0, y0, x1, y1 = [int(round(v)) + padn for v in crop]

    def line(side, d, b):
        x0, y0, x1, y1 = b
        if side in ('t', 'b'):
            k = int((x1 - x0) * 0.08)
            y = y0 + d if side == 't' else y1 - 1 - d
            return g[y, x0 + k:x1 - k]
        k = int((y1 - y0) * 0.08)
        x = x0 + d if side == 'l' else x1 - 1 - d
        return g[y0 + k:y1 - k, x]

    ex = [tuple(v + padn for v in r) for r in extra]  # 강조 테두리처럼 화면 위에 얹는 것도 내용으로 친다

    def margin(side, b):
        base = np.median(line(side, 0, b))
        d = 0
        while d < 600 and np.all(np.abs(line(side, d, b) - base) <= tol):
            d += 1
        x0, y0, x1, y1 = b
        for rx0, ry0, rx1, ry1 in ex:
            d = min(d, max(0, int({'l': rx0 - x0, 't': ry0 - y0, 'r': x1 - rx1, 'b': y1 - ry1}[side])))
        return d, base

    def room(side, b):  # 바깥으로 같은 바탕이 이어지는 거리
        _, base = margin(side, b)
        x0, y0, x1, y1 = b
        d = 0
        while d < 600:
            nb = {'l': (x0 - d - 1, y0, x1, y1), 't': (x0, y0 - d - 1, x1, y1),
                  'r': (x0, y0, x1 + d + 1, y1), 'b': (x0, y0, x1, y1 + d + 1)}[side]
            if min(nb) < 0 or nb[2] > g.shape[1] or nb[3] > g.shape[0]:
                break
            if not np.all(np.abs(line(side, 0, nb) - base) <= tol):
                break
            d += 1
        return d

    b = [x0, y0, x1, y1]
    for _ in range(4):
        m = {sd: margin(sd, b)[0] for sd in 'ltrb'}
        r = {sd: room(sd, b) for sd in 'ltrb'}
        p = min(cap, min(m[sd] + r[sd] for sd in 'ltrb'))
        b = [b[0] + (m['l'] - p), b[1] + (m['t'] - p), b[2] - (m['r'] - p), b[3] - (m['b'] - p)]
    m = {sd: margin(sd, b)[0] for sd in 'ltrb'}
    assert max(m.values()) - min(m.values()) <= 2, (img, m)
    edge = a[b[1], b[0]] if not extend else bgc
    bg = '#%02X%02X%02X' % tuple(int(v) for v in edge)
    return tuple(v - padn for v in b), bg, p


PAD = 26  # 틀 안쪽 여백(화면 px) — 모든 장 같게


def place(img, crop, zone=ZONE, extend=False, hls=(), pad=12):
    """crop 을 다듬고(tidy: 네 변 여백을 같게) 자리 안 최대 크기로 가운데에 담는다.
    여백은 모든 장이 PAD(26px)가 되도록 원본 픽셀 상한을 배율에 맞춰 다시 계산한다."""
    top, bottom, max_h = zone
    cap, s = 64, 1
    for _ in range(5):
        e = pad / s  # 강조 테두리 바깥 끝 (원본 픽셀, 테두리는 상자 안쪽에 그려짐)
        ext = [(a - e, b - e, c2 + e, d + e) for a, b, c2, d in hls]
        c, bg, p = tidy(img, crop, extend=extend, cap=cap, extra=ext)
        x0, y0, x1, y1 = c
        s = min((MAX_W - 6) / (x1 - x0), (max_h - 6) / (y1 - y0))
        cap = max(1, round(PAD / s))
    s = min((MAX_W - 6) / (x1 - x0), (max_h - 6) / (y1 - y0))   # 테두리 3px × 2 를 뺀 안쪽
    w, h = round((x1 - x0) * s), round((y1 - y0) * s)
    t = round(top + 3 + (bottom - top - 6 - h) / 2)
    return shot(img, c, w, top=t, hls=hls, pad=pad, bg=bg)


def slide(sid, *parts, cls='slide'):
    return f'\n<section class="{cls}" id="{sid}">\n  {LABEL}\n  ' + '\n  '.join(parts) + '\n</section>'


def get(sid):
    return slide(sid, f'''<div class="center" style="padding-bottom:80px">
    <img class="icon" src="screens/app-icon-512.png" alt="">
    <div class="name">핸드머니</div>
    <div class="get">무료 · Google Play에서 ‘핸드머니’<br><span class="url">handmoney.kr</span></div>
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
.quote { padding: 64px; background: var(--sub-bg); border-radius: 56px 0 56px 0; }
.quote .q-label { font-weight: 600; font-size: 30px; color: var(--point); }
.quote .q-text { margin-top: 32px; font-weight: 600; font-size: 52px; line-height: 1.45; letter-spacing: -0.02em; }
.quote .q-note { margin-top: 40px; font-weight: 400; font-size: 30px; color: var(--ink-2); }
.sign { position: absolute; left: 0; right: 0; bottom: 96px; display: flex; justify-content: center; }
'''

S = []
# 004 · 출시 — 표지 후킹: 스스로 묻게 한다 → 답은 4장(검토)
S.append('\n<!-- 004 · 출시 -->')
S.append(slide('p004-1', head('이번 달 소비 계획,<br>몇 개 지켰나요?', '월말에 점 하나로 알려 줍니다.', '새로 나온 가계부 · 핸드머니'),
               place('04-review-light.png', (62, 1105, 1108, 2030), zone=COVER_ZONE), cls='slide cover'))
S.append(slide('p004-2', head('월급이 들어오면,<br>먼저 나눕니다.', '저축과 소비로. 남는 돈까지.'), place('03-plan-light.png', (0, 0, 1170, 510), extend=True)))
S.append(slide('p004-3', head('쓴 돈은<br>그날 달력에.', '하루하루 쓴 돈이 달력 칸에 보입니다.'), place('01-record-light.png', (0, 0, 1170, 978), extend=True)))
S.append(slide('p004-4', head('월말에는<br>점 하나로.', '초록은 계획대로, 빨강은 어긋난 곳.'), place('04-review-light.png', (62, 500, 1108, 1100))))
S.append(get('p004-5'))

# 005 · 적는 순간 남은 예산 — 표지 후킹: 일상의 장면 하나
# 장마다 다른 화면: 표지 = 기록 창 / 2 = 계획(항목의 출처) / 3 = 정기구독 / 4 = 위젯
S.append('\n<!-- 005 · 적는 순간 -->')
S.append(slide('p005-1', head('이 점심,<br>먹어도 될까?', '금액을 적는 순간, 이번 달 식비가 얼마 남는지 보입니다.', '직접 적는 가계부 · 핸드머니'),
               place('02-record-entry-light.png', (0, 760, 1170, 1602), zone=COVER_ZONE,
                         hls=[(52, 1146, 1118, 1202)], pad=10), cls='slide cover'))
S.append(slide('p005-2', head('항목은<br>내 계획 그대로.', '계획에 적은 항목이 그대로 기록 칸이 됩니다.'),
               place('03-plan-light.png', (62, 1110, 1108, 2060), hls=[(96, 1342, 1074, 1439)], pad=2)))
S.append(slide('p005-3', head('매달 나가는 돈은<br>한 번만 적습니다.', '정기구독은 결제일에, ‘매월 반복’은 다음 달부터 알아서.'),
               place('05-subs-light.png', (0, 100, 1170, 1600), extend=True)))
S.append(slide('p005-4', head('바탕화면에서<br>바로 적습니다.', '앱을 열지 않아도, 홈 화면 위젯의 ‘+ 기록’으로.'),
               place('widget-from-store.png', (0, 0, 644, 589), extend=True)))
S.append(get('p005-5'))

# 006 · 자산관리의 힘 — 표지 후킹: 진행률 숫자 (달성한 것 + 앱이 강조하는 다음 목표)
# 초안: 저축 · 랭킹 화면은 스토어 합성(10월, 1배)에서 잘라 씀 → 11월 원본이 오면 교체하고 숫자도 맞춘다
S.append('\n<!-- 006 · 자산관리의 힘 -->')
S.append(slide('p006-1', head('비상금은 달성.<br>다음 목표는 29%.', '모은 돈이 다음 목표의 몇 %인지 보여 줍니다.', '셀프자산관리 · 핸드머니'),
               place('draft-ranking-oct.png', (0, 344, 664, 882), zone=COVER_ZONE), cls='slide cover'))
S.append(slide('p006-2', head('흩어진 돈을<br>한눈에.', '적금 · 주식 · 청약 · 현금, 6개월 흐름까지.'),
               place('draft-savings-oct.png', (0, 0, 664, 960), extend=True)))
S.append(slide('p006-3', head('에어팟부터<br>내 집 마련까지.', '모은 돈으로 10개 목표를 하나씩 달성합니다.'),
               place('draft-ranking-oct.png', (0, 130, 664, 870))))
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
