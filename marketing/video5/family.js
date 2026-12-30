// Animated cartoon family on a couch (pure SVG, deterministic: update(lt) draws the pose at local time lt seconds).
// Phases: 0-0.7 tense (staring at the phone) -> 0.7-1.35 shock -> 1.35+ cheering (arms up, bouncing, shouting).
(function () {
  const NS = 'http://www.w3.org/2000/svg';
  const el = (n, a = {}, p) => { const e = document.createElementNS(NS, n); for (const k in a) e.setAttribute(k, a[k]); if (p) p.appendChild(e); return e; };
  const clamp = x => Math.min(1, Math.max(0, x));
  const prog = (t, a, b) => clamp((t - a) / (b - a));
  const ease = x => x * x * (3 - 2 * x);
  const mix = (a, b, k) => a + (b - a) * k;

  const CHARS = [
    { id: 'mum',  x: 205, s: .95, ph: 0.0, skin: '#e8b98a', shirt: '#7c3aed', kind: 'mum',  accent: '#d6336c', word: 'الله!' },
    { id: 'girl', x: 415, s: .82, ph: 1.7, skin: '#f0c9a0', shirt: '#f59e0b', kind: 'girl', accent: '#5b3a1e', word: 'فزنا!' },
    { id: 'dad',  x: 655, s: 1.0, ph: 3.1, skin: '#d9a066', shirt: '#2563eb', kind: 'dad',  accent: '#1b1b1b', word: 'يا سلام!', phone: true },
    { id: 'boy',  x: 880, s: .84, ph: 4.6, skin: '#e0ac69', shirt: '#ef4444', kind: 'boy',  accent: '#3b2412', word: 'هييه!' },
  ];

  window.buildFamily = function (host) {
    const svg = el('svg', { viewBox: '0 0 1080 760', width: 1080, height: 760 });
    host.appendChild(svg);
    const defs = el('defs', {}, svg);
    const clip = el('clipPath', { id: 'scr' }, defs); el('rect', { x: -34, y: -62, width: 68, height: 124, rx: 10 }, clip);

    // soft floor shadow + couch back
    el('ellipse', { cx: 540, cy: 700, rx: 480, ry: 36, fill: 'rgba(0,0,0,.45)' }, svg);
    el('rect', { x: 60, y: 330, width: 960, height: 250, rx: 60, fill: '#6e1b1b' }, svg);

    const refs = {};
    CHARS.forEach(c => {
      const root = el('g', {}, svg); refs[c.id] = { c, root };
      const body = el('g', {}, root); refs[c.id].body = body;
      // torso
      el('rect', { x: -78, y: -215, width: 156, height: 230, rx: 52, fill: c.shirt }, body);
      // arms (hang down from shoulders; rotated by update)
      const mkArm = side => {
        const g = el('g', { }, body); g.setAttribute('data-side', side);
        el('line', { x1: 0, y1: 0, x2: 0, y2: 112, stroke: c.shirt, 'stroke-width': 40, 'stroke-linecap': 'round' }, g);
        el('circle', { cx: 0, cy: 124, r: 22, fill: c.skin }, g);
        return g;
      };
      refs[c.id].armL = mkArm('L'); refs[c.id].armR = mkArm('R');
      if (c.phone) {
        const ph = el('g', { transform: 'translate(0,150) rotate(8)' }, refs[c.id].armR);
        el('rect', { x: -40, y: -68, width: 80, height: 136, rx: 14, fill: '#111', stroke: '#ff3b3b', 'stroke-width': 3 }, ph);
        const im = el('image', { href: '../assets/board.png', x: -34, y: -62, width: 68, height: 124, preserveAspectRatio: 'xMidYMin slice', 'clip-path': 'url(#scr)' }, ph);
        el('rect', { x: -34, y: -62, width: 68, height: 124, rx: 10, fill: 'none', stroke: 'rgba(255,255,255,.25)' }, ph);
      }
      // head group
      const head = el('g', { transform: 'translate(0,-272)' }, body); refs[c.id].head = head;
      if (c.kind === 'mum') {
        el('path', { d: 'M -90 12 Q -92 -102 0 -102 Q 92 -102 90 12 Q 94 78 44 108 L -44 108 Q -94 78 -90 12 Z', fill: c.accent }, head);
      }
      if (c.kind === 'girl') { el('circle', { cx: -86, cy: -6, r: 24, fill: c.accent }, head); el('circle', { cx: 86, cy: -6, r: 24, fill: c.accent }, head); }
      el('circle', { cx: 0, cy: 0, r: 72, fill: c.skin }, head);
      if (c.kind === 'mum') el('path', { d: 'M -72 -26 Q 0 -86 72 -26 Q 52 -66 0 -70 Q -52 -66 -72 -26 Z', fill: c.accent }, head);
      if (c.kind === 'dad') el('path', { d: 'M -74 -18 Q -78 -92 0 -92 Q 78 -92 74 -18 Q 42 -56 0 -56 Q -42 -56 -74 -18 Z', fill: c.accent }, head);
      if (c.kind === 'boy' || c.kind === 'girl') el('path', { d: 'M -72 -16 Q -78 -88 0 -88 Q 78 -88 72 -16 Q 40 -52 0 -52 Q -40 -52 -72 -16 Z', fill: c.accent }, head);
      // cheeks
      const ch1 = el('circle', { cx: -46, cy: 16, r: 13, fill: '#ff6b81', opacity: 0 }, head);
      const ch2 = el('circle', { cx: 46, cy: 16, r: 13, fill: '#ff6b81', opacity: 0 }, head);
      // face
      const eyeL = el('g', {}, head), eyeR = el('g', {}, head);
      const mk = (g, x) => ({
        w: el('circle', { cx: x, cy: -6, r: 13, fill: '#fff' }, g),
        p: el('circle', { cx: x, cy: -6, r: 6, fill: '#1a1a1a' }, g),
        h: el('path', { d: '', stroke: '#1a1a1a', 'stroke-width': 6, fill: 'none', 'stroke-linecap': 'round' }, g),
      });
      const eL = mk(eyeL, -27), eR = mk(eyeR, 27);
      const browL = el('path', { d: '', stroke: '#2a1a10', 'stroke-width': 7, fill: 'none', 'stroke-linecap': 'round' }, head);
      const browR = el('path', { d: '', stroke: '#2a1a10', 'stroke-width': 7, fill: 'none', 'stroke-linecap': 'round' }, head);
      if (c.kind === 'dad') el('path', { d: 'M -28 22 Q -14 10 0 19 Q 14 10 28 22 Q 14 29 0 24 Q -14 29 -28 22 Z', fill: '#1b1b1b' }, head);
      const mouth = el('path', { d: '', fill: '#3a0008', stroke: '#2a0006', 'stroke-width': 4, 'stroke-linejoin': 'round' }, head);
      const tongue = el('ellipse', { cx: 0, cy: 44, rx: 14, ry: 8, fill: '#ff7a8a', opacity: 0 }, head);
      Object.assign(refs[c.id], { eL, eR, browL, browR, mouth, tongue, ch1, ch2 });
      // shout word
      const word = el('text', { x: 0, y: 0, 'text-anchor': 'middle', 'font-family': 'Cairo, sans-serif', 'font-weight': 900, 'font-size': 60, fill: '#ffcf3d', stroke: '#1a0000', 'stroke-width': 9, 'paint-order': 'stroke fill', opacity: 0 }, root);
      word.textContent = c.word; refs[c.id].word = word;
    });
    // couch front (hides lower bodies -> they look seated) + arm rests
    el('rect', { x: 40, y: 500, width: 1000, height: 170, rx: 44, fill: '#8f2626' }, svg);
    el('rect', { x: 30, y: 400, width: 90, height: 270, rx: 44, fill: '#7a2020' }, svg);
    el('rect', { x: 960, y: 400, width: 90, height: 270, rx: 44, fill: '#7a2020' }, svg);
    [360, 700].forEach(x => el('line', { x1: x, y1: 520, x2: x, y2: 640, stroke: 'rgba(0,0,0,.25)', 'stroke-width': 4 }, svg));

    window.__fam = refs;
    return refs;
  };

  window.updateFamily = function (lt) {
    const R = window.__fam; if (!R) return;
    const shockK = ease(prog(lt, .65, .85));
    const cheerK = ease(prog(lt, 1.3, 1.6));
    const mode = lt < .7 ? 'tense' : lt < 1.35 ? 'shock' : 'cheer';
    Object.values(R).forEach(r => {
      const c = r.c, ph = c.ph;
      // body motion
      let y = 0, rot = 0;
      if (mode === 'shock') { y = -12 * Math.sin(Math.PI * prog(lt, .65, 1.35)); rot = -5 * shockK * (c.x < 540 ? -1 : 1) * (1 - prog(lt, 1.1, 1.35)); }
      if (mode === 'cheer') { y = -Math.abs(Math.sin((lt - 1.35) * 8 + ph)) * 36 * cheerK; rot = Math.sin(lt * 7 + ph) * 4; }
      r.body.setAttribute('transform', `translate(${c.x},${520 + y}) scale(${c.s}) rotate(${rot})`);
      // arms
      const rest = 12 + Math.sin(lt * 3 + ph) * 2;
      const ang = mix(mix(rest, 42, shockK), 152 + Math.sin(lt * 12 + ph) * 16, cheerK);
      r.armL.setAttribute('transform', `translate(-64,-185) rotate(${ang})`);
      r.armR.setAttribute('transform', `translate(64,-185) rotate(${-ang})`);
      // face
      const set = (e, d) => e.setAttribute('d', d);
      const blink = (Math.sin(lt * 1.9 + ph * 3) > .985);
      if (mode === 'tense') {
        r.eL.w.setAttribute('r', blink ? 2 : 13); r.eR.w.setAttribute('r', blink ? 2 : 13);
        r.eL.p.setAttribute('r', blink ? 0 : 6); r.eR.p.setAttribute('r', blink ? 0 : 6);
        r.eL.p.setAttribute('cx', -23); r.eR.p.setAttribute('cx', 31); r.eL.p.setAttribute('cy', -2); r.eR.p.setAttribute('cy', -2);
        set(r.eL.h, ''); set(r.eR.h, '');
        set(r.browL, 'M -42 -30 L -14 -24'); set(r.browR, 'M 42 -30 L 14 -24');
        set(r.mouth, 'M -16 34 Q 0 30 16 34 Q 0 38 -16 34 Z'); r.tongue.setAttribute('opacity', 0);
        r.ch1.setAttribute('opacity', 0); r.ch2.setAttribute('opacity', 0);
      } else if (mode === 'shock') {
        r.eL.w.setAttribute('r', 19); r.eR.w.setAttribute('r', 19); r.eL.p.setAttribute('r', 4); r.eR.p.setAttribute('r', 4);
        r.eL.p.setAttribute('cx', -27); r.eR.p.setAttribute('cx', 27); r.eL.p.setAttribute('cy', -6); r.eR.p.setAttribute('cy', -6);
        set(r.eL.h, ''); set(r.eR.h, '');
        set(r.browL, 'M -44 -44 Q -28 -56 -12 -44'); set(r.browR, 'M 44 -44 Q 28 -56 12 -44');
        set(r.mouth, 'M -13 26 Q 0 8 13 26 Q 18 56 0 58 Q -18 56 -13 26 Z'); r.tongue.setAttribute('opacity', 0);
        r.ch1.setAttribute('opacity', 0); r.ch2.setAttribute('opacity', 0);
      } else {
        r.eL.w.setAttribute('r', 0); r.eR.w.setAttribute('r', 0); r.eL.p.setAttribute('r', 0); r.eR.p.setAttribute('r', 0);
        set(r.eL.h, 'M -42 0 Q -27 -22 -12 0'); set(r.eR.h, 'M 12 0 Q 27 -22 42 0');
        set(r.browL, 'M -44 -34 Q -28 -46 -12 -36'); set(r.browR, 'M 44 -34 Q 28 -46 12 -36');
        const open = 34 + 26 * (0.5 + 0.5 * Math.sin(lt * 22 + ph * 5));
        set(r.mouth, `M -32 20 Q 0 ${20 + open * 1.9} 32 20 Q 0 12 -32 20 Z`);
        r.tongue.setAttribute('cy', 20 + open * .72); r.tongue.setAttribute('opacity', 1);
        r.ch1.setAttribute('opacity', .55); r.ch2.setAttribute('opacity', .55);
      }
      // shout word pops
      const wt = 1.45 + ph * .09;
      const wk = prog(lt, wt, wt + .28);
      const fade = 1 - prog(lt, wt + 1.7, wt + 2.2);
      r.word.setAttribute('opacity', wk * fade);
      const sc = 0.4 + 0.6 * (1 + 2.7 * Math.pow(wk - 1, 3) + 1.7 * Math.pow(wk - 1, 2));
      r.word.setAttribute('transform', `translate(${c.x},${520 + y - 330 * c.s - 40}) scale(${wk > 0 ? sc : 0}) rotate(${Math.sin(lt * 6 + ph) * 5})`);
    });
  };
})();
