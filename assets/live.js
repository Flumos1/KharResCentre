/* Живі картини: рух на WebGL і canvas. Без бібліотек. Кнопка «Зупинити рух» вимикає все. */
(() => {
  const D = document, H = D.documentElement, $ = (s, r = D) => [...r.querySelectorAll(s)];
  const base = D.currentScript.src.replace(/live\.js.*$/, "");
  const pref = matchMedia("(prefers-reduced-motion:reduce)");
  let saved = null; try { saved = localStorage.getItem("krc-motion"); } catch (e) {}
  let still = saved ? saved === "off" : pref.matches;
  const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v)), ease = x => x < .5 ? 4 * x ** 3 : 1 - (-2 * x + 2) ** 3 / 2, out = x => 1 - (1 - x) ** 3;
  const jobs = []; // {el, tick(t), on}
  const io = new IntersectionObserver(es => es.forEach(e => { const j = jobs.find(j => j.el === e.target); if (j) j.on = e.isIntersecting; }), { rootMargin: "80px" });
  const job = (el, tick) => { jobs.push({ el, tick, on: false }); io.observe(el); };
  let clock = 0, last = 0;
  const loop = n => { requestAnimationFrame(loop); const dt = Math.min(50, n - last); last = n; if (still || D.hidden) return; clock += dt / 1000; for (const j of jobs) if (j.on) j.tick(clock, dt / 1000); };
  requestAnimationFrame(loop);
  const load = u => new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = no; i.src = u; });

  /* ---------- WebGL ---------- */
  const FS = `precision highp float;varying vec2 v;uniform sampler2D A,B,C;uniform float t,p,ia,ca,mode,hit;uniform vec2 m,px;uniform float W[14];
float h(float n){return fract(sin(n*127.1)*43758.5453);}float h2(vec2 q){return fract(sin(dot(q,vec2(127.1,311.7)))*43758.5453);}
float ns(vec2 q){vec2 i=floor(q),f=fract(q);f=f*f*(3.-2.*f);return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),f.x),f.y);}
vec2 cover(vec2 u,float z){vec2 s=ca>ia?vec2(1.,ia/ca):vec2(ca/ia,1.);return (u-.5)*s*z+.5;}
float lum(vec2 u){return dot(texture2D(A,u).rgb,vec3(.3,.6,.1));}
float wave(vec2 u){vec2 q=u*vec2(ca,1.);float d=distance(q,m*vec2(ca,1.));return sin(q.x*5.+t*1.7+q.y*3.)*.5+sin(q.x*9.-t*1.3+q.y*7.)*.25+sin(q.y*11.+t*2.1)*.18+hit*.55*exp(-d*d*10.)*cos(d*15.-t*6.);}
void main(){vec2 s=vec2(v.x,1.-v.y);vec3 c;
if(mode<.5){float e=.004,w=wave(s),dx=(wave(s+vec2(e,0.))-w)/e,dy=(wave(s+vec2(0.,e))-w)/e;vec2 u=cover(s,.93)+vec2(dx,dy)*.0016;
 float r=floor(u.y*230.),f=p+(h(r)-.5)*.13+.02*sin(s.y*14.+t*2.);float on=step(f,s.x);c=mix(texture2D(B,u).rgb,texture2D(A,u).rgb,on);
 float b=smoothstep(.045,0.,abs(s.x-f))*step(.001,p)*step(p,.999);vec3 th=h(r+3.)<.33?vec3(1.,.78,.25):h(r+3.)<.66?vec3(.95,.27,.46):vec3(.35,.68,.9);c=mix(c,th,b*step(.25,fract(u.y*230.))*.85);c*=1.+.05*clamp(dx*.9-dy*.6,-5.,6.);}
else if(mode<1.5){vec2 u=cover(s,.92);float k=smoothstep(.72,.25,s.y);vec2 fl=vec2(ns(u*4.+vec2(t*.22,0.))-.5,ns(u*4.+vec2(9.,t*.18))-.5);vec2 g=vec2(ns(u*11.+vec2(t*.9,3.))-.5,0.);
 u+=fl*.075*k+g*.018*(1.-k);float q=ns(s*7.)*.3+h(floor(s.x*90.))*.12;float on=step(p*1.45-.02,s.x*.6+s.y*.4+q);c=mix(texture2D(B,u).rgb,texture2D(A,u).rgb,on);
 float e=abs(p*1.45-.02-(s.x*.6+s.y*.4+q));c+=smoothstep(.035,0.,e)*vec3(.5,.55,.75);c*=1.+.16*k*(ns(s*3.-vec2(t*.3,0.))-.4);
 for(int i=0;i<14;i++){float n=float(i);vec2 q2=vec2(h(n+1.)+.06*sin(t*.5+n*2.),.62+.33*h(n+7.)+.05*sin(t*.7+n));float d=distance(s*vec2(ca,1.),q2*vec2(ca,1.));c+=vec3(1.,.86,.4)*.0009/(d*d+.00025)*.35*(.5+.5*sin(t*2.+n*1.7));}}
else if(mode<2.5){vec2 u=cover(s,.86);if(ca>ia)u.y-=.5*(1.-.86*ia/ca)-.03;float d=texture2D(C,u).r;vec2 k=(m-.5);for(int i=0;i<3;i++){d=texture2D(C,u-k*(d-.45)*.11).r;}u-=k*(d-.45)*.11;float f=p*1.2-.1+(h(floor(s.x*150.))-.5)*.16;float on=step(f,s.y);c=mix(texture2D(B,u).rgb*1.08,texture2D(A,u).rgb,on);c+=smoothstep(.03,0.,abs(f-s.y))*vec3(.9,.65,.3)*.7;c*=1.+.25*(1.-smoothstep(0.,.6,distance(s,m)));}
else if(mode<3.5){vec2 u=cover(s,.84),e=px*1.5;float a=lum(u+vec2(e.x,0.))-lum(u-vec2(e.x,0.)),b=lum(u+vec2(0.,e.y))-lum(u-vec2(0.,e.y));vec3 n=normalize(vec3(-a*3.2,-b*3.2,1.));vec3 L=vec3((m-s)*vec2(ca,1.),.17);float d=length(L);L/=d;
 float di=max(dot(n,L),0.),sp=pow(max(dot(n,normalize(L+vec3(0.,0.,1.))),0.),26.);vec3 x=texture2D(A,u).rgb;c=x*.2+x*di*1.75*smoothstep(.95,.08,d)+vec3(1.,.8,.42)*sp*lum(u)*1.7*smoothstep(.75,.05,d);}
else{vec2 u=cover(s,.93-.05*sin(t*.12))+(m-.5)*vec2(.02,.012);c=texture2D(A,u).rgb;float lit=0.;
 for(int i=0;i<14;i++){float n=float(i);float tp=step(n,7.5);float X;if(i==0||i==8)X=.090;else if(i==1||i==9)X=.175;else if(i==2||i==10)X=.395;else if(i==3)X=.4885;else if(i==4||i==11)X=.5795;else if(i==5||i==12)X=.7035;else if(i==6)X=.8015;else if(i==7)X=.883;else X=.488;
  float Y=tp>.5?.255:.635;float wd=tp>.5?.0385:.0405,hh=tp>.5?(i==3?.29:.225):.185;if(i==13){Y=.64;wd=.043;hh=.085;}
  vec2 q=(u-vec2(X,Y))/vec2(wd,hh);float in_=smoothstep(0.,.04,q.x)*smoothstep(1.,.96,q.x)*smoothstep(0.,.03,q.y)*smoothstep(1.,.97,q.y);float w=W[i];c=mix(c,mix(c*vec3(.13,.12,.2),c*vec3(1.25,1.02,.68)+vec3(.1,.055,0.),w),in_);
  vec2 g=(u-vec2(X+wd*.5,Y+hh*.6))*vec2(ia,1.);c+=vec3(1.,.62,.25)*w*.05*exp(-dot(g,g)*70.);}
 for(int l=0;l<4;l++){float k=float(l),z=9.+k*7.;vec2 q=vec2(s.x*ca,s.y)*z;q.y-=t*(1.5+k*.55);q.x+=sin(t*.5+k+q.y*.35)*.6;vec2 i=floor(q),f=fract(q)-.5;float r=h2(i+k*17.);vec2 o=vec2(r-.5,h2(i+9.+k)-.5)*.6;c+=step(.45,r)*smoothstep(.15-.014*k,.02,length(f-o))*(.95-.16*k)*vec3(.92,.95,1.);}}
gl_FragColor=vec4(c,1.);}`;
  async function gl(host, mode, urls) {
    const cv = D.createElement("canvas"); cv.className = "glc"; cv.setAttribute("aria-hidden", "true");
    const g = cv.getContext("webgl", { antialias: false, alpha: false }); if (!g) return null;
    const ims = await Promise.all(urls.map(load));
    const sh = (k, s) => { const o = g.createShader(k); g.shaderSource(o, s); g.compileShader(o); if (!g.getShaderParameter(o, g.COMPILE_STATUS)) throw Error(g.getShaderInfoLog(o)); return o; };
    const P = g.createProgram(); g.attachShader(P, sh(g.VERTEX_SHADER, "attribute vec2 a;varying vec2 v;void main(){v=a*.5+.5;gl_Position=vec4(a,0,1);}")); g.attachShader(P, sh(g.FRAGMENT_SHADER, FS)); g.linkProgram(P); g.useProgram(P);
    g.bindBuffer(g.ARRAY_BUFFER, g.createBuffer()); g.bufferData(g.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), g.STATIC_DRAW); g.enableVertexAttribArray(0); g.bindAttribLocation(P, 0, "a"); const la = g.getAttribLocation(P, "a"); g.enableVertexAttribArray(la); g.vertexAttribPointer(la, 2, g.FLOAT, false, 0, 0);
    ims.forEach((im, i) => { g.activeTexture(g.TEXTURE0 + i); g.bindTexture(g.TEXTURE_2D, g.createTexture()); for (const [k, x] of [[g.TEXTURE_WRAP_S, g.CLAMP_TO_EDGE], [g.TEXTURE_WRAP_T, g.CLAMP_TO_EDGE], [g.TEXTURE_MIN_FILTER, g.LINEAR]]) g.texParameteri(g.TEXTURE_2D, k, x); g.texImage2D(g.TEXTURE_2D, 0, g.RGB, g.RGB, g.UNSIGNED_BYTE, im); g.uniform1i(g.getUniformLocation(P, "ABC"[i]), i); });
    const U = n => g.getUniformLocation(P, n), L = { t: U("t"), p: U("p"), ca: U("ca"), m: U("m"), hit: U("hit"), W: U("W") };
    g.uniform1f(U("mode"), mode); g.uniform1f(U("ia"), ims[0].naturalWidth / ims[0].naturalHeight); g.uniform2f(U("px"), 1 / ims[0].naturalWidth, 1 / ims[0].naturalHeight);
    const size = () => { const r = Math.min(devicePixelRatio || 1, 1.5), w = host.clientWidth, h = host.clientHeight; if (!w || !h) return; cv.width = w * r; cv.height = h * r; g.viewport(0, 0, cv.width, cv.height); g.uniform1f(L.ca, w / h); };
    host.append(cv); size(); new ResizeObserver(() => { size(); draw(S.t); }).observe(host); host.classList.add("live");
    const S = { t: 0, p: 0, m: [.5, .5], hit: 0, W: new Float32Array(14).fill(1) };
    const draw = t => { S.t = t; g.uniform1f(L.t, t); g.uniform1f(L.p, S.p); g.uniform2f(L.m, S.m[0], S.m[1]); g.uniform1f(L.hit, S.hit); if (mode === 4) g.uniform1fv(L.W, S.W); g.drawArrays(g.TRIANGLES, 0, 3); };
    // вказівник або власний рух
    let tx = .5, ty = .5, free = 1; host.addEventListener("pointermove", e => { const r = host.getBoundingClientRect(); tx = (e.clientX - r.left) / r.width; ty = (e.clientY - r.top) / r.height; free = 0; S.hit = Math.min(1, S.hit + .12); }); host.addEventListener("pointerleave", () => free = 1);
    S.move = (t, dt, kx = .38, ky = .3, sp = .55) => { if (free) { tx = .5 + kx * Math.sin(t * sp * 1.7); ty = .5 + ky * Math.sin(t * sp * 1.1 + 1); } const k = 1 - Math.exp(-dt * 5); S.m[0] += (tx - S.m[0]) * k; S.m[1] += (ty - S.m[1]) * k; S.hit = Math.max(free && mode === 0 ? .35 : 0, S.hit - dt * .5); };
    S.draw = draw; return S;
  }
  // цикл відновлення: 1 = пошкоджено, 0 = ціле
  const cyc = (t, a = 5, b = 3, c = 3, d = .8) => { const T = a + b + c + d; t %= T; return t < d ? 1 : t < d + a ? 1 - ease((t - d) / a) : t < d + a + b ? 0 : ease((t - d - a - b) / c); };

  /* ---------- перший екран ---------- */
  const hero = D.querySelector(".ba-hero");
  if (hero) gl(hero, 0, [base + "ba/carpet-after.webp", base + "ba/carpet-before.webp"]).then(S => {
    if (!S) return; const inp = hero.querySelector("input"), ck = hero.querySelector(".clock"), hm = ck.querySelector(".hm"), hh = ck.querySelector(".hh"); let hold = -99, t0 = null;
    const put = p => { S.p = p; hero.style.setProperty("--p", p * 100 + "%"); const a = p * 1440; hm.setAttribute("transform", `rotate(${a} 50 50)`); hh.setAttribute("transform", `rotate(${a / 12 + 300} 50 50)`); };
    S.p = .5; put(.5); S.draw(0); inp.value = 50;
    inp.addEventListener("input", () => { hold = clock; put(inp.value / 100); if (still) S.draw(S.t); });
    job(hero, (t, dt) => { t0 ??= t; S.move(t, dt); if (t - hold > 5) { const g = .04 + .92 * cyc(t - t0, 5.5, 2.2, 3.6, .3); put(S.p + (g - S.p) * Math.min(1, dt * 4)); inp.value = S.p * 100; } S.draw(t); });
    D.addEventListener("krc-still", () => { put(.5); S.draw(S.t); });
  }).catch(e => console.warn(e));

  /* ---------- живі картини ---------- */
  const scene = (sel, mode, u, f, init) => $(sel).forEach(el => { const go = new IntersectionObserver((e, o) => { if (!e[0].isIntersecting) return; o.disconnect(); gl(el, mode, u.map(x => base + x + ".webp")).then(S => { if (!S) return; init && init(S); S.draw(0); job(el, (t, dt) => { f(S, t, dt); S.draw(t); }); }).catch(e => console.warn(e)); }, { rootMargin: "400px" }); go.observe(el); });
  scene(".lv-land", 1, ["ba/krasovskyi-after", "ba/krasovskyi-before"], (S, t) => { S.p = cyc(t + 1, 4, 5, 2.5, .8); });
  scene(".lv-angel", 2, ["ba/tobias-after", "ba/tobias-before", "live/angel-depth"], (S, t, dt) => { S.move(t, dt, .5, .35, .5); S.p = cyc(t + 4, 4.5, 5, 2.5, .8); });
  scene(".lv-gold", 3, ["photo/17618-003"], (S, t, dt) => S.move(t, dt, .3, .4, .75), S => S.m = [.4, .35]);
  scene(".facade", 4, ["img/facade-night"], (S, t, dt) => { S.move(t, dt, .5, .5, .2); const c = t % 16; for (let i = 0; i < 14; i++) { const o = .6 + ((i * 5) % 14) * .42, on = c > o && c < 13 + ((i * 3) % 14) * .16; S.W[i] += ((on ? (c - o < .5 ? Math.random() : 1) : 0) - S.W[i]) * Math.min(1, dt * 9); } });

  /* ---------- 52 уламки ---------- */
  $(".lv-shards").forEach(async el => {
    const [im, F] = await Promise.all([load(base + "live/megrel.webp"), fetch(base + "live/shards.json").then(r => r.json())]);
    const cv = D.createElement("canvas"), c = cv.getContext("2d"), n = el.querySelector("b"); cv.className = "glc"; cv.setAttribute("aria-hidden", "true"); el.prepend(cv); el.classList.add("live");
    const r = i => { const x = Math.sin(i * 91.7 + 3) * 43758.5; return x - Math.floor(x); };
    const N = F.map((f, i) => ({ c: f[0] === undefined ? 0 : [f[0], f[1]], q: f.slice(2), a: r(i) * 6.28, d: .55 + r(i + 60) * .75, s: (r(i + 120) - .5) * 9, o: 1 - f[1] / im.height }));
    let W, HH, k; const size = () => { const R = Math.min(devicePixelRatio || 1, 1.5); W = cv.width = el.clientWidth * R; HH = cv.height = el.clientHeight * R; k = Math.min(HH * .9 / im.height, W * .9 / im.width); draw(7); };
    const draw = t => {
      if (!W) return; const T = 11.5, u = t % T; c.clearRect(0, 0, W, HH); let ok = 0; const ox = W / 2 - im.width * k / 2, oy = HH * .035;
      for (const f of N) {
        let e; if (u < 8.6) { e = out(clamp((u - .8 - f.o * 2.4) / 1.5)); } else e = 1 - out(clamp((u - 8.6) / 1.6)) ;
        if (e > .985) ok++; const z = 1 - e, dx = Math.cos(f.a + t * .15 * z) * W * .52 * f.d * z, dy = Math.sin(f.a) * HH * .42 * f.d * z + z * z * HH * .12 + Math.sin(t * 1.4 + f.a) * 10 * z, sh = u > 8.1 && u < 8.6 ? (Math.random() - .5) * 7 : 0;
        const tx = W / 2 + (f.c[0] * k + ox - W / 2) * (1 - z * .3) + dx + sh, ty = (f.c[1] * k + oy) * (1 - z) + (HH * .5) * z + dy;
        c.save(); c.translate(tx, ty); c.rotate(f.s * z); c.scale(k * (1 - .15 * z), k * (1 - .15 * z)); c.beginPath(); f.q.forEach(([x, y], i) => i ? c.lineTo(x - f.c[0], y - f.c[1]) : c.moveTo(x - f.c[0], y - f.c[1])); c.closePath(); c.clip(); c.drawImage(im, -f.c[0], -f.c[1]);
        const gl_ = u > 4.7 && u < 5.8 ? Math.max(0, 1 - Math.abs((1 - f.o) - (u - 4.7) / 1.1) * 6) : 0; if (gl_ || (e > .9 && e < 1)) { c.globalCompositeOperation = "source-atop"; }
        c.restore();
      }
      if (u > 4.6 && u < 6.2) { const y = (u - 4.6) / 1.6 * HH * 1.3; c.save(); c.globalCompositeOperation = "source-atop"; const g = c.createLinearGradient(0, y - HH * .22, W * .3, y); g.addColorStop(0, "#fff0"); g.addColorStop(.5, "#ffe9a8b0"); g.addColorStop(1, "#fff0"); c.fillStyle = g; c.fillRect(0, 0, W, HH); c.restore(); }
      n.textContent = ok;
    };
    new ResizeObserver(size).observe(el); size(); let t0; job(el, t => { t0 ??= t; draw(t - t0); }); D.addEventListener("krc-still", () => draw(7)); if (still) draw(7);
  });

  /* ---------- рух на сторінці ---------- */
  const reveal = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { e.target.classList.add("in"); reveal.unobserve(e.target); } }), { threshold: .12 });
  $(".mat img,.news img,.art img,.cp,.pgrid img,.split .pic,.ph4>*,.th,.trio .ba,.trio .two,.rm,.facts,.sec>h2,.sec>div>h2,.plist li,.faces li,.exh li,.pubs li,.docs li,.val>div,.fl").forEach((e, i) => { e.classList.add("rv"); const s = [...e.parentElement.children].indexOf(e); e.style.setProperty("--i", s % 6); reveal.observe(e); });
  $("h1").forEach(h => { const w = h.textContent.trim().split(/\s+/); h.setAttribute("aria-label", w.join(" ")); h.textContent = ""; w.forEach((x, i) => { const o = D.createElement("span"), s = D.createElement("span"); o.className = "w"; o.setAttribute("aria-hidden", "true"); s.textContent = x; s.style.setProperty("--i", i); o.append(s); h.append(o, " "); }); });
  // повзунки «до і після» самі показують, що їх можна рухати
  $(".ba:not(.ba-hero)").forEach(b => { const i = b.querySelector("input"); let t0, stop = false; const kill = () => stop = true; i.addEventListener("pointerdown", kill); i.addEventListener("keydown", kill);
    job(b, t => { if (stop) return; t0 ??= t; const x = t - t0, v = x < 2.4 ? 100 - 88 * ease(x / 2.4) : x < 4 ? 12 + 38 * ease((x - 2.4) / 1.6) : 50 + 9 * Math.sin((x - 4) * .9); b.style.setProperty("--p", v + "%"); i.value = v; }); });
  // числа
  $(".facts b").forEach(b => { const s = b.textContent, n = +s.replace(/\D/g, ""); let t0; if (n < 2) return; job(b, t => { t0 ??= t; const k = clamp((t - t0) / 1.8); if (k > 1.01) return; const v = Math.round(n * out(k)); b.textContent = k === 1 ? s : String(v); }); });
  // квіти з килима: паралакс
  const fl = $(".fl"), sc = () => { const h = innerHeight; H.style.setProperty("--sc", scrollY / Math.max(1, H.scrollHeight - h)); if (!still) fl.forEach((f, i) => { const r = f.parentElement.getBoundingClientRect(); f.style.setProperty("--y", ((r.top + r.height / 2 - h / 2) * (i % 2 ? .16 : -.12)).toFixed(1) + "px"); }); };
  addEventListener("scroll", sc, { passive: true }); addEventListener("resize", sc); sc();

  /* ---------- кнопка ---------- */
  const paint = () => { H.classList.toggle("still", still); H.classList.toggle("anim", !still); $(".mo").forEach(b => { b.textContent = still ? b.dataset.on : b.dataset.off; }); if (still) D.dispatchEvent(new Event("krc-still")); };
  $(".mo").forEach(b => b.addEventListener("click", () => { still = !still; try { localStorage.setItem("krc-motion", still ? "off" : "on"); } catch (e) {} paint(); }));
  paint();
})();
