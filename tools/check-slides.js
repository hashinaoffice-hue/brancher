// 게시물 디자인 검수 — 잘림 · 여백 · 간격을 숫자로 잰다.
// usage: node tools/check-slides.js channels/instagram/posts/004-006-handmoney/slides.html
//
// 각 장(section.slide)마다:
//  1. 안전 여백  — 글자와 블록이 좌우 96px · 아래 96px 안에 있는가 (라벨 자리 = 96)
//  2. 화면 잘림  — 화면 틀(.phone · .hero) 안쪽 네 변을 따라 6px 안쪽 띠의 픽셀을 읽어,
//                  글자나 선이 틀에 걸려 잘렸는지 (띠가 한 색이어야 깨끗하게 자른 것)
//  3. 강조 테두리 — .hl 이 틀 안에 8px 이상 떨어져 있는가 (틀에 걸려 잘리지 않게)
//  4. 안쪽 여백  — 틀 테두리에서 처음 보이는 것까지 네 변 거리 (20px 이상, 차이 6px 이하)
//  5. 간격 표    — 라벨 → 제목 → 블록 → 아래 끝 간격을 출력 (장끼리 비교용)
// 문제가 있으면 종료 코드 1.
const { chromium } = require('playwright');
const path = require('path');

const PAD_MIN = 20, PAD_SPREAD = 6;
const SAFE = 96, W = 1080, H = 1350, HL_INSET = 8, EDGE_INSET = 3, EDGE_SKIP = 64;

