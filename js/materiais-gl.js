/* Desenho dos materiais novos: a pilha de texturas que só cresce com o que se usa, os muros vistos de cima, e na vista inclinada os muros, os vidros e os espelhos.
   Mapa sem material novo não passa por aqui: nada compila, nada ocupa memória, nenhum quadro fica mais caro. */
(function (M) {
  'use strict';
  const CANAIS = ['mato', 'terra', 'areia', 'pedra', 'estrada', 'piso', 'piso2'], HEX = h => M.hex(h), chato = l => l.flatMap(HEX), TT = 512;
  // cor do vidro e da esquadria por jeito (k), numa tabela só para as duas vistas
  const KS = 12, VID = [], ESQ = []; for (let k = 0; k < KS; k++) { const q = M.MUROS.find(m => m.k === k); VID.push(...HEX((q && q.vid) || '#ffffff')); ESQ.push(...HEX(q ? q.c[2] : '#888888')); }

  /* O desenho de cada vidro, igual nas duas vistas. k: jeito; q: x ao longo da parede e y altura, em quadrados; H: altura do vidro; dq: tamanho do pixel em quadrados.
     Devolve cor e quanto tapa; em: luz própria; de: desvio do que se vê atrás; bo: quanto borra o que se vê atrás. */
  const VIDRO = `uniform vec3 uVid[${KS}];
float sv(vec2 p){ return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453); }
vec3 vitro(float r){ return r<.22?vec3(.74,.07,.10):r<.42?vec3(.07,.18,.66):r<.60?vec3(.98,.62,.10):r<.76?vec3(.05,.47,.26):r<.88?vec3(.45,.10,.50):vec3(.96,.88,.62); }
vec4 vidro(int k,vec2 q,float H,float dq,float tp,out float em,out vec2 de,out float bo){ em=0.; de=vec2(0.); bo=0.; vec3 v=uVid[k];
 if(k==2){ bo=1.; return vec4(mix(v,vec3(.93,.97,.97),.55),.46+.10*smoothstep(.2,1.,q.y/max(H,.1))); }
 if(k==3){ vec2 f=vec2(fract(q.x)-.5,q.y-H*.60); float r=length(f),a=atan(f.y,f.x),R=min(.40,H*.36),d=1.,s; // rosácea sobre losangos, presa com chumbo
  if(r<R){ if(r<R*.26){ s=.5; d=R*.26-r; } else { bool fo=r>R*.66; float n=fo?16.:8.,t=a/6.28318*n+(fo?.5:0.),i=floor(t); s=sv(vec2(mod(i,n),fo?3.:1.)); if(!fo) s=mod(i,2.)>.5?.1:.3; d=min(min(fract(t),1.-fract(t))*6.28318*r/n,min(abs(r-R*.26),min(abs(r-R*.66),R-r))); } }
  else { vec2 g=vec2(q.x*4.+q.y*3.,q.x*4.-q.y*3.),i=floor(g),z=fract(g); s=sv(i+7.); s=s<.62?.95:s; d=min(min(min(z.x,1.-z.x),min(z.y,1.-z.y))*.17,r-R); }
  float ch=1.-smoothstep(.013,.013+dq*1.2,d); vec3 c=vitro(s)*(.80+.4*sv(floor(q*41.))*.5+.12*sin(q.x*37.+q.y*23.)); return vec4(mix(c,vec3(.035,.035,.045),ch),mix(.80,1.,ch)); }
 if(k==4){ float cx=floor(q.x),d=9.,bu=0.,ca=.2; vec2 im=vec2(cx+.3+.4*sv(vec2(cx,3.)),H*(.36+.36*sv(vec2(cx,5.)))),f=q-im; float r=length(f),a=atan(f.y,f.x); // uma vidraça em três só trincou; as outras têm impacto, raios que morrem cedo e estilhaços soltos
  if(sv(vec2(cx,21.))>.64){ float g=sv(vec2(cx,2.))*2.-1.; d=abs(f.x*.8+f.y*g+.035*sin(q.y*13.+cx)+.02*sin(q.y*31.))*.8; float e=abs(f.x*.6-f.y*.8+.02*sin(q.x*19.)); if(f.x*.8+f.y*g>0.) d=min(d,e); }
  else { float n=9.,t=a/6.28318*n+sin(r*6.+cx)*.14+sv(vec2(cx,8.)),i=mod(floor(t),n),si=sv(vec2(i,cx+4.)),q1=r*2.6+si*.9,jj=floor(q1); if(r<.30+1.1*sv(vec2(mod(floor(t+.5),n),cx+9.))) d=min(fract(t),1.-fract(t))*6.28318*r/n; if(r<.85&&sv(vec2(i+.5,jj+cx))>.42) d=min(d,min(fract(q1),1.-fract(q1))/2.6); ca=sv(vec2(i,jj+cx*7.)); bu=step(r,.32)*step(.50,ca)+step(r,.07); }
  if(bu>.5) return vec4(v,0.); de=(vec2(ca,sv(vec2(ca,2.)))-.5)*.035; float l=1.-smoothstep(.003,.004+dq*1.3,d); return vec4(mix(v,vec3(.97),l),mix(.12+.14*ca,.85,l*smoothstep(1.3,.2,r))); }
 if(k==5){ float m=floor(q.x*.5); vec3 c1=sv(vec2(m,0.))>.5?vec3(.10,.85,1.):vec3(1.,.16,.62); vec2 f=vec2(q.x-m*2.,q.y/max(H,.1)); float s=sv(vec2(m,9.)),l=0.; vec2 g=vec2(f.x-1.,(f.y-.56)*H); float r=length(g);
  if(s<.34){ l=max(l,1.-smoothstep(.022,.03,abs(r-.30))); l=max(l,(1.-smoothstep(.022,.03,abs(r-.19)))*step(0.,sin(atan(g.y,g.x)*3.+tp*.8))); l=max(l,1.-smoothstep(.07,.08,r)); }
  else if(s<.67){ float b=floor(f.x*9.); float al=.18+.62*sv(vec2(b,m))*(.8+.2*sin(tp*1.3+b)); l=step(f.y,al)*step(.16,f.y)*step(.18,fract(f.x*9.)); }
  else { vec2 z=vec2(f.x*5.,f.y*4.6),i=floor(z),w=fract(z)-.5; float a=sv(i+m),b=sv(i+m+31.); w=abs(w); l=step(max(w.x,w.y),.36)*(a>.5?step(.12,abs(w.x-.16)):step(.10,abs(w.y-.17))+step(b,.4)*step(w.x,.07)); l=min(l,1.)*step(.12,a)*step(1.,i.y+.5)*step(i.y,3.5); }
  float va=.78+.22*sin(q.y*150.*step(dq,.012)+tp*3.); float tr=step(f.y,.10)*step(fract(f.x*3.+tp*.15),.7)*step(.03,f.y); l=max(l,tr*.8); vec3 c=mix(c1*.17+vec3(.01,.01,.04),mix(c1,vec3(1.),.35*l),l*va+.06); em=.35+.65*l; return vec4(c,.90); }
 if(k==8){ return vec4(v*.5,.68); }
 if(k==9){ float s=sv(vec2(floor(q.x),floor(q.y*2.))); return vec4(v*(.55+.5*s),.44+.10*s); }
 if(k==10){ vec2 f=vec2(fract(q.x)-.5,q.y); float d=1.; d=min(d,abs(length(f-vec2(0.,.0))-.46)); d=min(d,abs(length(f)-.30)); if(length(f)<.46&&length(f)>.30){ float t=(atan(f.y,abs(f.x))/3.14159)*10.; d=min(d,min(fract(t),1.-fract(t))*.12); } d=min(d,abs(q.y-H*.80)); d=min(d,abs(abs(f.x)-.34)+step(q.y,H*.80)*9.); float l=1.-smoothstep(.014,.016+dq,d); return vec4(mix(v*.8,vec3(.93,.72,.33),l),mix(.17,1.,l)); }
 if(k==11){ float b=smoothstep(.02,.012,abs(q.y-H*.50)-.035)*step(.2,fract(q.x*5.)); return vec4(mix(v,vec3(.96),b),mix(.09,.55,b)); }
 return vec4(v,.11); }
`;
  M.GLSL_VIDRO = VIDRO;
  /* Terreno com pele: o mesmo desenho de sempre, só que o chão que a pele veste troca de folha. A beira entre os chãos, o relevo e a água continuam os de antes. */
  const comPele = fs => {
    const r = (a, b) => { if (!fs.includes(a)) throw new Error('terreno mudou: ' + a.slice(0, 40)); fs = fs.replace(a, () => b); };
    r('void main(){ vec2 p=uV', `uniform sampler2D uPl; uniform sampler2DArray uPc,uPn; uniform vec4 uPe[50]; int p1=0,p2=0; float ps=0.,poc=0.,ekp=0.;
void folha(vec4 a,vec2 P,out vec4 c,out vec4 n,out float e){ vec2 u=P/${M.LADRILHO.toFixed(1)},v=mat2(.8,.6,-.6,.8)*u*.93+.37; c=textureGrad(uPc,vec3(u,a.x),gX,gY); n=textureGrad(uPn,vec3(u,a.x),gX,gY); n.xy=n.xy*2.-1.; if(a.z>.5){ float t=smoothstep(.42,.58,mac); vec4 b=textureGrad(uPn,vec3(v,a.x),gX,gY); b.xy=(b.xy*2.-1.)*mat2(.8,.6,-.6,.8); c=mix(c,textureGrad(uPc,vec3(v,a.x),gX,gY),t); n=mix(n,b,t); } e=a.w>.5?smoothstep(.42,.70,max(c.r,max(c.g,c.b))-min(c.r,min(c.g,c.b))):0.; }
void veste(int k,vec2 P,inout vec4 d,inout vec4 e){ ekp=0.; bool x=p1>0&&uPe[p1].x>=0.&&int(uPe[p1].y+.5)==k,y=ps>.003&&p2>0&&uPe[p2].x>=0.&&int(uPe[p2].y+.5)==k; if(!x&&!y) return; vec4 c1=d,n1=e,c2=d,n2=e; float e1=0.,e2=0.; if(x) folha(uPe[p1],P,c1,n1,e1); if(y) folha(uPe[p2],P,c2,n2,e2); d=mix(c1,c2,ps); e=mix(n1,n2,ps); ekp=mix(e1,e2,ps); }
void main(){ vec2 p=uV`);
    r(' for(int k=0;k<7;k++){ if(w[k]<.02) continue; vec4 d,e; mat(k+1,P,d,e);', ` { vec2 q=p*${M.POR_Q.toFixed(1)}-.5,f=fract(q); ivec2 i=ivec2(floor(q)),mx=textureSize(uPl,0)-1; int v[4]; float W[4]=float[4]((1.-f.x)*(1.-f.y),f.x*(1.-f.y),(1.-f.x)*f.y,f.x*f.y),b=-1.; for(int j=0;j<4;j++){ v[j]=int(texelFetch(uPl,clamp(i+ivec2(j&1,j>>1),ivec2(0),mx),0).r*255.+.5); if(v[j]>127){ poc+=W[j]; v[j]-=128; } }
  for(int j=0;j<4;j++){ float s=0.; for(int k=0;k<4;k++) if(v[k]==v[j]) s+=W[k]; if(s>b){ b=s; p1=v[j]; } } p2=p1; for(int j=0;j<4;j++) if(v[j]!=p1) p2=v[j]; float a=clamp(7./uZ,.02,.5); ps=p2==p1?0.:smoothstep(.5-a,.5+a,1.-b); }
 float emP=0.;
 for(int k=0;k<7;k++){ if(w[k]<.02) continue; vec4 d,e; mat(k+1,P,d,e); veste(k,P,d,e);`);
    r('if(k>=3) feito=max(feito,s); }', 'if(k>=3) feito=max(feito,s); emP=mix(emP,ekp,s); }');
    r(' cor*=mix(.62,1.,ca);', ` cor*=mix(.62,1.,ca); em=max(em,emP);
 if(poc>0.){ float bo=smoothstep(.0,.55,poc),s=smoothstep(.35,.75,poc+(.5-hh)*.18); vec2 on=(texture(uN,vec3(P/3.3+vec2(uT*.006,-uT*.004),11)).xy-.5)*.05; cor*=mix(1.,.62,bo*(1.-s)); float cu=.5+.5*fbg(P*.42+vec2(uT*.004,0.),4,.55,uSem+61),re=smoothstep(.52,.60,fract((P.x-P.y)*.32+on.x*2.))*(1.-smoothstep(.66,.74,fract((P.x-P.y)*.32+on.x*2.))); vec3 fu=cor*vec3(.36,.42,.48); fu=mix(fu,vec3(.46,.58,.68),.16+.30*smoothstep(.45,.75,cu)+.22*re); cor=mix(cor,fu,s); cor=mix(cor,vec3(.80,.88,.92),smoothstep(.35,.5,poc)*(1.-smoothstep(.5,.68,poc))*.35*step(0.,P.y)); N=mix(N,nn*.6+on,s); gl=mix(gl,.97,s); oc=mix(oc,1.,s*.5); em*=1.-.4*s; }`);
    return fs;
  };

  // ---------------------------------------------------------------- no motor: a pilha e a vista de cima
  const CAB = `#version 300 es
precision highp float; precision highp int; precision highp sampler2DArray;
`;
  const VS_MURO = `#version 300 es
precision highp float; layout(location=0) in vec4 aS; layout(location=1) in vec4 aM; uniform vec2 uV,uT2; uniform float uZ; out vec2 vP; flat out vec4 vS,vM;
void main(){ vec2 a=aS.xy,b=aS.zw,d=b-a; float l=max(length(d),1e-4); d/=l; vec2 n=vec2(-d.y,d.x); vec2 q=vec2(gl_VertexID&1,gl_VertexID>>1)*2.-1.; vec2 p=(a+b)*.5+d*q.x*(l*.5+.3)+n*q.y*.3; vP=p; vS=aS; vM=aM; gl_Position=vec4((p-uV)*uZ/uT2*2.-1.,0.,1.); }`;
  // aM: camada, jeito, começo do desenho, sinais (1 torto, 2 neon, 4 acende)
  const FS_MURO = CAB + M.GLSL_RUIDO + VIDRO + `in vec2 vP; flat in vec4 vS,vM; uniform sampler2DArray uC,uN; uniform sampler2D uR; uniform vec2 uM,uO; uniform float uZ,uEsp,uAlt,uTp; uniform vec3 uNe[2],uEsq[${KS}]; uniform int uSem; layout(location=0) out vec4 o0; layout(location=1) out vec4 o1; layout(location=2) out vec4 o2;
void main(){ vec2 d=vS.zw-vS.xy; float L=max(length(d),1e-4); vec2 t=d/L,n=vec2(-t.y,t.x),r=vP-vS.xy; float s=dot(r,t),v=dot(r,n); vec2 pe=r-t*clamp(s,0.,L); float di=length(pe); vec2 g=di>1e-4?pe/di:vec2(0.); int k=int(vM.y+.5),fl=int(vM.w+.5); float nit=.8/uZ,h=texture(uR,clamp(vP/uM,0.,1.)).z,u=vM.z+s;
 vec2 q=vec2(u,v)/3.4,gx=vec2(t.x,n.x)/uZ/3.4,gy=vec2(t.y,n.y)/uZ/3.4; vec4 c=textureGrad(uC,vec3(q,vM.x),gx,gy),e=textureGrad(uN,vec3(q,vM.x),gx,gy); e.xy=e.xy*2.-1.; vec2 ex=t*e.x+n*e.y;
 if(k>0&&k!=6&&k!=7){ float m=max(uEsp*.42,1.6/uZ),a=1.-smoothstep(m-nit,m+nit,di); if(a<.004) discard; float bm=max(.050,1.3/uZ),es=max(smoothstep(m-bm-nit,m-bm+nit,di),1.-smoothstep(.045,.045+nit*2.,min(s,L-s))); float em,bo; vec2 de; vec4 w=vidro(k,vec2(u,.62),1.,1./uZ,uTp,em,de,bo); if(k==2) w.a=.62; if(k==3){ float z=floor(u*5.); w=vec4(vitro(sv(vec2(z,2.)))*(1.-.7*step(fract(u*5.),.12)),.86); } if(k==4){ float z=abs(v+.05*sin(u*17.)-.03*sin(u*41.)); w=vec4(vec3(.92),mix(.20,.9,1.-smoothstep(.006,.006+nit*2.,z))); } if(k==1||k==11){ w=vec4(uVid[k],.34); } if(k==9) w.a=.72; if(k==10) w=vec4(uVid[k]*.9,.42); if(k==5){ w=vec4(uVid[5],1.); w.rgb=sv(vec2(floor(u*.5),0.))>.5?vec3(.10,.85,1.):vec3(1.,.16,.62); w.a=.95; em=.9; }
  float br=k==5||k==3?0.:smoothstep(.30,.36,fract(u*1.1+v*1.6))*(1.-smoothstep(.44,.50,fract(u*1.1+v*1.6))); w.rgb=mix(w.rgb,vec3(1.),br*.6); w.a=max(w.a,br*.5); vec3 mo=c.rgb*mix(.7,1.,e.z)*1.05; mo=mix(mo,vec3(.80,.88,.93),k==10||k==3?.12:k==9||k==8?.52:.34); float fi=k==5||k==3?0.:(1.-smoothstep(.012,.012+nit*1.6,abs(v)))*(.55+.45*smoothstep(.30,.42,fract(u*.55))*(1.-smoothstep(.70,.82,fract(u*.55)))); w.rgb=mix(w.rgb,k==10?vec3(1.,.90,.62):vec3(.90,.98,1.),fi); w.a=max(w.a,fi*.95); float al=mix(w.a,1.,es)*a; o0=vec4(mix(w.rgb,mo,es)*al,al); o1=vec4((ex*.4+g*.3)*es*a,(h+uAlt)*es*a,es*a); o2=vec4(max(max(em,fi*.42)*(1.-es),es*(k==3?0.:.10))*al,mix(.9,e.w,es)*al,al,al); return; }
 float jag=(fl&1)>0?gn((vP+uO)*5.,uSem+4)*.018:0.,m=uEsp*.5+jag,a=1.-smoothstep(m-nit,m+nit,di); if(a<.004) discard; float bi=smoothstep(m*.45,m,di); vec2 N=ex*.55+g*bi*.62; vec3 cor=c.rgb*mix(.7,1.,e.z)*(1.06-.22*bi); float em=0.,gl=e.w;
 if((fl&2)>0){ float f=1.-smoothstep(.018,.03+nit,di); vec3 ne=mix(uNe[0],uNe[1],smoothstep(-.12,.12,gn((vP+uO)/7.,uSem+31))); cor=mix(cor,ne,f); em=f; }
 if((fl&4)>0) em=max(em,smoothstep(.42,.70,max(c.r,max(c.g,c.b))-min(c.r,min(c.g,c.b))));
 if(k==6){ float f=smoothstep(m*.56,m*.60,di)*step(0.,s)*step(s,L); vec3 pr=mix(vec3(.62,.72,.78),vec3(.97,.99,1.),smoothstep(.3,.5,fract(u*.9+v*2.))*(1.-smoothstep(.6,.8,fract(u*.9+v*2.)))); cor=mix(cor,pr,f*.9); gl=mix(gl,.95,f); }
 o0=vec4(cor*a,a); o1=vec4(N*a,(h+uAlt-bi*.06)*a,a); o2=vec4(em*a,gl*a,a,a); }`;

  /* u: as ferramentas do motor { prog, progs, usa, poe, vai, tex, alvo, solta, faz, arrs, mips, passaCamada, receita } */
  M.MatMotor = function (eu, gl, u) {
    const X = { cap: 0, n: 0, cor: null, nor: null, onde: new Map() }, me = { avisa: null }, kp = gl.getExtension('KHR_parallel_shader_compile'); let forca = false, relogio = 0;
    // 'm5' muro 5, 't5' o alto do muro 5, 'p7' pele de chão 7
    const receitaDe = ch => { const id = +ch.slice(1); if (ch[0] === 'p') { const q = M.peleDe(id); return { t: q.t, c: q.c, p: q.p, b: q.b, f: q.f, s: 2000 + id * 13 }; } const q = M.muroDe(id); return ch[0] === 't' ? { t: q.tp[0], c: q.tp[1], p: q.tp[2], s: 5000 + id * 13 } : { t: q.t, c: q.c, p: q.p, b: q.b, f: q.f, s: 3500 + id * 13 }; };
    // um programa que ainda compila não segura a página: até lá vale o desenho de sempre
    const pronto = nome => { const q = u.progs[nome]; return q.u || forca || !kp || gl.getProgramParameter(q.p, kp.COMPLETION_STATUS_KHR); };
    const volta = () => { me.falta = true; if (relogio) return; relogio = setTimeout(() => { relogio = 0; me.falta = false; eu.sujaPecas(); if (me.pele) me.pele(); if (me.avisa) me.avisa(); }, 90); };
    function cresce(n) {
      if (n <= X.cap) return; const c = Math.max(4, X.cap * 2, n), V = { cor: X.cor, nor: X.nor }, N = u.arrs(c); if (V.cor) { for (let i = 0; i < X.n; i++) for (const t of ['cor', 'nor']) u.passaCamada(V[t], N[t], i); gl.deleteTexture(V.cor); gl.deleteTexture(V.nor); } X.cor = N.cor; X.nor = N.nor; X.cap = c; if (X.n) u.mips(X);
    }
    const prog = (n, vs, fs) => { if (!u.progs[n]) u.prog(n, vs, fs); return pronto(n); };
    /* o chão com pele: sobe a pele quando ela muda e diz ao terreno que folhas usar. Devolve nada enquanto as folhas não saem */
    let pT = null, pM = null, pV = -1, pE = null; me.versao = 0; me.chao = m => {
      if (!prog('terrenoP', M.VS_TELA_M, comPele(M.FS_TERRENO))) { volta(); return null; } if (forca) u.usa('terrenoP');
      if (pM !== m.pele || pV !== me.versao) {
        if (!pT || pT.l !== m.l || pT.a !== m.a) { if (pT) gl.deleteTexture(pT.t); pT = u.tex(m.l, m.a, gl.R8, gl.NEAREST); pT.l = m.l; pT.a = m.a; } gl.bindTexture(gl.TEXTURE_2D, pT.t); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 1); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, 0, m.l, m.a, gl.RED, gl.UNSIGNED_BYTE, m.pele); pM = m.pele; pV = me.versao;
        const tem = new Uint8Array(256); for (let i = 0; i < m.pele.length; i++) tem[m.pele[i]] = 1; pE = []; for (let i = 0; i < 50; i++) { const q = i && (tem[i] || tem[i + 128]) ? M.peleDe(i) : null; pE.push(q ? me.camada('p' + i) : -1, q ? CANAIS.indexOf(q.canal) : -1, q && q.n ? 1 : 0, q && q.e ? 1 : 0); if (q && pE[i * 4] < 0) pV = -1; }
      }
      if (!X.cor) cresce(1); return { uPl: pT, uPc: X.cor, uPn: X.nor, uPe: pE };
    };
    // a camada de um material, ou -1 se ele ainda está saindo do forno
    me.camada = ch => { let i = X.onde.get(ch); if (i !== undefined) return i; const r = receitaDe(ch), n = u.receita(r.t); if (!pronto(n)) { volta(); return -1; } const sc = gl.isEnabled(gl.SCISSOR_TEST); gl.disable(gl.SCISSOR_TEST); gl.disable(gl.BLEND); gl.disable(gl.DEPTH_TEST); cresce(X.n + 1); i = X.n++; u.faz(X, [[r, i]]); u.mips(X); X.onde.set(ch, i); if (sc) gl.enable(gl.SCISSOR_TEST); return i; };
    // deixa as receitas compilando em segundo plano
    me.aquece = l => { for (const ch of l) if (!X.onde.has(ch)) u.receita(receitaDe(ch).t); };
    me.pronta = ch => X.onde.has(ch) || pronto(u.receita(receitaDe(ch).t));
    me.pilha = () => X; me.pronto = pronto; me.volta = volta; me.ja = f => { const v = forca; forca = true; try { return f(); } finally { forca = v; } }; me.forcado = () => forca;
    me.memoria = () => X.cap * 2 * TT * TT * 4 * 4 / 3;
    me.amostra = (ch, n) => { const k = me.camada(ch); if (k < 0) return null; const a = u.alvo([u.tex(n, n, gl.RGBA8)]); u.usa('amostra'); u.vai(a); gl.disable(gl.BLEND); u.poe({ uC: X.cor, uN: X.nor, uK: k, uT: n }); u.cheia(); return me.le(a, n); };
    me.le = (a, n, vira) => { const d = new Uint8ClampedArray(n * n * 4); gl.readPixels(0, 0, n, n, gl.RGBA, gl.UNSIGNED_BYTE, d); u.solta(a); const c = document.createElement('canvas'), g = c.getContext('2d'); c.width = c.height = n; g.putImageData(new ImageData(d, n, n), 0, 0); if (vira) { g.globalCompositeOperation = 'copy'; g.setTransform(1, 0, 0, -1, 0, n); g.drawImage(c, 0, 0); } return c.toDataURL(); };

    // figura para o painel: parede de folha inteira aparece inteira; vidro e espelho, com um pedaço de céu e de chão atrás
    const FS_FIG = CAB + VIDRO + `uniform int uJ; uniform float uT; out vec4 o; void main(){ vec2 q=gl_FragCoord.xy/uT; float em,bo; vec2 de; vec2 z=uJ==5?vec2(q.x*1.3+.35,q.y*1.15):vec2(q.x*1.15-.08,q.y*1.15); vec4 w=vidro(uJ,z,1.1,1.2/uT,0.,em,de,bo); q+=de*3.; float b=bo>0.?.22:.02; vec3 f=mix(vec3(.30,.36,.24),vec3(.62,.76,.86),smoothstep(.38-b,.38+b,q.y+.08*sin(q.x*7.))); f=mix(f,vec3(.36,.26,.20),smoothstep(b,-b,max(abs(q.x-.62)-.12,q.y-.62))*.9); float fa=fract(q.x*.8+q.y*.9),ri=smoothstep(.12,.18,fa)*(1.-smoothstep(.36,.42,fa))+.6*smoothstep(.50,.53,fa)*(1.-smoothstep(.58,.61,fa));
 if(uJ==6||uJ==7){ vec3 c=mix(vec3(.42,.50,.55),vec3(.90,.95,.97),q.y*.6+ri*.45); if(uJ==7) c=mix(vec3(.45,.48,.52),vec3(.86,.89,.92),.5+.5*sin(q.y*5.+.6))*(.92+.12*sv(vec2(3.,floor(q.y*uT)))); o=vec4(c,1.); return; } vec3 c=mix(f,w.rgb,w.a); if(uJ!=5&&uJ!=3) c=mix(c,vec3(1.),ri*(uJ==2?.12:uJ==9?.45:.34)); o=vec4(c,1.); }`;
    me.figura = (id, n) => { const q = M.muroDe(id); if (!q.k) return me.amostra('m' + id, n); if (!prog('figura', '#version 300 es\nvoid main(){ vec2 q=vec2(gl_VertexID&1,gl_VertexID>>1)*2.-1.; gl_Position=vec4(q*2.+1.,0.,1.); }', FS_FIG)) { volta(); return null; } const a = u.alvo([u.tex(n, n, gl.RGBA8)]); gl.disable(gl.BLEND); gl.disable(gl.DEPTH_TEST); gl.disable(gl.SCISSOR_TEST); u.usa('figura'); u.vai(a); u.poe({ uJ: q.k, uT: n, uVid: VID }); u.cheia(); return me.le(a, n, true); };
    // ---------- muros vistos de cima
    let va = null, vb = null; me.muros = 0;
    /* separa os trechos: o que é de sempre volta para seg; o que tem material vira lista própria, na ordem: opacos, depois vidros.
       tapa: os opacos novos, que também escurecem o chão em volta */
    me.separa = (m, seg) => {
      const l = [], v = [], tapa = []; me.muros = 0; let pr = null;
      for (const w of m.paredes) {
        const id = w.t === 2 ? w.v | 0 : w.t ? 0 : w.m | 0; if (!id) { if (!w.t) seg.push(w.x1, w.y1, w.x2, w.y2); continue; } if (pr === null) { pr = prog('muro', VS_MURO, FS_MURO); if (!pr) volta(); }
        const q = M.muroDe(id), k = q.k || 0, c = pr ? me.camada((q.tp ? 't' : 'm') + id) : -1; if (c < 0) { seg.push(w.x1, w.y1, w.x2, w.y2); continue; }
        // o mesmo sentido para os dois jeitos de riscar a parede, e o desenho corre pela posição: trechos em linha se emendam
        const vira = w.x2 < w.x1 - 1e-6 || (Math.abs(w.x2 - w.x1) < 1e-6 && w.y2 < w.y1), a = vira ? [w.x2, w.y2, w.x1, w.y1] : [w.x1, w.y1, w.x2, w.y2], C = Math.hypot(a[2] - a[0], a[3] - a[1]) || 1, u0 = ((a[0] + m.ox) * (a[2] - a[0]) + (a[1] + m.oy) * (a[3] - a[1])) / C, vid = M.ehVidro(id);
        (vid ? v : l).push(...a, c, k, u0, (q.torto ? 1 : 0) + (q.neon ? 2 : 0) + (q.acende ? 4 : 0)); if (!vid) tapa.push(...a);
      }
      const t = l.concat(v); me.muros = t.length / 8; if (!t.length) return tapa; if (!va) { va = gl.createVertexArray(); vb = gl.createBuffer(); gl.bindVertexArray(va); gl.bindBuffer(gl.ARRAY_BUFFER, vb); for (const i of [0, 1]) { gl.enableVertexAttribArray(i); gl.vertexAttribPointer(i, 4, gl.FLOAT, false, 32, i * 16); gl.vertexAttribDivisor(i, 1); } gl.bindVertexArray(null); }
      gl.bindBuffer(gl.ARRAY_BUFFER, vb); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(t), gl.DYNAMIC_DRAW); return tapa;
    };
    me.desenha = (com, w, nor) => { u.usa('muro'); u.poe({ ...com, uC: X.cor, uN: X.nor, uR: nor, uEsp: w.esp, uAlt: w.alt, uTp: com.uT || 0, uNe: chato(w.neon || ['#000000', '#000000']), uVid: VID, uEsq: ESQ }); gl.bindVertexArray(va); gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, me.muros); };
    return me;
  };

  // ---------------------------------------------------------------- na vista inclinada
  /* i: o que js/inclinado.js empresta. Os muros usam o mesmo formato de vértice de lá (11 números) e os mesmos pontos de canto. */
  M.MatInclinado = function (i) {
    const { gl, motor, eu, progs, prog, usa, poe, tex, alvo, solta, vai, cheia, limpa, niveis, vetores, GL } = i, { CAB, CAM, ALT, LUZ, VS_PAREDE, VS_TELA, FS_NADA } = GL, me = {}, mat = motor.mat, ATS = [[0, 3, 0], [1, 3, 12], [2, 2, 24], [3, 3, 32]];
    // muro de material próprio: a camada, a escala e o jeito de vestir (repetido, ou do pé ao topo) vêm de fora
    const FS_MUROI = CAB + CAM + ALT + LUZ + M.GLSL_RUIDO + `in vec3 vP,vN; in vec2 vU; in float vV; uniform sampler2DArray uMc,uMn; uniform float uCorte,uAltP,uEsc,uQn; uniform vec2 uCam; uniform int uAlto,uFl,uSem; uniform vec3 uNe[2],uTin; uniform vec2 uO;
void main(){ vec3 g=normalize(vN); bool topo=g.z>.62; float b=vP.z-alt(vP.xy); vec2 q=topo?vU/3.4:uAlto>0?vec2(vU.x/uEsc,clamp(1.-b/uAltP,.002,.998)):vec2(vU.x,-vP.z)/3.4,dx=dFdx(q),dy=dFdy(q); float cm=topo?uCam.y:uCam.x; vec4 c,n; if(topo||uAlto==0){ c=textureGrad(uMc,vec3(q,cm),dx,dy); n=textureGrad(uMn,vec3(q,cm),dx,dy); }
 // folha do pé ao topo: bem mais densa na altura que na largura. Quatro amostras na altura, para o filtro não borrar a largura junto
 else { float pv=(abs(dx.y)+abs(dy.y))*.25; dx.y*=.25; dy.y*=.25; c=vec4(0.); n=vec4(0.); for(int j=0;j<4;j++){ vec3 w=vec3(q.x,clamp(q.y+(float(j)-1.5)*pv,.002,.998),cm); c+=textureGrad(uMc,w,dx,dy)*.25; n+=textureGrad(uMn,w,dx,dy)*.25; } } n.xy=n.xy*2.-1.; if(!topo&&(uFl&8)>0){ float z=vU.x*1.9,s=.36+.34*gn(vec2(z*.7,b*2.6)+7.,5)+.12*gn(vec2(z*3.,b*8.),6)-vU.y; float k=smoothstep(.0,.02,s),bo=smoothstep(-.05,-.01,s)*(1.-k); if(s>-.06){ vec2 q2=vec2(vU.x,-vP.z)/3.4,ax=dFdx(vec2(vU.x,-vP.z))/3.4,ay=dFdy(vec2(vU.x,-vP.z))/3.4; vec4 c2=textureGrad(uMc,vec3(q2,uQn),ax,ay),n2=textureGrad(uMn,vec3(q2,uQn),ax,ay); n2.xy=n2.xy*2.-1.; c2.rgb*=.74+.26*smoothstep(.0,.10,s); c.rgb*=1.+.10*bo; c=mix(c,c2,k); n=mix(n,n2,k); } }
 // pichação: nasce do lugar na parede, por isso nunca repete. Três paletas, trechos limpos no meio
 if(!topo&&(uFl&16)>0){ vec2 g2=vec2(vU.x,b*1.15); float lm=gn(vec2(vU.x*.16,3.),uSem+51),A=.5+.72*fbg(g2*.78,2,.5,uSem+70)-.16*smoothstep(.05,-.35,lm),B=.5+.6*fbg(g2*.9+31.,2,.5,uSem+80),K=.5+.6*fbg(g2*.5+57.,2,.5,uSem+90),pw=fwidth(A)*.7; float pl=fract(sin(floor(vU.x*.23+.8*gn(vec2(vU.x*.3,9.),uSem+4))*91.7)*4375.); vec3 t1=pl<.34?vec3(1.,.20,.58):pl<.67?vec3(.16,.82,.86):vec3(.58,.88,.16),t2=pl<.34?vec3(1.,.72,.16):pl<.67?vec3(.55,.24,.92):vec3(1.,.42,.12); float bl=smoothstep(.640-pw,.640+pw,A),bo=smoothstep(.600-pw,.600+pw,A)*(1.-bl),lu=.62+.55*c.a; c.rgb=mix(c.rgb,vec3(.05,.05,.07),bo*.92); c.rgb=mix(c.rgb,mix(t1,t2,smoothstep(.64,.86,A))*lu,bl*.92); float fio=(1.-smoothstep(.012,.022+pw,abs(B-.52)))*smoothstep(.48,.58,K)*(1.-bl); c.rgb=mix(c.rgb,mix(t2,vec3(.95),.35)*lu,fio*.9); float w2=(1.-smoothstep(.008,.016+pw,abs(B-.40)))*smoothstep(.50,.42,K)*(1.-bl); c.rgb=mix(c.rgb,vec3(.93,.93,.88)*lu,w2*.8); }
 vec3 cor=c.rgb*mix(.7,1.,n.z),N; float e=0.;
 vec3 t=normalize(vec3(-g.y,g.x,0.)+vec3(1e-6,0.,0.)); if(topo) N=normalize(vec3(g.xy+n.xy*.5,g.z)); else N=normalize(g+t*n.x*.6-vec3(0.,0.,1.)*n.y*.6); float corte=smoothstep(.98,.6,uCorte); if(topo) cor=mix(cor*1.04,cor*.35+uTin*.12,corte*.8); float ao=topo?1.:mix(.45,1.,smoothstep(0.,.55,b));
 if((uFl&4)>0) e=smoothstep(.42,.70,max(c.r,max(c.g,c.b))-min(c.r,min(c.g,c.b))); if((uFl&2)>0){ vec3 ne=mix(uNe[0],uNe[1],smoothstep(-.12,.12,gn((vP.xy+uO)/7.,uSem+31))); float f=topo&&g.z>.98?1.-smoothstep(.02,.035+fwidth(vU.y),abs(vU.y)):0.; cor=mix(cor,ne,f); e=max(e,f); }
 acende(vP,cor,N,e,n.w,ao,.9,topo?.8:1.); }`;
    // céu de mentira, para o que reflete: claro no alto, nuvem larga e, de dia, o brilho do sol
    const CEU = `vec3 ceu(vec3 R,vec2 p){ float z=clamp(R.z,0.,1.); vec2 q=R.xy/(z+.35)*1.3+p*.045; float n=smoothstep(.02,.42,fbg(q,4,.55,71)); vec3 c=uCeu*mix(1.9,1.15,z); c+=(uCeu*1.2+uSol*.42)*n*.8; return c+uSol*pow(max(0.,dot(R,uL)),120.)*2.5; }
`;
    // vidraça: vN.xy a normal, vN.z o jeito; vU.x ao longo da parede e vU.y a altura relativa
    const FS_VIDRACA = CAB + CAM + ALT + LUZ + M.GLSL_RUIDO + VIDRO + CEU + `in vec3 vP,vN; in vec2 vU; in float vV; uniform sampler2D uFu; uniform vec2 uTl; uniform float uTp,uAltP;
void main(){ int k=int(vN.z+.5); vec3 n=normalize(vec3(vN.xy,0.)),V=normalize(vP-olho()); if(dot(V,n)>0.) n=-n; float b=vP.z-alt(vP.xy),dq=length(fwidth(vec2(vU.x,vP.z))),em,bo; vec2 de; vec4 w=vidro(k,vec2(vU.x,b),uAltP*.93,dq,uTp,em,de,bo); float de_=texture(uMk,vP.xy/uM).g,so=sombra(vP,n); vec3 sol=mix(uSol,uSolD,de_),ce=mix(uCeu,uCeuD,de_); vec2 uv=gl_FragCoord.xy/uTl;
 vec3 la=texture(uLm,vP.xy/uM).rgb; la/=1.+max(la.r,max(la.g,la.b))*.55; vec3 lz=ce*.85+sol*so*(.25+.35*abs(dot(n,uL)))+la*mix(uLamp,uLampD,de_)*.9; vec3 c=pow(max(w.rgb,0.),vec3(2.2))*lz; float a=w.a;
 if(k==3) c+=pow(w.rgb,vec3(2.2))*(1.-smoothstep(.98,1.,a))*(sol*.55+ce*.5)*step(.1,max(w.r,max(w.g,w.b))); if(em>0.) c=c*.2+pow(w.rgb,vec3(1.8))*em*uEm*1.25;
 bool copia=bo>0.||dot(de,de)>0.; if(bo>0.){ vec3 f=vec3(0.); float gr=.55+.9*sv(floor(vP.xy*90.)+floor(vP.z*90.)); for(int j=0;j<8;j++){ float t=float(j)*.785+ign()*.8; f+=textureLod(uFu,uv+vec2(cos(t),sin(t)*1.6)*(j%2==0?.012:.006)*gr,3.).rgb; } c=mix(f/8.*mix(vec3(1.),w.rgb,.4),c,a); a=1.; } else if(copia){ c=mix(textureLod(uFu,uv+de,0.).rgb,c,a); a=1.; } else c*=a;
 // reflexo: mais forte de raspão, e em faixas oblíquas que andam quando a câmera gira. A cor sai já multiplicada pelo quanto tapa
 if(a>.001){ vec3 R=reflect(V,n); R.z=abs(R.z)*.8+.12; float fr=pow(1.-abs(dot(V,n)),3.),fo=k==9?.42:k==8?.26:k==2||k==5?.05:k==3?.10:.13; float fa=fract((vU.x*.55+b*.62+dot(V.xy,vec2(-n.y,n.x))*2.2)*.8); float ri=smoothstep(.10,.16,fa)*(1.-smoothstep(.30,.36,fa))+.6*smoothstep(.42,.45,fa)*(1.-smoothstep(.49,.52,fa)); float f=clamp((fo+fr*.7)*(.45+.75*ri),0.,.85)*(1.-.7*de_); c=c*(1.-f*.6)+ceu(R,vP.xy)*f; a+=(1.-a)*f*.55; }
 o0=vec4(clamp(c,0.,60.),a); o1=vec4(0.,0.,0.,a); }`;
    // lâmina de espelho e de metal: o reflexo já foi desenhado, na mesma posição de tela
    const FS_LAMINA = CAB + CAM + ALT + LUZ + M.GLSL_RUIDO + CEU + `in vec3 vP,vN; in vec2 vU; in float vV; uniform sampler2D uRf; uniform vec2 uTl; uniform int uTemR; uniform float uAltP;
void main(){ int k=int(vN.z+.5); vec3 n=normalize(vec3(vN.xy,0.)),V=normalize(vP-olho()),R=reflect(V,n); float b=vP.z-alt(vP.xy); vec2 uv=gl_FragCoord.xy/uTl; float ex=(.5-abs(fract(vU.x/1.5)-.5))*1.5,ey=min(vU.y,1.-vU.y)*uAltP,eb=min(ex,ey),bi=k==6?1.-smoothstep(.07,.07+fwidth(eb),eb):0.; uv+=bi*(ex<ey?vec2(fract(vU.x/1.5)<.5?-.014:.014,0.):vec2(0.,vU.y<.5?.02:-.02)); vec3 c; if(uTemR>0){ if(k==6) c=textureLod(uRf,uv,0.).rgb; else { c=vec3(0.); for(int j=0;j<8;j++){ float t=float(j)*.785+ign()*.8; c+=textureLod(uRf,uv+vec2(cos(t)*.004,sin(t)*.016),2.5).rgb; } c/=8.; } } else { R.z=abs(R.z)*.7+.1; c=ceu(R,vP.xy)*.55; }
 float fr=pow(1.-abs(dot(V,n)),4.); vec3 ti=k==6?vec3(.70,.82,.88)*(1.+.30*bi):vec3(.70,.74,.78); if(k==7) ti*=.86+.22*vn(vec2(vU.x*3.,vP.z*220.),4096,9); c*=mix(ti,vec3(1.),fr); float so=sombra(vP,n); c+=uSol*so*max(0.,dot(n,uL))*(k==6?.03:.16)+uCeu*.05; float fa=fract((vU.x*.5+b*.6+dot(V.xy,vec2(-n.y,n.x))*2.)*.7); c+=(uCeu*.35+uSol*.06)*smoothstep(.1,.16,fa)*(1.-smoothstep(.26,.32,fa))*(k==6?.35:.6); if(k==6){ float fi=(1.-smoothstep(.008,.010+fwidth(eb),abs(eb-.07))); c+=(uCeu*.55+uSol*.10)*fi; c*=1.-.6*(1.-smoothstep(.006,.008+fwidth(ex),ex)); } c*=mix(.72,1.,smoothstep(0.,.05,vU.y)*smoothstep(1.,.96,vU.y)); o0=vec4(clamp(c,0.,60.),0.); o1=vec4(n.xy,0.,.9); }`;
    // vitral ao sol: a mesma vidraça deitada no chão pela direção da luz, filtrando a cor do que já está lá
    const VS_MANCHA = CAB + CAM + ALT + `layout(location=0) in vec3 aP; layout(location=1) in vec3 aN; layout(location=2) in vec2 aU; layout(location=3) in vec3 aQ; uniform vec3 uL; uniform float uAltP,uCorte; out vec3 vP; out vec2 vU; flat out vec2 vN;
void main(){ float z=aP.z<3.?uAltP*uCorte*.94:aQ.z; vec2 p=aP.xy-uL.xy/max(uL.z,.25)*z; vP=vec3(aP.xy,alt(aQ.xy)+z); vU=vec2(aU.x,z); vN=aN.xy; gl_Position=proj(vec3(p,alt(p)+.012)); gl_Position.z-=.0006*gl_Position.w; }`;
    const FS_MANCHA = CAB + CAM + ALT + LUZ + VIDRO + `in vec3 vP; in vec2 vU; flat in vec2 vN; uniform float uAltP; void main(){ float em,bo; vec2 de; vec4 w=vidro(3,vU,uAltP*.93,.03,0.,em,de,bo); float so=sombra(vP,vec3(vN,0.)*sign(dot(vN,uL.xy)))*smoothstep(.02,.2,max(uSol.r,uSol.g)); o0=vec4(mix(vec3(1.),pow(w.rgb,vec3(1.6))*2.1+.06,so*.9),1.); o1=vec4(1.); }`;
    const KP = gl.getExtension('KHR_parallel_shader_compile'), pr = (n, vs, fs) => { if (!progs[n]) prog(n, vs, fs); const q = progs[n]; if (q.u || motor.mat.forcado() || !KP || gl.getProgramParameter(q.p, KP.COMPLETION_STATUS_KHR)) return true; mat.volta(); return false; };

    // ---------- malha
    /* Vidro e muro cheio não se misturam no canto: cada um fecha o seu lado. Aqui o nó que tem os dois vira dois nós no mesmo lugar. */
    me.parte = (nos, arestas) => {
      if (!arestas.some(s => !s.w && M.ehVidro(s.m))) return; const vid = s => !s.w && M.ehVidro(s.m); for (const n of nos.slice()) { const v = n.l.filter(vid); if (!v.length || v.length === n.l.length) continue; n.l = n.l.filter(s => !vid(s)); const k = { x: n.x, y: n.y, l: v, i: nos.length, junto: true }; nos.push(k); for (const s of v) { if (s.a === n) s.a = k; else s.b = k; } }
    };
    // a face de fora: este lado é rua e o outro é cômodo (piso no chão)
    const piso = (m, x, y) => Math.max(M.canalEm(m, 'piso', x, y), M.canalEm(m, 'piso2', x, y)) > .4;
    me.rua = (m, a, b, nx, ny) => { const x = (a.x + b.x) / 2, y = (a.y + b.y) / 2; return !piso(m, x + nx * .55, y + ny * .55) && piso(m, x - nx * .55, y - ny * .55); };
    me.lados = (m, w) => { const q = M.muroDe(w.m); if (!q || !q.fora) return ''; const C = Math.hypot(w.x2 - w.x1, w.y2 - w.y1) || 1, nx = (w.y1 - w.y2) / C * .55, ny = (w.x2 - w.x1) / C * .55, x = (w.x1 + w.x2) / 2, y = (w.y1 + w.y2) / 2; return ' ' + +piso(m, x + nx, y + ny) + +piso(m, x - nx, y - ny); };
    // quina: 0 na ponta e onde a parede dobra, 1 onde ela segue reta
    me.canto = (n, s) => { const o = n.par.get(s); if (!o) return 0; const p = n.d.get(s), q = n.d.get(o); return p.x * q.x + p.y * q.y < -.9 ? 1 : 0; };
    me.sacos = () => {
      const S = new Map(), eu2 = { S, vid: [], esp: [], man: [] }, saco = eu2.saco = m => { let V = S.get(m); if (!V) S.set(m, V = []); return V; };
      const quad = (V, P, N, U, Q) => { for (const k of [0, 1, 2, 0, 2, 3]) V.push(P[k][0], P[k][1], P[k][2], ...(N[k] || N[0]), U[k][0], U[k][1], Q[k][0], Q[k][1], Q[k][2] || 0); }, K = [0, 0, 1], postes = new Set();
      // montante: um pau de pé do chão ao alto (z0, z1: códigos de altura de VS_PAREDE)
      const poste = (V, x, y, dx, dy, r, z0, z1, h0 = 0, h1 = 0) => { const c = [[-r, -r], [r, -r], [r, r], [-r, r]].map(([a, b]) => [x + dx * a - dy * b, y + dy * a + dx * b]), Q0 = [x, y, h0], Q1 = [x, y, h1]; for (let j = 0; j < 4; j++) { const a = c[j], b = c[(j + 1) % 4], nx = b[1] - a[1], ny = a[0] - b[0], L = Math.hypot(nx, ny); quad(V, [[...a, z1], [...b, z1], [...b, z0], [...a, z0]], [[nx / L, ny / L, 0]], [[-r, 0], [r, 0], [r, 1], [-r, 1]], [Q1, Q1, Q0, Q0]); } quad(V, [[...c[0], z1], [...c[1], z1], [...c[2], z1], [...c[3], z1]], [K], [[-r, -r], [r, -r], [r, r], [-r, r]], [Q1, Q1, Q1, Q1]); };
      const reta = (n, s) => { const o = n.par.get(s); return o && o.m === s.m; };
      eu2.vidraca = (s, e) => {
        const q = M.muroDe(s.m), V = saco(s.m), { a, b } = s, A = a.d.get(s), B = b.d.get(s), r = Math.min(q.gr, e), ab = [A.e, B.d], ad = [A.d, B.e], [u, v] = s.u, em = (n, m, k, z) => [n.x + m[0] * k, n.y + m[1] * k, z], pe = q.pe, Qa = [a.x, a.y, pe], Qb = [b.x, b.y, pe];
        for (const [m, sn] of [[ab, 1], [ad, -1]]) { const N = [-A.y * sn, A.x * sn, 0], lado = (z0, z1) => quad(V, [em(a, m[0], r, z0), em(b, m[1], r, z0), em(b, m[1], r, z1), em(a, m[0], r, z1)], [N], [[u, 0], [v, 0], [v, 1], [u, 1]], [Qa, Qb, Qb, Qa]); lado(.8, -.4); lado(7, -1); }
        // um fio mais baixo que o muro cheio: onde os dois se encostam, o alto de um não briga com o do outro
        for (const [z, n] of [[.8, 1], [-.4, -1], [7, 1]]) quad(V, [em(a, ab[0], r, z), em(b, ab[1], r, z), em(b, ad[1], r, z), em(a, ad[0], r, z)], [[0, 0, n]], [[u, r], [v, r], [v, -r], [u, -r]], [Qa, Qb, Qb, Qa]);
        for (const [n, d, w] of [[a, A, u], [b, B, v]]) { const k = n.i + '_' + s.m; if (postes.has(k) || (reta(n, s) && Math.abs(w / q.vao - Math.round(w / q.vao)) > .26 / q.vao)) continue; postes.add(k); poste(V, n.x, n.y, d.x, d.y, r * 1.15, -1, -.4); }
        // ponta solta: tampa os dois trilhos
        for (const [n, m1, m2, Q] of [[a, ab[0], ad[0], Qa], [b, ab[1], ad[1], Qb]]) if (n.l.length === 1) { const p = n.d.get(s); for (const [z0, z1] of [[.8, -.4], [7, -1]]) quad(V, [em(n, m1, r, z0), em(n, m2, r, z0), em(n, m2, r, z1), em(n, m1, r, z1)], [[-p.x, -p.y, 0]], [[-r, 0], [r, 0], [r, .1], [-r, .1]], [Q, Q, Q, Q]); }
        eu2.lamina(eu2.vid, a, b, [-A.y, A.x], q.k, u, v, 7, -.4, pe, 0);
      };
      eu2.lamina = (L, a, b, N, k, u, v, z0, z1, h0, h1) => { const V = [], Q = (n, h) => [n.x, n.y, h]; quad(V, [[a.x, a.y, z1], [b.x, b.y, z1], [b.x, b.y, z0], [a.x, a.y, z0]], [[N[0], N[1], k]], [[u, 1], [v, 1], [v, 0], [u, 0]], [Q(a, h1), Q(b, h1), Q(b, h0), Q(a, h0)]); L.push({ x: (a.x + b.x) / 2, y: (a.y + b.y) / 2, k, V }); };
      // janela com vidro escolhido: caixilho em cruz e a lâmina, no vão que já existe
      eu2.janela = (s, f) => {
        const q = M.muroDe(s.v), V = saco(s.v), { a, b } = s, d = a.d.get(s), [u, v] = s.u, C = Math.hypot(b.x - a.x, b.y - a.y), P = t => ({ x: M.mis(a.x, b.x, t), y: M.mis(a.y, b.y, t) }), h0 = .47, h1 = f - .02, r = .028;
        for (const t of [.03 / C, .5, 1 - .03 / C]) { const p = P(t); poste(V, p.x, p.y, d.x, d.y, r, 7, 4, h0, h1); }
        for (const [y0, y1] of [[h0, h0 + .045], [(h0 + h1) / 2 - .02, (h0 + h1) / 2 + .02], [h1 - .045, h1]]) for (const sn of [1, -1]) { const nx = -d.y * sn, ny = d.x * sn, o = [nx * r, ny * r], z = y0 === h0 ? 7 : 4, p = n => [n.x + o[0], n.y + o[1]]; quad(V, [[...p(a), z], [...p(b), z], [...p(b), z], [...p(a), z]], [[nx, ny, 0]], [[u, 0], [v, 0], [v, .1], [u, .1]], [[a.x, a.y, y1], [b.x, b.y, y1], [b.x, b.y, y0], [a.x, a.y, y0]]); if (sn > 0) for (const [h, n] of [[y1, 1], [y0, -1]]) quad(V, [[a.x - o[0], a.y - o[1], z], [b.x - o[0], b.y - o[1], z], [b.x + o[0], b.y + o[1], z], [a.x + o[0], a.y + o[1], z]], [[0, 0, n]], [[u, -r], [v, -r], [v, r], [u, r]], [[a.x, a.y, h], [b.x, b.y, h], [b.x, b.y, h], [a.x, a.y, h]]); }
        eu2.lamina(eu2.vid, a, b, [-d.y, d.x], q.k, u, v, 7, 4, h0, h1);
      };
      // espelho: uma lâmina de cada lado, um fio para fora do muro
      eu2.espelho = (s, e) => {
        const { a, b } = s, A = a.d.get(s), B = b.d.get(s), k = M.jeitoMuro(s.m), r = (e + .006) / e, [u, v] = s.u, pe = k === 6 ? .13 : .06; if (k !== 6 && k !== 7) return; for (const [m0, m1, sn] of [[A.e, B.d, 1], [A.d, B.e, -1]]) { const N = [-A.y * sn, A.x * sn], p = (n, m) => ({ x: n.x + m[0] * e * r, y: n.y + m[1] * e * r }), P = p(a, m0), R = p(b, m1), V = []; quad(V, [[P.x, P.y, -.4], [R.x, R.y, -.4], [R.x, R.y, 7], [P.x, P.y, 7]], [[N[0], N[1], k]], [[u, 1], [v, 1], [v, 0], [u, 0]], [[a.x, a.y, 0], [b.x, b.y, 0], [b.x, b.y, pe], [a.x, a.y, pe]]); eu2.esp.push({ N, d: N[0] * P.x + N[1] * P.y, C: Math.hypot(R.x - P.x, R.y - P.y), a: P, b: R, k, V }); }
      };
      return eu2;
    };
    // um buffer por material, refeito quando a planta muda
    const troca = (h, V) => { gl.bindVertexArray(null); gl.bindBuffer(gl.ARRAY_BUFFER, h.b); gl.bufferData(gl.ARRAY_BUFFER, V, gl.DYNAMIC_DRAW); h.n = V.length / 11; };
    me.sobe = s => {
      const D = i.dados(); s.fora = [...s.S.keys()].some(k => (M.muroDe(k) || {}).fora); D.mm = D.mm || new Map(); for (const h of D.mm.values()) h.n = 0; for (const [m, V] of s.S) { if (!V.length) continue; const F = new Float32Array(V), h = D.mm.get(m); if (h) troca(h, F); else D.mm.set(m, vetores(F, 44, ATS)); }
      D.vid = s.vid; D.man = s.vid.filter(v => v.k === 3); D.manSuja = true; const G = new Map(); for (const e of s.esp) { const k = Math.round(e.N[0] * 200) + '_' + Math.round(e.N[1] * 200) + '_' + Math.round(e.d * 50); let g = G.get(k); if (!g) G.set(k, g = { N: e.N, d: e.d, l: [] }); g.l.push(e); } D.esp = [...G.values()]; const V = []; for (const g of D.esp) { g.o = V.length / 11; for (const e of g.l) V.push(...e.V); g.n = V.length / 11 - g.o; } D.espN = V.length / 11; if (V.length) { const F = new Float32Array(V); if (D.espB) troca(D.espB, F); else D.espB = vetores(F, 44, ATS); }
    };
    // assa as camadas antes de abrir qualquer passe: no meio de um, trocar de alvo estragaria o quadro
    const tem = ch => { const k = mat.pilha().onde.get(ch); return k === undefined ? -1 : k; }; me.prepara = () => { const D = i.dados(); if (!D || !D.mm) return; for (const [m, h] of D.mm) if (h.n) { const q = M.muroDe(m); mat.camada('m' + (q.base || m)); if (q.quina) mat.camada('m' + q.quina); if (M.muroDe(m).tp) mat.camada('t' + m); } };
    // ---------- desenho
    me.muros = (com, s) => {
      const D = i.dados(); if (!D.mm) return 0; let t = 0; const w = D.T.parede, X = mat.pilha(), ok = pr('muroI', VS_PAREDE, FS_MUROI) & (s ? pr('muroIS', VS_PAREDE, FS_NADA) : 1); let ult = '';
      for (const [m, h] of D.mm) { if (!h.n) continue; const q = M.muroDe(m), c = ok && (!q.quina || tem('m' + q.quina) >= 0) ? tem('m' + (q.base || m)) : -1, tp = c < 0 ? -1 : q.tp ? tem('t' + m) : c, n = c < 0 || tp < 0 ? 'parede' : 'muroI', cru = n === 'parede'; if (ult !== n) { ult = n; usa(n + s); poe({ ...com, uAltP: w.alt, uCorte: eu.corte, uNe: chato(w.neon || ['#000000', '#000000']), uNeon: 0, uTin: M.hex(D.T.arte.tinta), uVer: i.VERGA() }); } poe(cru ? { uMc: com.uMc, uMn: com.uMn } : { uMc: X.cor, uMn: X.nor, uCam: [c, tp], uAlto: q.alto ? 1 : 0, uEsc: q.e || 3.4, uFl: (q.neon ? 2 : 0) + (q.acende ? 4 : 0) + (q.quina ? 8 : 0) + (q.pixa ? 16 : 0), uQn: q.quina ? tem('m' + q.quina) : 0 }); gl.bindVertexArray(h.v); gl.drawArrays(gl.TRIANGLES, 0, h.n); t += h.n / 3; }
      return t;
    };
    /* espelho: a cena de novo, com a câmera virada para o outro lado do plano. Só os planos de frente que mais aparecem, e em placa simples nenhum: ali o espelho devolve o céu */
    const RF = []; me.reflexos = (luz, c, l, a, cena) => {
      const D = i.dados(); me.planos = []; if (!D.espN) return; const max = motor.leve || motor.nivel ? 0 : 2, e = [0, 1, 2].map(k => c.t[k] - c.f[k] * c.d), L = []; for (const g of D.esp) { const fr = g.N[0] * e[0] + g.N[1] * e[1] - g.d; if (fr <= .05) continue; let ar = 0; for (const q of g.l) { const p = c.proj([q.a.x, q.a.y, .6]), r = c.proj([q.b.x, q.b.y, .6]), dentro = [p, r].some(z => z[0] > -60 && z[1] > -60 && z[0] < c.l + 60 && z[1] < c.a + 60); if (dentro) ar += Math.hypot(p[0] - r[0], p[1] - r[1]) * (q.k === 6 ? 1 : .6) * fr / Math.hypot(fr, e[2]); } if (ar > 24) L.push([ar, g]); }
      L.sort((x, y) => y[0] - x[0]); const pl = L.slice(0, max); if (!pl.length || !pr('lamina', VS_PAREDE, FS_LAMINA)) return; const esc = pl.length > 1 ? .5 : .7, rl = Math.max(2, Math.round(l * esc)), ra = Math.max(2, Math.round(a * esc));
      pl.forEach(([, g], k) => {
        let R = RF[k]; if (!R || R.l !== rl || R.a !== ra) { solta(R); R = RF[k] = alvo([tex(rl, ra, gl.RGBA16F, { niv: Math.min(5, niveis(rl, ra)) }), tex(rl, ra, gl.RGBA8)], tex(rl, ra, gl.DEPTH_COMPONENT24, { perto: true })); } const N = [g.N[0], g.N[1], 0], vira = v => { const d = 2 * (v[0] * N[0] + v[1] * N[1]); return [v[0] - d * N[0], v[1] - d * N[1], v[2]]; }, t = vira(c.t); t[0] += 2 * g.d * N[0]; t[1] += 2 * g.d * N[1];
        limpa(); vai(R); gl.enable(gl.DEPTH_TEST); gl.depthFunc(gl.LEQUAL); const ce = luz.uCeu.map(x => x * .55); gl.clearBufferfv(gl.COLOR, 0, [...ce, 0]); gl.clearBufferfv(gl.COLOR, 1, [0, 0, 0, 0]); gl.clearBufferfv(gl.DEPTH, 0, [1]); const c2 = { r: vira(c.r), u: vira(c.u), f: vira(c.f), t }, pj = p => { const q = [p[0] - t[0], p[1] - t[1], p[2] - t[2]], z = b => q[0] * b[0] + q[1] * b[1] + q[2] * b[2], w = z(c2.f) + c.d; return [(z(c2.r) / (w * c.tan * c.asp) * .5 + .5) * c.l, (.5 - z(c2.u) / (w * c.tan) * .5) * c.a, w]; };
        cena({ ...luz, uCr: c2.r, uCu: c2.u, uCf: c2.f, uCt: t, uPl: [N[0], N[1], g.d + .004, .5], refl: true, z: luz.z * .7, perto: (x, y) => luz.z * .7 * c.d / Math.max(1, pj([x, y, 0])[2]), ve: (x, y, r) => { if (N[0] * x + N[1] * y - g.d < -r * 1.5) return false; for (const h of [0, 3]) { const p = pj([x, y, h]), q = r * luz.z * 1.3 * c.d / Math.max(1, p[2]); if (p[2] > 0 && p[0] > -q && p[1] > -q && p[0] < c.l + q && p[1] < c.a + q) return true; } return false; } }, false);
        limpa(); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, R.ts[0].t); gl.generateMipmap(gl.TEXTURE_2D); me.planos.push([g, R]);
      });
    };
    const comum = (luz, D) => ({ ...luz, uPl: [0, 0, 0, 0], uAlt: D.alt, uAg: D.ag, uM: [D.m.larg, D.m.alt], uMk: luz.de.masc, uAltP: D.T.parede.alt, uCorte: eu.corte, uSo: 0 });
    me.espelhos = (luz, c) => { const D = i.dados(); if (!D.espN || !pr('lamina', VS_PAREDE, FS_LAMINA)) return; const Q = gl.getParameter(gl.VIEWPORT), nada = me.branco || (me.branco = tex(1, 1, gl.RGBA8)); /* antes de ligar as outras: criar textura solta a que estava ligada */ usa('lamina'); poe({ ...comum(luz, D), uTl: [Q[2], Q[3]] }); for (const g of D.esp) { const p = me.planos.find(z => z[0] === g); poe({ uTemR: p ? 1 : 0, uRf: p ? p[1].ts[0] : nada }); gl.bindVertexArray(D.espB.v); gl.drawArrays(gl.TRIANGLES, g.o, g.n); } gl.bindVertexArray(null); };
    /* vidro: depois de tudo o que é cheio, do mais longe para o mais perto. O que está atrás é copiado antes, menor e com versões borradas, para o fosco e o rachado */
    me.ordem = () => me.ult || []; let FU = null; const bufV = gl.createBuffer(); let vaoV = null, F = new Float32Array(66 * 64);
    const envia = l => { if (F.length < l.length * 66) F = new Float32Array(l.length * 99); l.forEach((v, k) => F.set(v.V, k * 66)); if (!vaoV) { vaoV = gl.createVertexArray(); gl.bindVertexArray(vaoV); gl.bindBuffer(gl.ARRAY_BUFFER, bufV); ATS.forEach(([p, n, o]) => { gl.enableVertexAttribArray(p); gl.vertexAttribPointer(p, n, gl.FLOAT, false, 44, o); }); } gl.bindVertexArray(vaoV); gl.bindBuffer(gl.ARRAY_BUFFER, bufV); gl.bufferData(gl.ARRAY_BUFFER, F.subarray(0, l.length * 66), gl.DYNAMIC_DRAW); };
    me.vidros = (luz, Q, c, op, desce) => {
      const D = i.dados(); me.nVidros = 0; if (!D.vid || !D.vid.length) return; const l = D.vid.filter(v => luz.ve(v.x, v.y, 1)); if (!l.length) return; if (!pr('vidraca', VS_PAREDE, FS_VIDRACA)) return; const f = c.f; for (const v of l) v.p = (v.x - c.t[0]) * f[0] + (v.y - c.t[1]) * f[1]; l.sort((x, y) => y.p - x.p); me.nVidros = l.length; me.ult = l.map(v => v.p); const com = comum(luz, D), T = [Q.l, Q.a], alv = () => { vai(Q.ms || Q.cena); gl.enable(gl.DEPTH_TEST); gl.depthFunc(gl.LEQUAL); gl.depthMask(false); gl.enable(gl.BLEND); gl.blendEquation(gl.FUNC_ADD); };
      // sol pelo vitral
      const mn = l.filter(v => v.k === 3); if (mn.length && luz.uL[2] > .05 && pr('mancha', VS_MANCHA, FS_MANCHA)) { limpa(); alv(); gl.blendFuncSeparate(gl.DST_COLOR, gl.ZERO, gl.ZERO, gl.ONE); usa('mancha'); poe(com); envia(mn); gl.drawArrays(gl.TRIANGLES, 0, mn.length * 6); limpa(); if (Q.ms && l.some(v => v.k === 2 || v.k === 4)) desce(Q); }
      if (l.some(v => v.k === 2 || v.k === 4)) { const h = [Math.ceil(Q.l / 2), Math.ceil(Q.a / 2)]; if (!FU || FU.l !== h[0] || FU.a !== h[1]) { solta(FU); FU = alvo([tex(...h, gl.RGBA16F, { niv: Math.min(5, niveis(...h)) })]); } if (pr('meia', VS_TELA, CAB + 'uniform sampler2D uX; out vec4 o; void main(){ vec2 T=vec2(textureSize(uX,0)); o=textureLod(uX,gl_FragCoord.xy*2./T,0.); }')) { limpa(); vai(FU); usa('meia'); poe({ uX: Q.cena.ts[0] }); cheia(); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, FU.ts[0].t); gl.generateMipmap(gl.TEXTURE_2D); } }
      alv(); gl.blendFuncSeparate(gl.ONE, gl.ONE_MINUS_SRC_ALPHA, gl.ZERO, gl.ONE); usa('vidraca'); poe({ ...com, uFu: FU ? FU.ts[0] : (me.branco || (me.branco = tex(1, 1, gl.RGBA8))), uTl: T, uTp: op.tempo || 0 }); envia(l); gl.drawArrays(gl.TRIANGLES, 0, l.length * 6); gl.bindVertexArray(null); limpa(); desce(Q);
    };
    return me;
  };
})(window.M);
