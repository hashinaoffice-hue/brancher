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
.sign { position: absolute; left: 0; right: 0; bottom: 96px; display: flex; justify-content: center; }
'''

S=[]
# 004 · 출시
S.append(f'''
<!-- 004 · 출시 -->
<section class="slide" id="p004-1">
  {LABEL}
  <div class="center">
    <img class="icon" src="screens/app-icon-512.png" alt="">
    <div class="name">핸드머니</div>
    <div class="lead">계획하고, 기록하고, 검토하는 가계부.</div>
    <div class="tag" style="margin-top:72px">Google Play 출시</div>
  </div>
</section>''')
S.append(screen("p004-2","월급이 들어오면,<br>먼저 나눕니다.","저축과 소비로. 남는 돈까지.","03-plan-light.png"))
S.append(screen("p004-3","쓴 돈은<br>그날 달력에.","날짜를 누르면 그날 기록이 보입니다.","01-record-light.png"))
S.append(screen("p004-4","월말에는<br>점 하나로.","초록은 계획대로, 빨강은 어긋난 곳.","04-review-light.png"))
S.append(get("p004-5"))

# 005 · 직접 적는 가계부 — 표지는 그리드 가운데: 화면 한 대
S.append('\n<!-- 005 · 직접 적는 가계부 -->')
S.append(screen("p005-1","쓴 돈은,<br>직접 적습니다.","직접 적으면, 쓴 돈을 한 번 더 보게 됩니다.","02-record-entry-light.png", y=257))
hl_items='<div class="hl" style="left:27px;top:85px;width:570px;height:155px"></div>'
S.append(screen("p005-2","항목은<br>내가 정합니다.","이번 달 계획에 적은 항목이 그대로 기록 칸이 됩니다.","02-record-entry-light.png", left=140, width=800, y=533, extra=hl_items))
hl_budget='<div class="hl" style="left:26px;top:245px;width:372px;height:54px"></div>'
S.append(screen("p005-3","적는 건 나,<br>계산은 앱이.","적을 때마다 그 항목의 남은 예산을 알려 줍니다.","02-record-entry-light.png", left=140, width=800, y=533, extra=hl_budget))
S.append(screen("p005-4","앱을 열지 않고,<br>바탕화면에서 바로 적습니다.","홈 화면 위젯에 이번 달 달력과 '+ 기록' 버튼이 있습니다.","widget-from-store.png", left=160, top=560, width=760, height=701))
S.append(get("p005-5"))

# 006 · 안심
S.append(f'''
<!-- 006 · 안심 -->
<section class="slide" id="p006-1">
  {LABEL}
  <div class="center">
    <div class="tag">핸드머니</div>
    <div class="big" style="margin-top:40px">은행도, 카드도<br>연결하지 않습니다.</div>
    <div class="lead" style="margin-top:56px">기록은 내가 직접 적으니까요.</div>
  </div>
</section>''')
S.append(rows("p006-2","그래서 이런 정보는<br>받지 않습니다.",[("계좌번호",""),("카드번호",""),("실명","")]))
S.append(rows("p006-3","적은 기록은<br>이렇게 지킵니다.",[("암호화","이메일 · 닉네임"),("이메일 인증","처음 보는 기기에서"),("서버 저장","휴대폰을 바꿔도 그대로"),("백업 파일","설정에서 받기")]))
duo=(frame("01-record-light.png", left=120, width=400, height=830) + frame("01-record-dark.png", left=560, width=400, height=830))
S.append(f'''
<section class="slide" id="p006-4">
  {LABEL}
  {head("화면도<br>내 취향대로.","라이트와 다크, 설정에서 고릅니다.")}
  {duo}
</section>''')
S.append(get("p006-5"))

html=('<!doctype html>\n<html lang="ko"><head><meta charset="utf-8">\n<title>brancher — posts 004–006 · 핸드머니</title>\n<style>'
      + CSS + '</style></head><body>\n' + '\n'.join(S) + '\n</body></html>\n')
open(f'{P}/slides.html','w',encoding='utf-8').write(html)
