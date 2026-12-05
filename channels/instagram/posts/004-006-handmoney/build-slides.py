import re,sys
P=sys.argv[1]
src=open('channels/instagram/posts/001-003-intro/slides.html',encoding='utf-8').read()
svg=re.search(r'<svg viewBox="110\.0 61\.0 686\.5 136\.5".*?</svg>',src,re.S).group(0)
wm=svg.replace('#FFFFFF','#0F1110').replace('width="180" height="36"','width="200" height="40"')
LABEL='<div class="label">branch 01 ▸ 핸드머니</div>'

def head(title, sub=''):
    return f'<div class="head"><h1>{title}</h1>' + (f'<p>{sub}</p>' if sub else '') + '</div>'

def frame(img, left=220, top=520, width=640, height=900, y=0, extra=''):
    return (f'<div class="phone" style="left:{left}px;top:{top}px;width:{width}px;height:{height}px">'
            f'<img src="screens/{img}" style="margin-top:-{y}px">{extra}</div>')

def screen(sid, title, sub, img, **kw):
    return f'\n<section class="slide" id="{sid}">\n  {LABEL}\n  {head(title, sub)}\n  {frame(img, **kw)}\n</section>'

def get(sid):
    return f'''
<section class="slide" id="{sid}">
  {LABEL}
  <div class="center" style="padding-bottom:80px">
    <img class="icon" src="screens/app-icon-512.png" alt="" style="width:160px;height:160px;border-radius:37px">
    <div class="name" style="font-size:88px;margin-top:40px">핸드머니</div>
    <div class="get">무료 · Google Play에서 '핸드머니'<br><span class="url">handmoney.kr</span></div>
  </div>
  <div class="sign">{wm}</div>
</section>'''

def rows(sid, title, items):
    r=''.join(f'<li><b>{a}</b><span>{b}</span></li>' for a,b in items)
    return f'\n<section class="slide" id="{sid}">\n  {LABEL}\n  {head(title)}\n  <ul class="rows">{r}</ul>\n</section>'

CSS='''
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
.head { position: absolute; left: 0; right: 0; top: 176px; text-align: center; }
.head h1 { font-weight: 700; font-size: 80px; line-height: 1.25; letter-spacing: -0.02em; }
.head p { margin-top: 28px; font-weight: 400; font-size: 36px; line-height: 1.5; color: var(--ink-2); }
/* 화면 틀: 대각 라운드(왼쪽 위 · 오른쪽 아래), 그림자 없음 */
.phone { position: absolute; overflow: hidden; border: 3px solid var(--line); border-radius: 56px 0 56px 0; background: var(--sub-bg); }
.phone img { display: block; width: 100%; }
.hl { position: absolute; border: 5px solid var(--point); border-radius: 16px 0 16px 0; }
.center { position: absolute; inset: 0; display: flex; flex-direction: column; align-items: center; justify-content: center; text-align: center; }
.icon { width: 200px; height: 200px; border-radius: 46px; display: block; }
.name { margin-top: 48px; font-weight: 700; font-size: 112px; line-height: 1.2; letter-spacing: -0.02em; }
.lead { margin-top: 32px; font-weight: 600; font-size: 44px; line-height: 1.4; letter-spacing: -0.01em; color: var(--ink-2); }
.tag { font-weight: 600; font-size: 34px; color: var(--point); }
.big { font-weight: 700; font-size: 104px; line-height: 1.25; letter-spacing: -0.02em; }
.get { margin-top: 40px; font-weight: 600; font-size: 44px; line-height: 1.6; letter-spacing: -0.01em; }
.get .url { color: var(--point); }
.rows { position: absolute; left: 120px; right: 120px; top: 560px; list-style: none; border-top: 3px solid var(--ink); }
.rows li { display: flex; justify-content: space-between; align-items: baseline; padding: 44px 8px; border-bottom: 2px solid var(--line); }
.rows b { font-weight: 700; font-size: 60px; letter-spacing: -0.02em; }
.rows span { font-weight: 400; font-size: 34px; color: var(--ink-2); }
.duo { position: absolute; left: 0; right: 0; top: 1310px; display: flex; justify-content: center; gap: 40px; font-weight: 600; font-size: 28px; color: var(--ink-2); }
.cover .head { top: 150px; }
.cover .head h1 { font-size: 92px; }
.kicker { display: block; margin-bottom: 28px; font-weight: 600; font-size: 34px; letter-spacing: -0.01em; color: var(--point); }
.hero { position: absolute; left: 100px; width: 880px; overflow: hidden; border: 3px solid var(--line); border-radius: 56px 0 56px 0; background: var(--sub-bg); }
.hero img { display: block; width: 100%; }
.form { padding: 40px 56px; background: var(--bg); }
.form .f { display: flex; justify-content: space-between; align-items: center; padding: 30px 0; border-bottom: 2px solid var(--line); }
.form .f:last-child { border-bottom: 0; }
.form .k { font-weight: 600; font-size: 44px; letter-spacing: -0.01em; }
.form .v { font-weight: 600; font-size: 34px; color: var(--point); }
.quote { position: absolute; left: 120px; right: 120px; top: 600px; padding: 64px 64px 72px; background: var(--sub-bg); border-radius: 56px 0 56px 0; }
.quote .q-label { font-weight: 600; font-size: 30px; color: var(--point); }
.quote .q-text { margin-top: 32px; font-weight: 600; font-size: 52px; line-height: 1.45; letter-spacing: -0.02em; }
.quote .q-note { margin-top: 40px; font-weight: 400; font-size: 30px; color: var(--ink-2); }
.rows.sm b { font-size: 46px; }
.sign { position: absolute; left: 0; right: 0; bottom: 96px; display: flex; justify-content: center; }
'''

