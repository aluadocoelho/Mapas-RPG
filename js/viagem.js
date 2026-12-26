/* A viagem de um globo a outro. Três peças:
   M.Berco: um trabalhador à parte que faz nascer o próximo globo enquanto a pessoa olha o de agora, e guarda os últimos visitados.
   M.Viagem: o que se vê entre a saída e a chegada, um desenho para cada cenário. Ele nunca para: se o outro lado demora, a travessia continua viva.
   M.miniGlobo: o retrato pequeno de um planeta, para a carta dos planos. */
(function (M) {
  'use strict';
  const dedo = matchMedia('(pointer:coarse)').matches, calmo = matchMedia('(prefers-reduced-motion:reduce)').matches, lim = M.lim;

  // tudo o que faz um globo ser ele mesmo, pronto para mandar ao trabalhador
  M.parto = d => { const p = M.planoDe(d.cenario, d.plano); return { t: 'nasce', sem: d.sem, cen: d.cenario, pl: d.planeta, pn: M.planoTexto(p), pc: d.cenario, k: [d.cenario, d.sem, p ? p.id : '', JSON.stringify(d.planeta || null)].join('|') }; };

  M.Berco = function (url, soltaTex) {
    const casa = new Map(), minis = new Map(), CABE = dedo ? 3 : 6, vagas = Array.from({ length: !dedo && (navigator.hardwareConcurrency || 4) >= 8 ? 2 : 1 }, () => ({ w: null, agora: null, dorme: 0 })); let fila = []; const eu = { minis };
    const larga = b => { for (const q of b.l) if (q.tex) soltaTex(q.tex); else if (q.im && q.im.close) q.im.close(); b.l = []; };
    const poe = (k, b) => { const a = casa.get(k); if (a && a !== b) larga(a); casa.delete(k); casa.set(k, b); while (casa.size > CABE) { const [v, q] = casa.entries().next().value; larga(q); casa.delete(v); } };
    const fala = (w, m, passo) => new Promise((ok, no) => { w.onmessage = e => e.data.passo !== undefined ? passo && passo(e.data.passo, e.data.txt) : e.data.erro ? no(new Error(e.data.erro)) : ok(e.data.ok); w.onerror = e => no(new Error(e.message || 'o trabalhador parou')); w.postMessage(m); });
    // retrato: só interessa a figura pequena, o planeta em si não fica na memória
    async function cria(v, o) {
      clearTimeout(v.dorme); if (!v.w) v.w = new Worker(url); const w = v.w, vivo = () => v.w === w && v.agora === o, ja = await M.mundos.pega(o.p), D = ja || await fala(w, o.p, (a, b) => { o.anda = a; o.txt = b; for (const f of o.ouve) f(a, b); }); if (ja) await fala(w, { t: 'usa', d: ja, pn: o.p.pn, pc: o.p.pc }); o.anda = 1; D.nomesPais = D.paises || []; const b = { D, l: [] }; if (!o.retrato) poe(o.p.k, b); o.ok(b);
      const cabe = !o.retrato; for (let z = 0; z < (cabe ? 3 : 1) && vivo(); z++) for (let i = 0; i < 4 ** z && vivo(); i++) { const x = i % 2 ** z, y = i >> z, { im, alt } = await fala(w, { t: 'lad', z, x, y }); if (!im.close) return; if (!z && !minis.has(o.p.k)) { minis.set(o.p.k, M.miniGlobo(im, o.p)); if (eu.ouve) eu.ouve(o.p.k); } if (cabe && casa.get(o.p.k) === b && !b.usado) b.l.push({ z, x, y, im, alt }); else im.close(); }
    }
    const feito = o => o.retrato ? minis.has(o.p.k) : casa.has(o.p.k), nascendo = k => (vagas.find(v => v.agora && v.agora.p.k === k && !v.agora.retrato) || {}).agora;
    function pega(v) { let o; while ((o = fila.shift()) && feito(o)) o.ok(casa.get(o.p.k)); if (!o) { clearTimeout(v.dorme); v.dorme = setTimeout(() => { if (v.w && !v.agora) { v.w.terminate(); v.w = null; } }, 4000); return; } v.agora = o; cria(v, o).catch(o.no).finally(() => { if (v.agora === o) { v.agora = null; anda(); } }); }
    const anda = () => { for (const v of vagas) if (!v.agora) pega(v); };
    const pedido = (p, retrato) => { const o = { p, retrato, ouve: [], anda: 0, txt: '' }; o.pr = new Promise((ok, no) => { o.ok = ok; o.no = no; }); o.pr.catch(() => { }); return o; };
    // abre lugar para quem tem pressa: sai o que está mais atrasado, e ele recomeça depois
    const abre = teto => { if (vagas.some(v => !v.agora)) return true; const v = vagas.reduce((a, b) => (b.agora.retrato ? -1 : b.agora.anda) < (a.agora.retrato ? -1 : a.agora.anda) ? b : a), o = v.agora; if (!o.retrato && !feito(o) && o.anda > teto) return false; v.agora = null; v.w.terminate(); v.w = null; if (!feito(o)) { o.anda = 0; fila.unshift(o); } return true; };
    const naFrente = (p, passo) => { let o = fila.find(q => q.p.k === p.k && !q.retrato); fila = fila.filter(q => q !== o); if (!o) o = pedido(p); if (passo) o.ouve.push(passo); fila.unshift(o); return o; };
    eu.tem = k => casa.get(k); eu.guarda = (k, D, l) => poe(k, { D, l });
    eu.nasce = (p, passo) => { const b = casa.get(p.k); if (b) return Promise.resolve(b); const a = nascendo(p.k); if (a) { if (passo) { a.ouve.push(passo); passo(a.anda, a.txt); } return a.pr; } abre(2); const o = naFrente(p, passo); anda(); return o.pr; };
    // a pessoa mostrou para onde vai: esse passa na frente, a não ser que o outro já esteja acabando
    eu.prefere = p => { if (casa.has(p.k) || nascendo(p.k)) return; abre(.5); naFrente(p); anda(); };
    eu.adianta = (ps, retratos = []) => { fila = [...ps.filter(p => !casa.has(p.k) && !nascendo(p.k)).map(p => pedido(p)), ...retratos.filter(p => !minis.has(p.k) && !vagas.some(v => v.agora && v.agora.p.k === p.k)).map(p => pedido(p, 1))]; anda(); };
    eu.para = () => { fila = []; }; Object.defineProperty(eu, 'ocupado', { get: () => fila.length > 0 || vagas.some(v => v.agora) }); return eu;
  };

  // para onde a câmera abre: igual ao globo grande
  const olhar = (p, pl) => { try { if (pl && (pl.foco || pl.vista)) { const G = GENESE(); G.plano(p.pn, p.cen, p.sem); const f = G.foco(); if (f) return f; } } catch (e) { console.error(e); } return [0, .25]; };
  // um planeta de 128 pontos: o ladrilho 0 (mapa quadrado, Mercator) enrolado, com sombra do lado de lá
  M.miniGlobo = (im, p) => {
    const L = 144, c = document.createElement('canvas'), a = document.createElement('canvas'); c.width = c.height = L; a.width = a.height = 256; const ga = a.getContext('2d', { willReadFrequently: true }); ga.drawImage(im, 0, 0, 256, 256); const f = ga.getImageData(0, 0, 256, 256).data, g = c.getContext('2d'), o = g.createImageData(L, L), pl = M.planoDe(p.cen, (p.k || '').split('|')[2]), fo = olhar(p, pl), R = L / 2 - 1, s0 = Math.sin(fo[1] || 0), c0 = Math.cos(fo[1] || 0), dentro = pl && pl.luz && pl.luz.dentro || 0;
    for (let j = 0; j < L; j++) for (let i = 0; i < L; i++) { const x = (i + .5 - L / 2) / R, y = -(j + .5 - L / 2) / R, d = x * x + y * y; if (d > 1.02) continue; const z = Math.sqrt(Math.max(0, 1 - d)), la = Math.asin(lim(y * c0 + z * s0, -1, 1)), lo = (fo[0] || 0) + Math.atan2(x, z * c0 - y * s0), X = Math.floor((lo / 2 / Math.PI + .5 + 16) * 256) & 255, Y = lim(Math.floor(128 * (1 - Math.asinh(Math.tan(lim(la, -1.48, 1.48))) / Math.PI)), 0, 255), q = (Y * 256 + X) * 4, k = (j * L + i) * 4, l = lim(-x * .45 + y * .55 + z * .72, 0, 1), s = .3 + .3 * dentro + (.85 - .3 * dentro) * l; o.data[k] = f[q] * s; o.data[k + 1] = f[q + 1] * s; o.data[k + 2] = f[q + 2] * s; o.data[k + 3] = f[q + 3] * lim((1.01 - Math.sqrt(d)) * R * .7, 0, 1); }
    g.putImageData(o, 0, 0); return c;
  };

  // ---------- o que se vê no caminho. uA: a tela de onde se sai; uB: a de chegada; uS e uE vão de 0 a 1 na saída e na chegada; uT: segundos
  const COMUM = `uniform sampler2D uA,uB; uniform float uS,uE,uT,uD; uniform vec2 uL; out vec4 o;
    float h(vec2 p){ return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453); } float n(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y); }
    float fb(vec2 p){ float s=0.,a=.5; for(int i=0;i<4;i++){ s+=a*n(p); p=p*2.03+7.1; a*=.5; } return s; } vec3 A(vec2 v){ return texture(uA,vec2(v.x,1.-v.y)).rgb; } vec3 B(vec2 v){ return texture(uB,v).rgb; }`;
  const FEITIO = {
    // D&D: um véu passa diante dos olhos. A barra bordada entra por um lado, o pano cobre tudo, e quando ele sai o mundo é outro
    dnd: `void main(){ vec2 v=gl_FragCoord.xy/uL; float a=uL.x/uL.y,x=uD>0.?v.x:1.-v.x,y=v.y; float on=.05*sin(y*4.2+uT*1.3)+.10*(fb(vec2(y*2.2,uT*.45))-.5)+.018*sin(y*17.-uT*2.1), u=x+on, e1=mix(1.16,-.2,uS), e2=mix(1.16,-.2,uE);
      float pano=smoothstep(e1,e1+.012,u)*(1.-smoothstep(e2,e2+.012,u)); float dob=u*a*13.+9.5*fb(vec2(u*a*1.5+uT*.14,y*.75-uT*.2))+.7*sin(y*2.4+uT*.9)+1.1*sin(u*a*5.3+y*1.3), f=sin(dob), g=cos(dob); vec2 r=vec2(g*.016+.01*(fb(v*6.+uT*.3)-.5),.006*f)*pano;
      vec3 tras=uE>0.?B(v+r):A(v+r); float fundo=smoothstep(.0,.42,u-e1)*(uE>0.?smoothstep(.0,.42,e2-u):1.);
      float vo=.5+.5*f,cr=pow(max(0.,f*.80+g*.45),4.),mv=fb(vec2(u*a*2.6,y*1.6)+uT*.05); vec3 seda=mix(vec3(.030,.024,.062),mix(vec3(.150,.090,.215),vec3(.250,.105,.215),mv),pow(vo,1.6)); seda+=vec3(.66,.52,.58)*cr*.30*(.35+1.1*fb(vec2(y*6.,u*4.))); seda+=vec3(.95,.72,.34)*pow(max(0.,sin(dob*.5+1.1)),60.)*.16; seda*=.92+.08*sin(gl_FragCoord.x*1.7)*sin(gl_FragCoord.y*1.7);
      vec2 q=vec2(u*a*26.,y*26.+sin(dob)*.6),c=floor(q),w=fract(q)-.5; float es=h(c); seda+=vec3(1.,.86,.55)*smoothstep(.13,.0,length(w-(vec2(h(c+3.),h(c+9.))-.5)*.6))*step(.86,es)*(.45+.55*sin(uT*3.+es*60.));
      float op=mix(.62,.985,fundo); vec3 k=mix(tras,seda,pano*op); float b1=abs(u-e1-.008),b2=abs(u-e2-.006),bo=exp(-b1*420.)+exp(-abs(u-e1-.026)*520.)*.7*step(.35,fract(y*46.))+exp(-b2*420.)+exp(-abs(u-e2+.012)*520.)*.7*step(.35,fract(y*46.)); k=mix(k,vec3(.90,.70,.36)*(.75+.35*f),clamp(bo,0.,1.)*.9); float so=exp(-max(0.,e1-u)*26.)*(1.-pano)*.45*step(u,e1)*step(uE,0.001); k*=1.-so; o=vec4(k,1.); }`,
    // Cyberpunk: o salto. A imagem estica até virar risco, o túnel corre, e o planeta de chegada freia na frente da pessoa
    cyberpunk: `void main(){ vec2 v=gl_FragCoord.xy/uL,c=vec2(.5+.13*uD,.5),q=v-c; float a=uL.x/uL.y; vec2 p=q*vec2(a,1.); float r=length(p),an=atan(p.y,p.x)/6.2831853+.5; vec3 A0=vec3(0.),B0=vec3(0.); float s=uS*uS,e=(1.-uE)*(1.-uE),j=h(gl_FragCoord.xy)*.09;
      for(int i=0;i<11;i++){ float t=float(i)/11.+j,k=1.-s*t*.86-s*.12; if(uE<=0.) A0+=vec3(A(c+q*(k-.02*s)).r,A(c+q*k).g,A(c+q*(k+.02*s)).b); else { float m=1.+e*t*1.5; vec2 g=c+q*m; float d=step(0.,g.x)*step(g.x,1.)*step(0.,g.y)*step(g.y,1.); B0+=d*vec3(B(c+q*(m+.03*e)).r,B(g).g,B(c+q*max(m-.03*e,.2)).b); } } A0/=11.; B0/=11.;
      vec3 tu=mix(vec3(.010,.012,.034),vec3(.05,.018,.075),smoothstep(.75,.0,r)); for(int L=0;L<3;L++){ float fl=float(L),N=90.+fl*70.,ce=floor(an*N),hh=h(vec2(ce,fl*7.+3.)),w=abs(fract(an*N)-.5); float z=.16/(r+.03)+hh*9.+uT*(2.6+hh*2.2),f=fract(z),ri=smoothstep(.0,.10,f)*smoothstep(.72,.10,f)*smoothstep(.5,.06,w)*step(.62,h(vec2(ce,floor(z)+fl))); vec3 co=hh<.42?vec3(.18,.86,.96):hh<.72?vec3(1.,.20,.62):hh<.86?vec3(1.,.70,.25):vec3(.70,.78,1.); tu+=co*ri*smoothstep(.02,.42,r)*(.62-.14*fl); }
      vec3 k=uE<=0.?mix(A0,tu,smoothstep(.42,1.,uS)):mix(tu,B0,smoothstep(.0,.62,uE)); if(uE<=0.) k+=tu*smoothstep(.1,.5,uS)*(1.-uS)*.8; o=vec4(k,1.); }`,
    // Cthulhu: a passagem de rito. A tela se parte em círculos riscados a giz, que giram ao contrário um do outro e afundam na água escura
    cthulhu: `float seg(vec2 p,vec2 a,vec2 b){ vec2 q=p-a,d=b-a; return length(q-d*clamp(dot(q,d)/dot(d,d),0.,1.)); }
      float sinal(vec2 p,float i){ float m=i*7.,d; if(m<1.) d=abs(length(p)-.24); else if(m<2.) d=max(abs(length(p)-.30),-.02-p.x*.8); else if(m<3.) d=min(seg(p,vec2(-.2,-.32),vec2(.02,.3)),seg(p,vec2(.02,.3),vec2(.24,-.2))); else if(m<4.) d=min(abs(length(p*vec2(.62,1.25))-.22),length(p)-.05); else if(m<5.) d=min(seg(p,vec2(0.,-.36),vec2(0.,.36)),abs(length(p-vec2(0.,.12))-.17)); else if(m<6.) d=abs(length(p-vec2(.1*sin(p.y*9.),0.))-.02-.26*step(abs(p.x),.12)); else d=min(seg(p,vec2(-.26,.2),vec2(.26,.26)),seg(p,vec2(.05,.24),vec2(-.1,-.34))); return smoothstep(.085,.02,d); }
      void main(){ vec2 v=gl_FragCoord.xy/uL; float a=uL.x/uL.y; vec2 p=(v-.5)*vec2(a,1.); float r=length(p)+.030*(fb(p*3.1+uT*.10)-.5),rr=r*8.2,k=floor(rr),f=fract(rr),sg=mod(k,2.)*2.-1.,an=atan(p.y,p.x); float s=smoothstep(0.,1.,(1.-sqrt(max(0.,1.-uS)))*1.68-k*.085),e=smoothstep(0.,1.,uE*1.75-k*.075);
      float g=(uE<=0.?sg*s*s*(1.1+.13*k):-sg*(1.-e)*(1.-e)*(1.0+.12*k))*uD,ca=cos(g),sa=sin(g); vec2 q=mat2(ca,sa,-sa,ca)*p*(1.+(uE<=0.?.12*s:.10*(1.-e))); q+=.014*vec2(sin(q.y*19.+uT*1.7),sin(q.x*15.-uT*1.3))*(uE<=0.?s:1.-e); vec2 w=clamp(q/vec2(a,1.)+.5,.002,.998);
      float ne=fb(p*2.6+vec2(uT*.09,-uT*.12)); vec3 ag=mix(vec3(.006,.014,.014),vec3(.040,.074,.060),ne*ne*1.7); ag+=vec3(.16,.24,.15)*pow(fb(p*vec2(5.,11.)+vec2(uT*.2,uT*.35)),6.)*2.4; vec3 os=vec3(.74,.76,.56);
      float gi=an+sg*uT*(.16+.02*k)+k*1.7,N=floor(5.+k*4.5),cg=gi/6.2831853*N,ce=mod(floor(cg),N),hi=h(vec2(ce+3.,k*5.+1.)); vec2 c=vec2((fract(cg)-.5)*6.2831853*max(r,.03)/N*8.2,f-.5); float ca2=cos((hi-.5)*.7),sa2=sin((hi-.5)*.7); c=mat2(ca2,sa2,-sa2,ca2)*c*1.35;
      float giz=.45+.9*n(gl_FragCoord.xy*.33)*fb(p*23.),gl=sinal(c,fract(hi*17.3))*step(.24,hi)*step(.5,k),ca3=smoothstep(.055,.012,abs(f-.03-.03*fb(vec2(an*3.,k))))*smoothstep(.22,.40,fb(vec2(gi*4.,k*9.))),pu=.45+.55*sin(uT*1.1+k*1.9+hi*3.); float ris=max(gl*(.35+.65*pu)*.85,ca3*.75)*giz*step(.4,rr);
      vec3 im=uE<=0.?A(w):B(w); float ab=uE<=0.?1.-smoothstep(.30,1.,s):smoothstep(.06,.80,e),mo=uE<=0.?smoothstep(.02,.35,s):1.-smoothstep(.45,1.,e); vec3 k3=mix(ag,im,ab); k3*=1.-.55*mo*smoothstep(.10,.0,f)*ab; k3=mix(k3,os,clamp(ris*mo,0.,1.)*.62); o=vec4(k3,1.); }`,
    // Moderno: dupla exposição. O outro lado já estava ali: aparece primeiro nas sombras da foto, depois no resto
    moderno: `float lu(vec3 c){ return dot(c,vec3(.3,.59,.11)); } void main(){ vec2 v=gl_FragCoord.xy/uL; float re=sin(uT*2.1)*.0016*uS*(1.-uE); vec2 de=vec2(uD*.011,.003); vec3 a=A(v+de*uS*.6+re),a2=A(v-de*uS*1.5-re*2.); a=mix(a,max(a*.82,a2*.78),.62*uS); vec3 fr=vec3(lu(a))*vec3(.86,.98,1.10); a=mix(a,fr*.86+.015,.58*uS*(1.-uE*.5)); a*=1.-.10*uS*(.5+.5*sin(uT*2.6));
      vec3 k=a; if(uE>0.){ float re2=(1.-uE); vec3 b=B(v-de*re2*1.4),b2=B(v+de*re2*2.2); b=mix(b,max(b,b2*.8),re2*.6); float m=smoothstep(0.,1.,clamp(uE*1.75-lu(a)*.75,0.,1.)); k=mix(a,b,m)+a*b*.55*sin(3.14159*uE)*(1.-m*.5); } float gr=(h(gl_FragCoord.xy+fract(uT)*91.)-.5)*.055*uS*(1.-uE); o=vec4(k+gr,1.); }`,
    // para quem pediu menos movimento
    calmo: `void main(){ vec2 v=gl_FragCoord.xy/uL; o=vec4(uE>0.?mix(A(v),B(v),uE):A(v),1.); }`
  };
  const IDA = calmo ? 1 : 270, VOLTA = calmo ? 160 : 360, suave = t => t * t * (3 - 2 * t);
  M.Viagem = function (gl, prog, tri) {
    const PR = {}, de = c => { const k = calmo ? 'calmo' : FEITIO[c] ? c : 'dnd'; return PR[k] || (PR[k] = prog('in vec3 p; void main(){ gl_Position=vec4(p.xy,0.,1.); }', COMUM + FEITIO[k])); };
    const eu = { on: false, fim: Promise.resolve(), chegou: false }; let P = null, tA = null, tB = null, lado = 1, t0 = 0, tE = 0, antes = 0, rel = 0, acaba = null, avisou = 0, vi = null;
    const nova = () => { const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); for (const [k, w] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, k, w); return t; };
    eu.prepara = c => { de(c); };
    eu.comeca = v => { if (v.segue && eu.on) { vi = v; tE = 0; avisou = 1; eu.chegou = false; return; } vi = v; P = de(v.cenario); lado = v.lado < 0 ? -1 : 1; if (tA) gl.deleteTexture(tA); tA = nova(); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, gl.RGBA, gl.UNSIGNED_BYTE, v.foto); v.foto.width = 1; t0 = tE = antes = rel = 0; avisou = 0; eu.chegou = false; eu.on = true; eu.fim = new Promise(ok => { acaba = ok; }); };
    // desenha por cima do quadro que acabou de ser feito. pronta: o lado de lá já tem desenho de verdade
    eu.passa = (agora, L, A, pronta) => {
      rel += antes ? Math.min(agora - antes, 40) : 0; antes = agora; const t = rel + 1; // um engasgo atrasa a cena, mas não come um pedaço dela
      if (!t0) t0 = t; const s = lim((t - t0) / IDA, 0, 1); if (!tE && s >= 1 && (pronta || eu.pressa)) { tE = t; eu.chegou = true; if (vi.ouve) vi.ouve('chega'); } if (!tE && !avisou && t - t0 > 620) { avisou = 1; if (vi.ouve) vi.ouve('demora'); } const e = tE ? lim((t - tE) / VOLTA, .001, 1) : 0;
      if (tE) { if (!tB) tB = nova(); gl.bindTexture(gl.TEXTURE_2D, tB); gl.copyTexImage2D(gl.TEXTURE_2D, 0, gl.RGB8, 0, 0, L, A, 0); }
      if (e < 1) { const u = P.u; gl.useProgram(P.p); gl.bindVertexArray(tri); gl.disable(gl.CULL_FACE); gl.disable(gl.BLEND); gl.viewport(0, 0, L, A); gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, tE ? tB : tA); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, tA); gl.uniform1i(u.uA, 0); gl.uniform1i(u.uB, 1); gl.uniform1f(u.uS, 1 - (1 - s) * (1 - s)); gl.uniform1f(u.uE, tE ? Math.max(.0011, suave(e)) : 0); gl.uniform1f(u.uT, (t - t0) / 1000 + 3); gl.uniform1f(u.uD, lado); gl.uniform2f(u.uL, L, A); gl.drawArrays(gl.TRIANGLES, 0, 3); }
      else eu.larga();
    };
    eu.larga = () => { if (!eu.on) return; eu.on = false; eu.pressa = false; for (const x of [tA, tB]) if (x) gl.deleteTexture(x); tA = tB = null; if (vi.ouve) vi.ouve('fim'); acaba(); }; return eu;
  };
})(window.M);