(async () => {
  const html = path.resolve(process.argv[2]);
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: W, height: H } });
  await page.goto('file://' + html);
  await page.evaluate(() => document.fonts.ready);
  const ids = await page.$$eval('section.slide', els => els.map(e => e.id));
  let problems = 0;
  const rows = [], padRows = [];

  for (const id of ids) {
    const geo = await page.evaluate((id) => {
      const s = document.getElementById(id), o = s.getBoundingClientRect();
      const rel = r => ({ x: r.left - o.left, y: r.top - o.top, r: r.right - o.left, b: r.bottom - o.top });
      const textRects = el => {
        const out = [], walk = document.createTreeWalker(el, NodeFilter.SHOW_TEXT);
        while (walk.nextNode()) {
          const n = walk.currentNode; if (!n.textContent.trim()) continue;
          const rg = document.createRange(); rg.selectNodeContents(n);
          for (const r of rg.getClientRects()) if (r.width) out.push(rel(r));
        }
        return out;
      };
      const label = s.querySelector('.label'), head = s.querySelector('.head');
      const blocks = [...s.querySelectorAll('.phone, .hero, .quote, .rows, .center > *, .sign > svg')]
        .map(e => ({ cls: e.className.baseVal ?? e.className, ...rel(e.getBoundingClientRect()) }));
      const frames = [...s.querySelectorAll('.phone, .hero')].map(f => {
        const fr = rel(f.getBoundingClientRect());
        const hls = [...f.querySelectorAll('.hl')].map(h => rel(h.getBoundingClientRect()));
        return { ...fr, hls };
      });
      return {
        label: label ? textRects(label) : [],
        head: head ? textRects(head) : [],
        text: textRects(s),
        blocks, frames,
      };
    }, id);

    const issues = [];
    // 1. 안전 여백
    for (const t of geo.text) {
      if (t.x < SAFE - 1 || t.r > W - SAFE + 1 || t.b > H - SAFE + 1)
        issues.push(`글자가 여백 밖 (${t.x.toFixed(0)}–${t.r.toFixed(0)}, 아래 ${t.b.toFixed(0)})`);
    }
    for (const b of geo.blocks) {
      if (b.x < SAFE - 1 || b.r > W - SAFE + 1 || b.b > H - SAFE + 1)
        issues.push(`블록 ${b.cls} 여백 밖 (${b.x.toFixed(0)}–${b.r.toFixed(0)}, ${b.y.toFixed(0)}–${b.b.toFixed(0)})`);
    }
    // 3. 강조 테두리
    for (const f of geo.frames) for (const h of f.hls) {
      const ins = Math.min(h.x - f.x, h.y - f.y, f.r - h.r, f.b - h.b);
      if (ins < HL_INSET) issues.push(`강조 테두리가 틀에 붙음/잘림 (안쪽 ${ins.toFixed(0)}px)`);
      // 틀의 둥근 모서리(왼쪽 위 · 오른쪽 아래, 56px)에 테두리가 겹치면 잘려 보인다
      if ((h.x < f.x + 56 && h.y < f.y + 56) || (h.r > f.r - 56 && h.b > f.b - 56))
        issues.push('강조 테두리가 틀의 둥근 모서리에 겹침');
    }
    // 2. 화면 잘림 — 스크린샷 픽셀로
    if (geo.frames.length) {
      const b64 = (await page.locator('#' + id).screenshot()).toString('base64');
      const cuts = await page.evaluate(async ({ b64, frames, EDGE_INSET, EDGE_SKIP }) => {
        const img = new Image(); img.src = 'data:image/png;base64,' + b64; await img.decode();
        const c = document.createElement('canvas'); c.width = img.width; c.height = img.height;
        const g = c.getContext('2d'); g.drawImage(img, 0, 0);
        const D = g.getImageData(0, 0, c.width, c.height).data;
        const lum = (x, y) => { const i = (y * c.width + x) * 4; return 0.299 * D[i] + 0.587 * D[i + 1] + 0.114 * D[i + 2]; };
        const out = [], pads = [];
        for (const f of frames) {
          const x0 = Math.round(f.x), y0 = Math.round(f.y), x1 = Math.min(Math.round(f.r), img.width), y1 = Math.min(Math.round(f.b), img.height);
          const sides = {
            위: [...Array(x1 - x0 - 2 * EDGE_SKIP).keys()].map(i => [x0 + EDGE_SKIP + i, y0 + 3 + EDGE_INSET]),
            아래: [...Array(x1 - x0 - 2 * EDGE_SKIP).keys()].map(i => [x0 + EDGE_SKIP + i, y1 - 4 - EDGE_INSET]),
            왼쪽: [...Array(y1 - y0 - 2 * EDGE_SKIP).keys()].map(i => [x0 + 3 + EDGE_INSET, y0 + EDGE_SKIP + i]),
            오른쪽: [...Array(y1 - y0 - 2 * EDGE_SKIP).keys()].map(i => [x1 - 4 - EDGE_INSET, y0 + EDGE_SKIP + i]),
          };
          for (const [side, pts] of Object.entries(sides)) {
            const raw = pts.map(([x, y]) => lum(x, y));
            const med = [...raw].sort((a, b) => a - b)[raw.length >> 1];
            // 바탕과 다른 픽셀이 이어진 덩어리 = 틀 변을 가로지르는 글자 · 선 · 상자
            let runs = 0, inRun = false, off = 0;
            for (const l of raw) {
              const o = Math.abs(l - med) > 18;
              if (o) off++;
              if (o && !inRun) runs++;
              inRun = o;
            }
            if (runs) out.push(`${side} 변에 ${runs}곳 걸림 (${(off / raw.length * 100).toFixed(1)}%)`);
          }
          // 안쪽 여백: 틀 테두리 안쪽에서 시작해, 처음으로 무언가(글자 · 선 · 다른 색 면)가 나오는 데까지의 거리
          const B = 3, pad = {};
          const line = (side, d) => {
            const pts = [];
            if (side === '위' || side === '아래') {
              const y = side === '위' ? y0 + B + d : y1 - B - 1 - d;
              for (let x = x0 + EDGE_SKIP; x < x1 - EDGE_SKIP; x++) pts.push(lum(x, y));
            } else {
              const x = side === '왼쪽' ? x0 + B + d : x1 - B - 1 - d;
              for (let y = y0 + EDGE_SKIP; y < y1 - EDGE_SKIP; y++) pts.push(lum(x, y));
            }
            return pts;
          };
          for (const side of ['왼쪽', '위', '오른쪽', '아래']) {
            const base = line(side, 1).sort((a, b) => a - b);
            const med = base[base.length >> 1];
            let d = 1;
            while (d < 160 && line(side, d).every(l => Math.abs(l - med) <= 4)) d++;
            pad[side] = d;
          }
          pads.push(pad);
          // 둥근 모서리(왼쪽 위 · 오른쪽 아래, 반지름 56): 테두리 안쪽 호를 따라 읽는다
          const R = 56, r = R - 3 - EDGE_INSET - 1;
          for (const [name, cx, cy, a0] of [['왼쪽 위', x0 + R, y0 + R, Math.PI], ['오른쪽 아래', x1 - R, y1 - R, 0]]) {
            const raw = [];
            for (let i = 0; i <= 90; i++) {
              const a = a0 + (i / 90) * Math.PI / 2;
              const x = Math.round(cx + r * Math.cos(a)), y = Math.round(cy + r * Math.sin(a));
              if (x >= 0 && y >= 0 && x < img.width && y < img.height) raw.push(lum(x, y));
            }
            const med = [...raw].sort((a, b) => a - b)[raw.length >> 1];
            if (raw.some(l => Math.abs(l - med) > 18)) out.push(`${name} 둥근 모서리에 내용이 걸림`);
          }
        }
        return { out, pads };
      }, { b64, frames: geo.frames, EDGE_INSET, EDGE_SKIP });
      for (const c of cuts.out) issues.push('화면 잘림: ' + c);
      for (const p of cuts.pads) {
        const v = Object.values(p), lo = Math.min(...v), hi = Math.max(...v);
        padRows.push(`${id}  안쪽 여백  왼 ${p['왼쪽']} · 위 ${p['위']} · 오른 ${p['오른쪽']} · 아래 ${p['아래']}`);
        if (lo < PAD_MIN) issues.push(`안쪽 여백이 좁음 (${Object.entries(p).filter(([, n]) => n < PAD_MIN).map(([k, n]) => k + ' ' + n).join(', ')}px — ${PAD_MIN}px 이상)`);
        if (hi - lo > PAD_SPREAD) issues.push(`안쪽 여백이 들쭉날쭉 (${lo}–${hi}px, 차이 ${PAD_SPREAD}px 이하)`);
      }
    }
    // 4. 간격 표
    const bottom = a => a.length ? Math.max(...a.map(r => r.b)) : null;
    const top = a => a.length ? Math.min(...a.map(r => r.y)) : null;
    const lb = bottom(geo.label), ht = top(geo.head), hb = bottom(geo.head);
    const main = geo.blocks.filter(b => !/sign/.test(b.cls));
    const bt = top(main), bb = bottom(main);
    const f = n => n == null ? '–' : String(Math.round(n));
    rows.push([id, f(lb != null && ht != null ? ht - lb : null), f(hb != null && bt != null ? bt - hb : null),
      main.length ? `${f(bt)}–${f(bb)}` : '–', f(bb != null ? H - bb : null), issues.length ? '✗' : '✓']);
    if (issues.length) { problems += issues.length; for (const i of issues) console.log(`${id}: ${i}`); }
  }
  console.log('\n장       라벨→제목  제목→블록  블록(위–아래)  아래여백  검수');
  for (const r of rows) console.log(r[0].padEnd(9) + r[1].padStart(9) + r[2].padStart(11) + r[3].padStart(15) + r[4].padStart(10) + '   ' + r[5]);
  console.log('\n' + padRows.join('\n'));
  console.log(problems ? `\n문제 ${problems}건` : '\n문제 없음');
  await browser.close();
  process.exit(problems ? 1 : 0);
})();