S=[]
def cover(sid, kicker, title, sub, hero):
    k = f'<span class="kicker">{kicker}</span>' if kicker else ''
    return f'\n<section class="slide cover" id="{sid}">\n  {LABEL}\n  <div class="head">{k}<h1>{title}</h1><p>{sub}</p></div>\n  {hero}\n</section>'

# 004 · 출시 — 표지 후킹: 스스로 묻게 한다 → 답은 4장(검토)
S.append('\n<!-- 004 · 출시 -->')
S.append(cover("p004-1","새로 나온 가계부 · 핸드머니","이번 달 계획,<br>몇 개 지켰나요?","핸드머니는 월말에 점 하나로 알려 줍니다.",
  '<div class="hero" style="top:640px"><img src="screens/hero-004-review.png"></div>'))
S.append(screen("p004-2","월급이 들어오면,<br>먼저 나눕니다.","저축과 소비로. 남는 돈까지.","03-plan-light.png"))
S.append(screen("p004-3","쓴 돈은<br>그날 달력에.","날짜를 누르면 그날 기록이 보입니다.","01-record-light.png"))
S.append(screen("p004-4","월말에는<br>점 하나로.","초록은 계획대로, 빨강은 어긋난 곳.","04-review-light.png"))
S.append(get("p004-5"))

# 005 · 적는 순간 남은 예산 — 표지 후킹: 일상의 장면 하나
S.append('\n<!-- 005 · 적는 순간 -->')
hl_hero='<div class="hl" style="left:54px;top:36px;width:702px;height:76px"></div>'
S.append(cover("p005-1","","이 점심,<br>먹어도 될까?","금액을 적는 순간, 이번 달 식비가 얼마 남는지 보입니다.",
  f'<div class="hero" style="top:610px;left:150px;width:780px">'
  f'<img src="screens/hero-005-entry.png">{hl_hero}</div>'))
hl_items='<div class="hl" style="left:27px;top:85px;width:570px;height:155px"></div>'
S.append(screen("p005-2","항목은<br>내 계획 그대로.","이번 달 계획에 적은 항목이 기록 칸이 됩니다. 고르기만 하면 됩니다.","02-record-entry-light.png", left=140, width=800, y=533, extra=hl_items))
hl_repeat='<div class="hl" style="left:566px;top:66px;width:208px;height:66px"></div>'
S.append(screen("p005-3","매달 나가는 돈은<br>한 번만 적습니다.","'매월 반복'을 켜 두면 다음 달부터 알아서 적힙니다.","02-record-entry-light.png", left=140, width=800, y=479, extra=hl_repeat))
S.append(screen("p005-4","바탕화면에서<br>바로 적습니다.","앱을 열지 않아도, 홈 화면 위젯의 '+ 기록'으로.","widget-from-store.png", left=160, top=560, width=760, height=701))
S.append(get("p005-5"))

# 006 · 자산관리의 힘 — 표지 후킹: 진행률 숫자 (달성한 것 + 다음 목표)
# 초안: 저축 · 랭킹 화면은 스토어 합성(10월)에서 잘라 씀 → 11월 원본이 오면 교체
S.append('\n<!-- 006 · 자산관리의 힘 -->')
hl6=('<div class="hl" style="left:10px;top:6px;width:854px;height:96px"></div>'
     '<div class="hl" style="left:10px;top:398px;width:854px;height:96px"></div>')
S.append(cover("p006-1","셀프자산관리 · 핸드머니","비상금은 달성.<br>1억까지 15%.","모은 돈으로, 다음 목표까지 얼마 남았는지 보여 줍니다.",
  f'<div class="hero" style="top:640px"><img src="screens/draft-hero-006-oct.png">{hl6}</div>'))
S.append(screen("p006-2","흩어진 돈을<br>한눈에.","적금 · 주식 · 청약 · 현금, 6개월 흐름까지.","draft-savings-oct.png"))
S.append(screen("p006-3","에어팟부터<br>내 집 마련까지.","모은 돈으로 10개 목표를 하나씩 달성합니다.","draft-ranking-oct.png"))
S.append(f'''
<section class="slide" id="p006-4">
  {LABEL}
  {head("하루 하나,<br>절약 습관.","매일 바뀌는 오늘의 절약팁. 금융상품 권유 없이, 습관만.")}
  <div class="quote"><div class="q-label">오늘의 절약팁</div>
    <div class="q-text">“월급날 저축부터 자동이체해 두면,<br>남는 돈으로 생활하는<br>습관이 생겨요.”</div>
    <div class="q-note">27가지 중 하나 · 앱 메뉴에서</div></div>
</section>''')
S.append(rows("p006-5","민감한 정보는<br>받지 않습니다.",[("계좌번호 · 카드번호 · 실명","받지 않음"),("은행 · 카드 연결","없음"),("이메일 · 닉네임","암호화 저장"),("새 기기 로그인","이메일 인증")]).replace('class="rows"','class="rows sm"'))
S.append(get("p006-6"))

html=('<!doctype html>\n<html lang="ko"><head><meta charset="utf-8">\n<title>brancher — posts 004–006 · 핸드머니</title>\n<style>'
      + CSS + '</style></head><body>\n' + '\n'.join(S) + '\n</body></html>\n')
open(f'{P}/slides.html','w',encoding='utf-8').write(html)
