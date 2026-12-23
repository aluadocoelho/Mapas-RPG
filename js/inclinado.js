/* Vista inclinada do mapa: a mesma altura, a mesma luz e as mesmas tintas do motor, agora em três dimensões.
   Usa o mesmo contexto WebGL2 do motor. O chão já pintado sai dele em blocos (motor.tintas) e veste uma malha; o resto nasce aqui.
   As peças são malhas feitas pelas receitas do Blender (oficina/modelos.py, pacotes em modelos/). A que faltar é erguida pela folha de relevo.
   Mundo: x para a direita, y para baixo (como no mapa), z para o céu. 1 = um quadrado. */
(function (M) {
  'use strict';
  const CAB = `#version 300 es
precision highp float; precision highp int; precision highp sampler2D; precision highp sampler2DArray; precision highp sampler2DShadow;
`;
  const VS_TELA = `#version 300 es
void main(){ vec2 p=vec2((gl_VertexID<<1)&2,gl_VertexID&2); gl_Position=vec4(p*2.-1.,0.,1.); }`;
  // câmera sem matriz: base (direita, cima, frente) em torno do alvo
  const CAM = `uniform vec3 uCr,uCu,uCf,uCt; uniform vec4 uCp; uniform vec2 uCn; uniform vec4 uCs; // uCp: distância, tangente, proporção
vec4 proj(vec3 p){ p-=uCt; float w=dot(p,uCf)+uCp.x; return vec4(vec2(dot(p,uCr)/(uCp.y*uCp.z),dot(p,uCu)/uCp.y)*uCs.xy+uCs.zw*w,(w*(uCn.y+uCn.x)-2.*uCn.y*uCn.x)/(uCn.y-uCn.x),w); }
vec3 olho(){ return uCt-uCf*uCp.x; }
vec3 mundo(vec2 uv,float dz){ float w=uCn.x*uCn.y/(uCn.y-dz*(uCn.y-uCn.x)); vec2 q=(uv*2.-1.-uCs.zw)/uCs.xy*w*uCp.y; return uCt+uCr*q.x*uCp.z+uCu*q.y+uCf*(w-uCp.x); }
`;
  const ALT = `uniform sampler2D uAlt,uAg; uniform vec2 uM;
float alt(vec2 p){ vec2 uv=p/uM; float a=texture(uAg,uv).a; return texture(uAlt,uv).r+smoothstep(.34,.6,a)*.34-.13*smoothstep(.36,.52,a); }
`;
  // luz comum a chão, parede e peça
  const LUZ = `uniform vec3 uL,uSol,uCeu,uSolD,uCeuD; uniform float uLamp,uLampD,uEm; uniform sampler2D uMk; uniform mat4 uSM; uniform sampler2DShadow uSh; uniform sampler2D uLm,uLd; uniform float uPx;
layout(location=0) out vec4 o0; layout(location=1) out vec4 o1;
float ign(){ return fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715)))); }
float sombra(vec3 p,vec3 n){ vec3 q=(uSM*vec4(p+n*.035+uL*.03,1.)).xyz*.5+.5; if(q.x<0.||q.y<0.||q.x>1.||q.y>1.) return 1.; float a=ign()*6.283,s=0.; for(int k=0;k<9;k++){ float r=sqrt((float(k)+.5)/9.)*uPx,t=a+float(k)*2.39996; s+=texture(uSh,vec3(q.xy+vec2(cos(t),sin(t))*r,q.z-.0006)); } return s/9.; }
void acende(vec3 p,vec3 c,vec3 n,float em,float gl,float ao,float tinta,float alcance){ vec3 cor=pow(max(c,0.),vec3(2.2)); float nl=max(0.,dot(n,uL)),de=texture(uMk,p.xy/uM).g; vec3 sol=mix(uSol,uSolD,de),ceu=mix(uCeu,uCeuD,de); float so=nl>0.?sombra(p,n):0.;
 vec2 uv=(p.xy+n.xy*.2)/uM; vec3 la=texture(uLm,uv).rgb; vec4 ld=texture(uLd,uv); la/=1.+max(la.r,max(la.g,la.b))*.55; vec3 di=normalize(vec3(ld.xy/max(ld.w,.001),.75)); la*=(.40+.60*max(0.,dot(n,di)))*alcance;
 vec3 am=ceu*(.66+.34*n.z-.12*(n.x+n.y)*max(n.z,0.))*ao+sol*uL.z*vec3(.21,.18,.125)*(1.-max(n.z,0.))*ao; /* o chão ao sol clareia as fachadas */ vec3 v=cor*(sol*nl*so+am+la*mix(uLamp,uLampD,de)*mix(.6,1.,ao)*1.15);
 vec3 hv=normalize(uL-uCf); v+=sol*pow(max(0.,dot(n,hv)),mix(12.,90.,gl))*gl*so*.5; v+=pow(max(c,0.),vec3(1.8))*em*uEm; o0=vec4(min(max(v,0.),60.),clamp(em,0.,1.)); o1=vec4(n.x==n.x?n.xy:vec2(0.),gl,tinta); }
`;
  // ---------------------------------------------------------------- captura do chão que o motor pintou
  const FS_CHAO = CAB + `uniform sampler2D uG0,uG1,uG2; uniform vec2 uDe; layout(location=0) out vec4 a; layout(location=1) out vec4 b;
void main(){ ivec2 p=ivec2(gl_FragCoord.xy-uDe); vec4 g=texelFetch(uG0,p,0),n=texelFetch(uG1,p,0),e=texelFetch(uG2,p,0); a=vec4(g.rgb,e.r); b=vec4(n.xy*.5+.5,e.g,e.b); }`;
  // rascunho: a mesma captura, esticada
  const FS_CHAOB = CAB + `uniform sampler2D uG0,uG1,uG2; uniform vec2 uDe,uE; layout(location=0) out vec4 a; layout(location=1) out vec4 b;
void main(){ vec2 p=(gl_FragCoord.xy-uDe)*uE; vec4 g=texture(uG0,p),n=texture(uG1,p),e=texture(uG2,p); a=vec4(g.rgb,e.r); b=vec4(n.xy*.5+.5,e.g,e.b); }`;
  const FS_TOTAL = CAB + `uniform sampler2D uG1; out vec4 o; void main(){ o=vec4(texelFetch(uG1,ivec2(gl_FragCoord.xy),0).z); }`;
  const FS_PACOTE = CAB + `uniform sampler2D uX; uniform vec2 uM; out vec4 o; void main(){ vec4 s; vec2 p=floor(gl_FragCoord.xy); for(int k=0;k<4;k++){ ivec2 q=ivec2(p.x*4.+float(k),p.y)*2,T=textureSize(uX,0); if(T.x<int(uM.x)*2) s[k]=texelFetch(uX,q/2,0).r; else s[k]=(texelFetch(uX,q,0).r+texelFetch(uX,q+ivec2(1,0),0).r+texelFetch(uX,q+ivec2(0,1),0).r+texelFetch(uX,q+ivec2(1),0).r)*.25; } o=s; }`;
  const FS_LISO = CAB + `uniform sampler2D uX; out vec4 o; void main(){ ivec2 q=ivec2(gl_FragCoord.xy)*2; o=vec4((texelFetch(uX,q,0).r+texelFetch(uX,q+ivec2(1,0),0).r+texelFetch(uX,q+ivec2(0,1),0).r+texelFetch(uX,q+ivec2(1),0).r)*.25); }`;
  const VS_LUZ = `#version 300 es
precision highp float; layout(location=0) in vec4 aP; layout(location=1) in vec4 aC; uniform vec2 uM; out vec2 vP; flat out vec4 vL,vC;
void main(){ vec2 q=vec2(gl_VertexID&1,gl_VertexID>>1)*2.-1.; vP=aP.xy+q*aP.z; vL=aP; vC=aC; gl_Position=vec4(vP/uM*2.-1.,0.,1.); }`;
  const FS_LUZ = CAB + `in vec2 vP; flat in vec4 vL,vC; uniform sampler2D uHt; uniform vec2 uM; layout(location=0) out vec4 o; layout(location=1) out vec4 d1;
void main(){ vec2 d=vL.xy-vP; float r=length(d)/vL.z; if(r>1.) discard; float f=1.-r*r; f=f*f/(1.+r*r*9.); float b=1.,h0=textureLod(uHt,vP/uM,0.).r,l=length(d); for(int k=0;k<22;k++){ float t=(float(k)+.5)/22.; if(l*(1.-t)<vC.a) break; float H=textureLod(uHt,(vP+d*t)/uM,0.).r; b=min(b,1.-clamp((H-mix(min(h0,1.),vL.w,t)-.12)*3.,0.,1.)); }
 vec3 c=vC.rgb*f*b; float w=dot(c,vec3(.33)); o=vec4(c,1.); d1=vec4(d/max(l,.05)*w,0.,w); }`;

  // ---------------------------------------------------------------- chão
  const VS_CHAO = CAB + CAM + ALT + `layout(location=0) in vec2 aC; uniform int uN; uniform float uPasso; uniform mat4 uSM; uniform int uSo; out vec3 vP;
void main(){ int w=uN+3; ivec2 ij=ivec2(gl_VertexID%w,gl_VertexID/w)-1,k=clamp(ij,ivec2(0),ivec2(uN)); vec2 p=min(aC+vec2(k)*uPasso,uM); float h=alt(p); if(ij!=k) h-=.3; vP=vec3(p,h); gl_Position=uSo>0?uSM*vec4(vP,1.):proj(vP); }`;
  const ROCHA = `uniform sampler2DArray uMc,uMn; uniform int uRoc;
vec4 lado(int k,vec3 p,vec3 g,float e){ vec3 w=pow(abs(g),vec3(3.)); w.z=0.; w/=max(w.x+w.y,1e-4); return texture(uMc,vec3(p.yz*vec2(1.,-1.)/e,k))*w.x+texture(uMc,vec3(p.xz*vec2(1.,-1.)/e,k))*w.y; }
`;
  const FS_CHAO3 = CAB + CAM + ALT + LUZ + ROCHA + `in vec3 vP; uniform sampler2D uA0,uA1; uniform float uT,uOnda; void main(){ vec2 uv=vP.xy/uM; if(texture(uMk,uv).r<.5) discard; vec4 A=texture(uA0,uv),B=texture(uA1,uv); vec3 c=A.rgb; vec2 N=B.xy*2.-1.; float gl=B.z,ao=B.w,em=A.a,ag=texture(uAg,uv).a,ma=smoothstep(.47,.55,ag);
 vec3 g=normalize(cross(dFdx(vP),dFdy(vP))+vec3(0.,0.,1e-9)); if(g.z<0.) g=-g; float ing=smoothstep(.78,.5,g.z)*(1.-smoothstep(.3,.4,ag)); if(ing>.01){ vec4 r=lado(uRoc,vP,g,4.); c=mix(c,r.rgb*(.72+.5*(r.a-.4)),ing*.85); N=mix(N,g.xy+(r.a-.5)*.5*g.xy,ing*.7); gl*=1.-ing*.6; }
 if(ma>.01){ vec4 a=texture(uMn,vec3(vP.xy/7.3+vec2(uT*.010,uT*.006),11)),b=texture(uMn,vec3(vP.yx/4.1-vec2(uT*.008,-uT*.011),11)); N=mix(N,(a.xy+b.yx-1.)*uOnda*.45,ma); }
 N/=max(1.,length(N)*1.04); acende(vP,c,vec3(N,sqrt(max(.03,1.-dot(N,N)))),em,gl,ao,1.,1.); }`;
  const FS_CHAO_S = CAB + `in vec3 vP; uniform vec2 uM; uniform sampler2D uMk; void main(){ if(texture(uMk,vP.xy/uM).r<.5) discard; }`;
  // o corte da maquete: terra em cima, rocha embaixo
  const VS_CORTE = CAB + CAM + ALT + `layout(location=0) in vec3 aP; layout(location=1) in vec2 aN; uniform float uFundoZ; uniform mat4 uSM; uniform int uSo; out vec3 vP; flat out vec3 vN;
void main(){ vN=vec3(aN,0.); vP=vec3(aP.xy,aP.z>.5?-uFundoZ:alt(aP.xy)+.004); gl_Position=uSo>0?uSM*vec4(vP,1.):proj(vP); }`;
  const FS_CORTE = CAB + CAM + ALT + LUZ + ROCHA + M.GLSL_RUIDO + `in vec3 vP; flat in vec3 vN; uniform vec3 uTc; void main(){ float h=alt(vP.xy),f=h-vP.z,s=vP.x+vP.y; float o=gn(vec2(s*.8,1.3),5)*.16+gn(vec2(s*3.1,7.7),6)*.05; vec3 t=lado(uRoc==8?2:uRoc,vP,vN,4.).rgb,r=lado(uRoc,vP,vN,3.3).rgb; vec3 c=mix(t*.95,r*.80,smoothstep(.42,.5,f+o)); float fa=abs(fract((f+o*1.6)*2.6)-.5); c*=1.-.20*smoothstep(.10,.02,fa)*smoothstep(.45,.6,f+o); c=mix(texture(uA0b,vP.xy/uM).rgb*.8,c,smoothstep(.02,.10,f+o*.3));
 acende(vP,c,vN,0.,.05,mix(1.,.45,smoothstep(0.,uTc.x,f)),1.,.25); }`.replace('uniform vec3 uTc;', 'uniform vec3 uTc; uniform sampler2D uA0b;');

  // ---------------------------------------------------------------- paredes
  const VS_PAREDE = CAB + CAM + ALT + `layout(location=0) in vec3 aP; layout(location=1) in vec3 aN; layout(location=2) in vec2 aU; uniform float uCorte,uAltP; uniform mat4 uSM; uniform int uSo; out vec3 vP,vN; out vec2 vU;
void main(){ float a=uAltP*uCorte; vec3 p=vec3(aP.xy,0.); p.z=alt(p.xy)+(aP.z<-.5?-.35:a-(1.-aP.z)*.05); vP=p; vN=aN; vU=vec2(aU.x,aU.y); gl_Position=uSo>0?uSM*vec4(p,1.):proj(p); }`;
  const FS_PAREDE = CAB + CAM + ALT + LUZ + M.GLSL_RUIDO + `in vec3 vP,vN; in vec2 vU; uniform sampler2DArray uMc,uMn; uniform float uCorte,uAltP,uNeon; uniform vec3 uNe[2],uTin; uniform vec2 uO; uniform int uSem;
void main(){ vec3 g=normalize(vN); bool topo=g.z>.8; vec2 q=topo?(vP.xy+uO)/5.:vec2(vU.x,-vP.z)/3.4; vec4 c=texture(uMc,vec3(q,10)),n=texture(uMn,vec3(q,10)); n.xy=n.xy*2.-1.; vec3 cor=c.rgb*mix(.7,1.,n.z); vec3 N=g; float e=0.,b=vP.z-alt(vP.xy),a=uAltP*uCorte;
 if(topo) N=normalize(vec3(g.xy+n.xy*.55,g.z)); else { vec3 t=normalize(vec3(-g.y,g.x,0.)); N=normalize(g+t*n.x*.6-vec3(0.,0.,1.)*n.y*.6); }
 float corte=smoothstep(.98,.6,uCorte); if(topo) cor=mix(cor*1.04,cor*.35+uTin*.12,corte*.8); float ao=topo?1.:mix(.45,1.,smoothstep(0.,.55,b));
 if(uNeon>0.){ vec3 ne=mix(uNe[0],uNe[1],smoothstep(-.12,.12,gn((vP.xy+uO)/7.,uSem+31))); float f=topo?1.-smoothstep(.02,.035+fwidth(vU.y),abs(vU.y)):0.; cor=mix(cor,ne,f); e=f; }
 acende(vP,cor,N,e,n.w,ao,.9,topo?.8:1.); }`;

  // ---------------------------------------------------------------- peças
  const INST = `layout(location=4) in vec4 aI; layout(location=5) in vec4 aJ; layout(location=6) in vec3 aK; // x,y,giro,escala | espelho,altura do chão,corta,rebaixa | tom
uniform float uCorte; uniform mat4 uSM; uniform int uSo; uniform vec4 uRe; uniform vec2 uF; uniform float uD,uAltura;
vec3 leva(vec3 l){ l*=aI.w; l.x*=aJ.x; l.z*=1.-aJ.w; if(aJ.z>.5) l.z*=mix(.4,1.,smoothstep(.3,1.,uCorte)); float c=cos(aI.z),s=sin(aI.z); return vec3(aI.x+c*l.x-s*l.y,aI.y+s*l.x+c*l.y,aJ.y+l.z); }
vec3 vira(vec3 n){ n.x*=aJ.x; float c=cos(aI.z),s=sin(aI.z); return vec3(c*n.x-s*n.y,s*n.x+c*n.y,n.z); }
`;
  const VS_MODELO = CAB + CAM + INST + `layout(location=0) in vec3 aP; layout(location=1) in vec2 aN; layout(location=2) in vec4 aC; layout(location=3) in vec2 aG; uniform vec3 uMin,uTam;
out vec3 vP,vN,vL,vCo; out vec2 vE; out float vFo; flat out vec3 vTom; flat out vec3 vGi;
void main(){ vL=uMin+aP/4095.*uTam; vec3 n=vec3(aN,1.-abs(aN.x)-abs(aN.y)); if(n.z<0.) n.xy=(1.-abs(n.yx))*vec2(n.x>=0.?1.:-1.,n.y>=0.?1.:-1.); vN=vira(normalize(n)); vP=leva(vL); vCo=aC.rgb*aC.rgb; vE=vec2(aC.a,aG.x); vFo=aG.y; vTom=aK; vGi=vec3(cos(aI.z),sin(aI.z),aJ.x); gl_Position=uSo>0?uSM*vec4(vP,1.):proj(vP); }`;
  const COBRE = `uniform sampler2D uCli; uniform vec2 uO; uniform int uTemC,uSem; uniform vec4 uCob; uniform vec3 uCoC[4];
vec3 cobre(vec3 k,vec3 n,vec3 p,float em){ if(uTemC==0) return k; vec2 uv=p.xy/uM; vec4 q=texture(uCli,uv)*uCob; float t=max(max(q.r,q.g),max(q.b,q.a)); if(t<.01||texture(uMk,uv).g>.5) return k; vec3 co=t==q.r?uCoC[0]:t==q.g?uCoC[1]:t==q.b?uCoC[2]:uCoC[3]; float lu=dot(k,vec3(.33)),s=t*smoothstep(.40,.80,n.z+gn((p.xy+uO)*5.,uSem+27)*.35+(lu-.4)*.25)*(1.-em); return mix(k,co*(.80+.26*lu),s); }
`;
  const FS_MODELO = CAB + CAM + ALT + LUZ + M.GLSL_RUIDO + COBRE + `in vec3 vP,vN,vL,vCo; in vec2 vE; in float vFo; flat in vec3 vTom; flat in vec3 vGi; uniform sampler2D uCor,uRel,uBri; uniform vec4 uRe; uniform vec2 uF; uniform float uD,uAltura; 
void main(){ vec3 n=normalize(vN),c=vCo; float em=vE.x,gl=vE.y; 
 // a folha vista de cima continua valendo onde a malha coincide com ela: telha, tampo, lataria
 vec2 uv=(uRe.xy+vL.xy*uD+uRe.zw*.5)/uF; vec4 f=texture(uCor,uv); vec3 r=texture(uRel,uv).rgb; float tol=vFo>.5?.34:.20; float w=(1.-smoothstep(tol*.5,tol,abs(r.b*uAltura-vL.z)))*smoothstep(-.05,.30,n.z)*smoothstep(.6,.9,f.a); c*=1.25; vec3 b=texture(uBri,uv).rgb; w*=mix(1.,smoothstep(.4,.75,n.z),b.r); // néon visto de cima não escorre pelos lados
 c*=.93+.14*gn(vL.xy*5.+vL.z*7.,3); if(vFo<.5) c*=mix(.80,1.,smoothstep(0.,.35,vL.z)); c=mix(c,f.rgb,w); em=mix(em,b.r,w); gl=mix(gl,b.g,w);
 vec2 m=r.xy*2.-1.; m.x*=vGi.z; m=vec2(vGi.x*m.x-vGi.y*m.y,vGi.y*m.x+vGi.x*m.y); n=normalize(mix(n,vec3(m,sqrt(max(.05,1.-dot(m,m)))),w*.8)); if(vFo>.5) n=normalize(n+vec3(0.,0.,.25));
 c*=mix(vTom,vec3(1.),em); c=cobre(c,n,vP,em); acende(vP,c,n,em,gl,1.,vFo>.5?.30:.85,exp(-max(0.,vP.z-1.6)*.8)); }`;
  const FS_NADA = CAB + `void main(){}`;
  // erguida: a própria folha de relevo levanta a malha
  const VS_ERGUIDA = CAB + CAM + INST + `uniform sampler2D uRel,uCor; uniform ivec2 uG; out vec3 vP,vL; out vec2 vU; flat out vec3 vTom; flat out vec3 vGi;
void main(){ vec2 q=vec2(gl_VertexID%(uG.x+1),gl_VertexID/(uG.x+1))/vec2(uG); vec2 px=uRe.xy+q*uRe.zw; vU=px/uF; float a=textureLod(uCor,vU,0.).a,h=a>.5?textureLod(uRel,vU,0.).b*uAltura:0.; vL=vec3((q-.5)*uRe.zw/uD,h); vP=leva(vL); vTom=aK; vGi=vec3(cos(aI.z),sin(aI.z),aJ.x); gl_Position=uSo>0?uSM*vec4(vP,1.):proj(vP); }`;
  const FS_ERGUIDA = CAB + CAM + ALT + LUZ + M.GLSL_RUIDO + COBRE + `in vec3 vP,vL; in vec2 vU; flat in vec3 vTom; flat in vec3 vGi; uniform sampler2D uCor,uRel,uBri; uniform float uAltura; uniform int uArv;
void main(){ vec4 f=texture(uCor,vU); if(f.a<.45&&vL.z<.05*uAltura+.01) discard; vec3 g=normalize(cross(dFdx(vP),dFdy(vP))+vec3(0.,0.,1e-9)); if(g.z<0.) g=-g; if(dot(g,uCf)>0.&&g.z<.3) g=vec3(-g.xy,g.z); float la=smoothstep(.55,.25,g.z);
 vec3 r=texture(uRel,vU).rgb,b=texture(uBri,vU).rgb; vec2 m=r.xy*2.-1.; m.x*=vGi.z; m=vec2(vGi.x*m.x-vGi.y*m.y,vGi.y*m.x+vGi.x*m.y); vec3 n=normalize(mix(vec3(m,sqrt(max(.05,1.-dot(m,m)))),g,la)); vec3 c=f.rgb*mix(1.,.45+.45*smoothstep(0.,uAltura,vL.z),la)*mix(vTom,vec3(1.),b.r); c=cobre(c,n,vP,b.r);
 acende(vP,c,n,b.r*(1.-la),b.g,1.,.7,exp(-max(0.,vP.z-1.6)*.8)); }`;
  const FS_ERGUIDA_S = CAB + `in vec3 vL; in vec2 vU; uniform sampler2D uCor; void main(){ if(texture(uCor,vU).a<.45&&vL.z<.05) discard; }`;
  // ---------------------------------------------------------------- tela
  const FS_AO = CAB + CAM + `uniform sampler2D uDz,uG1; uniform vec2 uTl; uniform float uZ; out vec4 o; void main(){ vec2 uv=gl_FragCoord.xy*2./uTl; float dz=textureLod(uDz,uv,0.).r; if(dz>=1.){ o=vec4(1.); return; } vec3 P=mundo(uv,dz); vec2 nx=textureLod(uG1,uv,0.).xy; vec3 n=vec3(nx,sqrt(max(.02,1.-dot(nx,nx)))); float ig=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715)))); float s=0.;
 for(int k=0;k<14;k++){ float a=(float(k)+ig)*2.39996,r=sqrt((float(k)+.5+ig*.5)/14.); vec2 q=uv+vec2(cos(a),sin(a))*r*.62*uZ/uTl; vec3 d=mundo(q,textureLod(uDz,q,0.).r)-P; float l=length(d); s+=max(0.,dot(d,n)/max(l,.01)-.12)*smoothstep(1.3,.3,l); } o=vec4(clamp(1.-s/14.*2.1,0.,1.),dz,0.,1.); }`;
  const FS_AOB = CAB + `uniform sampler2D uX; uniform vec2 uD; out vec4 o; void main(){ ivec2 p=ivec2(gl_FragCoord.xy),T=textureSize(uX,0)-1; vec2 c=texelFetch(uX,p,0).rg; float s=0.,w=0.; for(int k=-3;k<=3;k++){ vec2 q=texelFetch(uX,clamp(p+ivec2(uD)*k,ivec2(0),T),0).rg; float g=exp(-float(k*k)*.16)*exp(-abs(q.g-c.g)*900.); s+=q.r*g; w+=g; } o=vec4(s/max(w,1e-4),c.g,0.,1.); }`;
  const FS_CLARAO = CAB + `uniform sampler2D uX; out vec4 o; void main(){ vec2 T=vec2(textureSize(uX,0)),uv=gl_FragCoord.xy*4./T; vec3 c=vec3(0); for(int k=0;k<4;k++){ vec4 q=textureLod(uX,uv+(vec2(k&1,k>>1)*2.-1.)/T,0.); c+=q.rgb*q.a+max(q.rgb-2.6,0.)*.25; } o=vec4(min(max(c*.25,0.),12.),1.); }`;
  const FS_GAUSS = CAB + `uniform sampler2D uX; uniform vec2 uD; out vec4 o; void main(){ vec2 T=vec2(textureSize(uX,0)),uv=gl_FragCoord.xy/T; vec3 s=vec3(0); float w=0.; for(int k=-7;k<=7;k++){ float g=exp(-float(k*k)/18.); s+=textureLod(uX,uv+uD*float(k)/T,0.).rgb*g; w+=g; } o=vec4(s/w,1.); }`;
  // reflexo em água e chão molhado: o raio anda pela própria tela
  const FS_ESPELHO = CAB + CAM + `uniform sampler2D uX,uDz,uG1; uniform vec2 uTl; uniform float uMol; uniform vec3 uCeu; out vec4 o; void main(){ vec2 uv=gl_FragCoord.xy*2./uTl; float dz=textureLod(uDz,uv,0.).r; vec4 g=textureLod(uG1,uv,0.); float gl=smoothstep(.45,.9,g.z)*step(.95,g.w)+uMol*smoothstep(.12,.55,g.z)*step(.95,g.w)*.8; if(dz>=1.||gl<.02||g.w<.95){ o=vec4(0.); return; }
 vec3 P=mundo(uv,dz); vec2 nx=g.xy*mix(.55,.22,step(.8,g.z)); vec3 n=vec3(nx,sqrt(max(.02,1.-dot(nx,nx)))),V=normalize(P-olho()),R=reflect(V,n); R.z=max(R.z,.05); float fr=.10+.90*pow(1.-max(0.,-dot(V,n)),3.); float ig=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715)))); float t=.05+.12*ig,pa=.13; vec3 c=uCeu*.5; float ac=0.;
 for(int k=0;k<30;k++){ vec4 q=proj(P+vec3(0.,0.,.02)+R*t); vec2 s=q.xy/q.w*.5+.5; if(s.x<0.||s.y<0.||s.x>1.||s.y>1.) break; float D=textureLod(uDz,s,0.).r; if(D<1.){ float w=uCn.x*uCn.y/(uCn.y-D*(uCn.y-uCn.x)); float df=q.w-w; if(df>0.&&df<.25+pa*1.6){ c=textureLod(uX,s,clamp(log2(1.+t*2.)*mix(1.6,.9,step(.8,g.z)),0.,5.)).rgb; ac=smoothstep(0.,.06,min(min(s.x,1.-s.x),min(s.y,1.-s.y))); break; } } t+=pa; pa*=1.11; }
 o=vec4(min(mix(uCeu*.5,c,ac),vec3(6.)),clamp(gl*fr*1.5,0.,.85)); }`;
  const FS_FINAL = CAB + CAM + M.GLSL_RUIDO + `uniform sampler2D uX,uG1,uDz,uAo,uCl,uEs,uTopo; uniform sampler2DShadow uSh; uniform mat4 uSM; uniform vec2 uTl,uM,uO; uniform float uZ,uT,uNev,uNoite,uFundoZ,uMix; uniform vec3 uTin,uSo,uBr,uNc,uGc,uPapel,uLin,uL,uPc; uniform vec4 uAs; uniform vec2 uAr,uGr; uniform vec4 uPin; uniform float uSolto,uChuva,uVeuF; uniform sampler2D uVeu; uniform vec3 uVeA,uVeB; uniform sampler2D uCli; uniform int uTemC; uniform int uSem; out vec4 o;
` + M.GLSL_BRUMA + `void main(){ vec2 uv=gl_FragCoord.xy/uTl; ivec2 ip=ivec2(gl_FragCoord.xy); float dz=texelFetch(uDz,ip,0).r; vec3 v; 
 vec3 P=mundo(uv,dz); vec4 g=texelFetch(uG1,ip,0);
 if(dz<1.){ v=texelFetch(uX,ip,0).rgb; float em=clamp(texelFetch(uX,ip,0).a,0.,1.); vec4 es=texture(uEs,uv); v=mix(v,es.rgb,es.a*(1.-em)); float ao=texture(uAo,uv).r; v*=mix(mix(vec3(.16,.15,.22),vec3(1.),ao),vec3(1.),em); vec3 cl=texture(uCl,uv).rgb; v+=cl*.55;
  if(uNev>0.){ float n=fbg((P.xy+uO)/6.5+vec2(uT*.012,0.),4,.55,uSem+60)*.5+.5; float f=clamp(uNev*(1.25*smoothstep(.28,.75,n)+.35)*(1.-smoothstep(.2,2.4,P.z)*.85),0.,.93); v=mix(v,pow(uNc,vec3(2.2))*mix(.85,.16,uNoite)+cl*.6,f); }
  v=v*(1.+v*.12)/(1.+v*.62); v=pow(max(v,0.),vec3(1./2.2)); float lu=dot(v,vec3(.3,.59,.11)); v=mix(vec3(lu),v,uAs.x); v=mix(v,v*mix(uSo*1.7,vec3(1.),smoothstep(0.,.55,lu)),.45); v=mix(v,v*mix(vec3(1.),uBr*1.06,smoothstep(.4,1.,lu)),.6); v=(v-.5)*uAs.y+.5;
  v+=(vn((P.xy+uO)*9.+P.z*5.,100000,3)-.5)*uAs.z; }
 else { // a mesa de papel onde a maquete está pousada
  vec3 e=olho(),d=normalize(mundo(uv,.5)-e); float t=(-uFundoZ-e.z)/min(d.z,-1e-4); vec2 q=(e+d*t).xy; vec2 b=max(-q,q-uM); float dn=length(max(b,0.))+min(max(b.x,b.y),0.); float n=fbg((q+uO)/4.3,4,.55,uSem+80); v=uPapel*(1.+.12*n-.30*smoothstep(1.6,0.,dn)); vec2 f=abs(fract(q-.5)-.5); float w=max(.5/uZ,.011),l=1.-smoothstep(w,w+1.2/uZ,min(f.x,f.y)); v=mix(v,uLin,l*.22*(.75+.5*n)*smoothstep(6.,26.,uZ)*smoothstep(30.,4.,dn));
  vec3 s=(uSM*vec4(q,-uFundoZ,1.)).xyz*.5+.5; float so=0.; for(int k=0;k<12;k++){ float r=sqrt((float(k)+.5)/12.)*.012,a=float(k)*2.39996+h1(ip,7)*6.283; so+=texture(uSh,vec3(s.xy+vec2(cos(a),sin(a))*r,s.z-.002)); } if(s.x>0.&&s.y>0.&&s.x<1.&&s.y<1.) v*=mix(mix(.42,.72,uNoite),1.,so/12.); vec3 cl=texture(uCl,uv).rgb; v+=cl*.10; }
 // traço de tinta: onde a forma salta ou dobra
 { float e=clamp(uZ*.017,.75,2.6); vec2 k=vec2(e)/uTl; vec3 n0=vec3(g.xy,sqrt(max(0.,1.-dot(g.xy,g.xy)))); float sl=0.,qi=0.,pe=dz<1.?g.w:0.; for(int i=0;i<4;i++){ vec2 q=uv+vec2(i<2?float(i)*2.-1.:0.,i<2?0.:float(i)*2.-5.)*k; float D=textureLod(uDz,q,0.).r; vec4 h=textureLod(uG1,q,0.); if(D>=1.){ sl=max(sl,dz<1.?1.:0.); continue; } if(dz>=1.){ sl=1.; pe=max(pe,h.w); continue; } vec3 Q=mundo(q,D)-P; sl=max(sl,abs(dot(Q,n0))*step(.0,1.)*min(1.,length(Q)*4.)); vec3 n1=vec3(h.xy,sqrt(max(0.,1.-dot(h.xy,h.xy)))); qi=max(qi,(1.-dot(n0,n1))*step(h.w,.95)); pe=max(pe,h.w*step(h.w,.95)); }
  float li=.12+5.5/uZ,va=.72+.5*gn((P.xy+uO)*2.3+P.z,uSem+7); float ag=smoothstep(.8,.9,g.z)*step(.95,g.w); float tr=max(smoothstep(li,li*2.4,sl)*.95,smoothstep(.35,.9,qi)*.42*min(1.,uZ/50.))*(1.-ag*.7); v=mix(v,uTin,clamp(tr*va,0.,1.)*uAr.x*mix(.35,1.,pe)*mix(.45,1.,smoothstep(9.,26.,uZ))*(1.-smoothstep(.1,.5,texelFetch(uX,ip,0).a)*step(dz,.9999))); }
 // grade, casa apontada e pincel, sempre deitados no chão
 if(dz<1.&&g.w>.94){ vec2 p=P.xy; if(uGr.x>1.5){ vec2 q=p+uO,r=vec2(1.,1.7320508),h=r*.5,a=mod(q,r)-h,b=mod(q-h,r)-h,g=dot(a,a)<dot(b,b)?a:b; g=abs(g); float d=.5-max(dot(g,h),g.x),fw=max(length(fwidth(p))*.7,1e-4),l=1.-smoothstep(.4,1.4,d/fw),L=dot(v,vec3(.3,.59,.11)); v=mix(v,mix(uGc,vec3(1.)-uGc*.4,smoothstep(.42,.12,L)),l*uGr.y*mix(1.,.6,smoothstep(.42,.12,L))); }
  else if(uGr.x>.5){ vec2 f=abs(fract(p-.5)-.5),fw=max(fwidth(p),vec2(1e-4)); vec2 l2=1.-smoothstep(vec2(.4),vec2(1.3),f/fw); float l=max(l2.x,l2.y)*step(.02,min(min(p.x,p.y),min(uM.x-p.x,uM.y-p.y))); float L=dot(v,vec3(.3,.59,.11)); v=mix(v,mix(uGc,vec3(1.)-uGc*.4,smoothstep(.42,.12,L)),l*uGr.y*mix(1.,.6,smoothstep(.42,.12,L))); }
  if(uPin.z>0.){ float d=length(p-uPin.xy)-uPin.z,fw=fwidth(d); v=mix(v,uPc,(1.-smoothstep(fw*.8,fw*2.,abs(d)))*.95+uPin.w*step(d,0.)*.10); } }
 vec2 gq=((uv*2.-1.-uCs.zw)/uCs.xy*.5+.5)*vec2(uCp.z,1.); gq.y=1.-gq.y;
 float fl=0.; if(uTemC>0&&uChuva>0.){ vec4 q=(dz<1.?texture(uCli,P.xy/uM):vec4(0.)); fl=q.r+q.a; if(fl>.02){ vec2 g=gq; float r=0.; for(int c=0;c<4;c++){ float e=13.+float(c)*9.; vec2 u=g*e+vec2(sin(uT*.5+g.y*5.+float(c)*2.)*.35,-uT*(1.1+float(c)*.22)); ivec2 i=ivec2(floor(u)); vec2 f=fract(u)-.5-vec2(h1(i,c+20)-.5,h1(i,c+40)-.5)*.5; float z=h1(i,c+3); r+=step(.52,z)*smoothstep(.17,.03,length(f)/(.55+z*.7))*(.95-float(c)*.14); } v=mix(v,q.r>q.a?vec3(.97,.98,1.):vec3(.42,.38,.36),clamp(r*min(1.,uChuva*1.6),0.,.95)*fl); } }
 if(uChuva>0.&&fl<.98){ vec2 q=gq; float r=0.; for(int c=0;c<3;c++){ float e=26.+float(c)*17.; vec2 u=vec2(q.x*e*2.2+q.y*e*.42,q.y*e*.16-uT*(1.6+float(c)*.5)); ivec2 i=ivec2(floor(u)); vec2 f=fract(u); float z=h1(i,c+3); r+=step(.86,z)*smoothstep(.07,.0,abs(f.x-.5))*smoothstep(0.,.3,f.y)*smoothstep(1.,.5,f.y)*.35; } v+=r*(1.-fl)*uChuva*vec3(.55,.65,.8); }
 if(uSolto>.5){ vec3 lo=mix(uNc,uPapel,.35+.45*uNoite); float n=fbg((P.xy+uO)/9.,4,.55,uSem+90),e=dz<1.?min(min(P.x,P.y),min(uM.x-P.x,uM.y-P.y)):-1.; v=mix(lo,v,smoothstep(.5,11.,e+n*5.)*(dz<1.?1.-bruma(P.xy,P.xy+uO,uv,uT,uSem,4.):1.)); }
 if(uVeuF>0.&&dz<1.){ vec3 e=olho(),d=normalize(P-e); float q=fbg((e.xy-d.xy*e.z/min(d.z,-.05)+uO)/5.,4,.55,uSem+140)*.5+.5; v=mix(v,mix(uVeA,uVeB,smoothstep(.25,.75,q)),texture(uVeu,P.xy/uM).r*uVeuF); }
 vec2 c=(uv*2.-1.-uCs.zw)/uCs.xy*.5; v*=1.-uAs.w*.8*smoothstep(.30,.80,length(c*vec2(1.,.92))); 
 if(uMix<1.) v=mix(texture(uTopo,vec2(uv.x,1.-uv.y)).rgb,v,uMix); o=vec4(clamp(v,0.,1.),1.); }`;

  /* motor: M.Motor já ligado à mesma tela. Quem manda é ele: aqui só se lê o que mudou e se veste de novo. */
  M.Inclinado = function (motor, tela) {
    const gl = motor.gl, eu = { corte: 1, msaa: motor.leve ? 1 : 4, info: {}, falta: false }, aniso = gl.getExtension('EXT_texture_filter_anisotropic'), CHEIO = gl.getExtension('EXT_color_buffer_float') ? gl.RGBA32F : gl.RGBA16F, f16 = gl.RGBA16F;

    // ---------- programas
    const progs = {}; let pr = null; const comp = (t, s) => { const x = gl.createShader(t); gl.shaderSource(x, s); gl.compileShader(x); return x; };
    const prog = (n, vs, fs) => { const p = gl.createProgram(), a = comp(gl.VERTEX_SHADER, vs), b = comp(gl.FRAGMENT_SHADER, fs); gl.attachShader(p, a); gl.attachShader(p, b); gl.linkProgram(p); progs[n] = { p, a, b, u: null }; };
    const AM = new Set([gl.SAMPLER_2D, gl.SAMPLER_2D_ARRAY, gl.SAMPLER_2D_SHADOW]);
    function usa(n) {
      const q = progs[n]; if (!q.u) { if (!gl.getProgramParameter(q.p, gl.LINK_STATUS)) throw new Error(n + ': ' + gl.getShaderInfoLog(q.a) + gl.getShaderInfoLog(q.b) + gl.getProgramInfoLog(q.p)); q.u = {}; gl.useProgram(q.p); let un = 0; for (let i = 0, k = gl.getProgramParameter(q.p, gl.ACTIVE_UNIFORMS); i < k; i++) { const f = gl.getActiveUniform(q.p, i), l = gl.getUniformLocation(q.p, f.name); if (!l) continue; const s = AM.has(f.type); q.u[f.name.replace('[0]', '')] = { l, t: f.type, un: s ? un : -1 }; if (s) gl.uniform1i(l, un++); } }
      gl.useProgram(q.p); pr = q;
    }
    function poe(o) { for (const k in o) { const f = pr.u[k], v = o[k]; if (!f || v == null) continue; if (f.un >= 0) { gl.activeTexture(gl.TEXTURE0 + f.un); gl.bindTexture(f.t === gl.SAMPLER_2D_ARRAY ? gl.TEXTURE_2D_ARRAY : gl.TEXTURE_2D, v.t || v); } else switch (f.t) { case gl.FLOAT: v.length ? gl.uniform1fv(f.l, v) : gl.uniform1f(f.l, v); break; case gl.INT: gl.uniform1i(f.l, v); break; case gl.INT_VEC2: gl.uniform2iv(f.l, v); break; case gl.FLOAT_VEC2: gl.uniform2fv(f.l, v); break; case gl.FLOAT_VEC3: gl.uniform3fv(f.l, v); break; case gl.FLOAT_VEC4: gl.uniform4fv(f.l, v); break; case gl.FLOAT_MAT4: gl.uniformMatrix4fv(f.l, false, v); break; } } }
    [['cchao', VS_TELA, FS_CHAO], ['cchaoB', VS_TELA, FS_CHAOB], ['ctotal', VS_TELA, FS_TOTAL], ['cpacote', VS_TELA, FS_PACOTE], ['cliso', VS_TELA, FS_LISO], ['luz', VS_LUZ, FS_LUZ], ['chao', VS_CHAO, FS_CHAO3], ['chaoS', VS_CHAO, FS_CHAO_S], ['corte', VS_CORTE, FS_CORTE], ['corteS', VS_CORTE, FS_NADA], ['parede', VS_PAREDE, FS_PAREDE], ['paredeS', VS_PAREDE, FS_NADA], ['modelo', VS_MODELO, FS_MODELO], ['modeloS', VS_MODELO, FS_NADA], ['erguida', VS_ERGUIDA, FS_ERGUIDA], ['erguidaS', VS_ERGUIDA, FS_ERGUIDA_S], ['ao', VS_TELA, FS_AO], ['aob', VS_TELA, FS_AOB], ['clarao', VS_TELA, FS_CLARAO], ['gauss', VS_TELA, FS_GAUSS], ['espelho', VS_TELA, FS_ESPELHO], ['final', VS_TELA, FS_FINAL]].forEach(p => prog(...p));
    const kp = gl.getExtension('KHR_parallel_shader_compile'); eu.pronto = async passo => { if (!kp) return; const l = Object.values(progs); for (;;) { const f = l.filter(q => q.u || gl.getProgramParameter(q.p, kp.COMPLETION_STATUS_KHR)).length; passo && passo(f / l.length); if (f === l.length) return; await new Promise(r => setTimeout(r, 40)); } };

    // ---------- texturas e alvos
    const tex = (l, a, f, o = {}) => { const t = gl.createTexture(); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, t); gl.texStorage2D(gl.TEXTURE_2D, o.niv || 1, f, l, a); const q = o.perto ? gl.NEAREST : gl.LINEAR; gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, o.niv > 1 ? gl.LINEAR_MIPMAP_LINEAR : q); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, q); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE); if (o.sombra) { gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_COMPARE_MODE, gl.COMPARE_REF_TO_TEXTURE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_COMPARE_FUNC, gl.LEQUAL); } return { t, l, a }; };
    const alvo = (ts, dz) => { const fb = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, fb); ts.forEach((t, i) => gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0 + i, gl.TEXTURE_2D, t.t, 0)); if (dz) gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.TEXTURE_2D, dz.t, 0); gl.drawBuffers(ts.length ? ts.map((_, i) => gl.COLOR_ATTACHMENT0 + i) : [gl.NONE]); const r = ts[0] || dz; return { fb, ts, dz, l: r.l, a: r.a }; };
    const solta = al => { if (!al) return; al.ts.forEach(t => gl.deleteTexture(t.t)); if (al.dz) gl.deleteTexture(al.dz.t); (al.rb || []).forEach(r => gl.deleteRenderbuffer(r)); gl.deleteFramebuffer(al.fb); };
    const vai = al => { gl.bindFramebuffer(gl.FRAMEBUFFER, al ? al.fb : null); gl.viewport(0, 0, al ? al.l : tela.width, al ? al.a : tela.height); };
    const vazio = gl.createVertexArray(), cheia = () => { gl.bindVertexArray(vazio); gl.drawArrays(gl.TRIANGLES, 0, 3); }, niveis = (l, a) => Math.floor(Math.log2(Math.max(l, a))) + 1;
    const limpa = () => { gl.disable(gl.DEPTH_TEST); gl.disable(gl.BLEND); gl.disable(gl.CULL_FACE); gl.disable(gl.SCISSOR_TEST); gl.disable(gl.POLYGON_OFFSET_FILL); gl.depthMask(true); gl.colorMask(true, true, true, true); };
    const recorta = r => { gl.enable(gl.SCISSOR_TEST); gl.scissor(r[0], r[1], r[2] - r[0], r[3] - r[1]); }, mip = al => al.ts.forEach(t => { gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, t.t); gl.generateMipmap(gl.TEXTURE_2D); });
    const vistos = new WeakSet(), fino = (alv, t) => { if (!aniso || vistos.has(t)) return; vistos.add(t); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(alv, t); gl.texParameterf(alv, aniso.TEXTURE_MAX_ANISOTROPY_EXT, 8); };

    // ---------- pacotes de modelos
    const modelos = {}; eu.modelos = modelos;
    eu.carregaModelos = async (cen, pac) => {
      if (modelos[cen] || !pac) return modelos[cen]; const b = atob(pac.dados), z = new Uint8Array(b.length); for (let i = 0; i < b.length; i++) z[i] = b.charCodeAt(i);
      const B = new Uint8Array(await new Response(new Blob([z]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()), n = pac.nv, ni = pac.ni; let o = 0;
      // os números vêm como diferença para o anterior, recomeçando a cada peça
      const le8 = k => { const r = B.subarray(o, o + k); o += k; return r; }, le16 = (n, ini, qtd) => { const r = new Uint16Array(n); for (const p of pac.pecas) { let s = 0; for (let i = ini(p), f = i + qtd(p); i < f; i++) { s = (s + (B[o + i] | B[o + n + i] << 8)) & 65535; r[i] = s; } } o += n * 2; return r; }, cor8 = () => { const r = new Uint8Array(n); for (const p of pac.pecas) { let s = 0; for (let i = p.ov, f = i + p.v; i < f; i++) { s = (s + B[o + i]) & 255; r[i] = s; } } o += n; return r; }, X = [0, 1, 2].map(() => le16(n, p => p.ov, p => p.v)), nx = le8(n), ny = le8(n), C = [0, 1, 2].map(cor8), em = le8(n), gz = le8(n), I = le16(ni, p => p.oi, p => p.t * 3);
      const V = new ArrayBuffer(n * 16), u16 = new Uint16Array(V), u8 = new Uint8Array(V), fo = new Uint8Array(n); for (const p of pac.pecas) if (p.folhas) fo.fill(255, p.ov, p.ov + p.v);
      for (let i = 0; i < n; i++) { const j = i * 8, k = i * 16; u16[j] = X[0][i]; u16[j + 1] = X[1][i]; u16[j + 2] = X[2][i]; u8[k + 6] = gz[i]; u8[k + 7] = fo[i]; u8[k + 8] = nx[i]; u8[k + 9] = ny[i]; u8[k + 12] = C[0][i]; u8[k + 13] = C[1][i]; u8[k + 14] = C[2][i]; u8[k + 15] = em[i]; }
      // versões magras para ver de longe: vértices vizinhos que olham para o mesmo lado viram um só
      const J = [I]; let fim = ni; for (const p of pac.pecas) { p.nv = [{ o: p.oi, t: p.t }]; for (const ce of [.1, .22]) { const a = I.subarray(p.oi, p.oi + p.t * 3), dono = new Uint16Array(p.v), M_ = new Map(), nx_ = Math.ceil(p.tam[0] / ce) + 2, ny_ = Math.ceil(p.tam[1] / ce) + 2, k = p.tam.map(t => t / 4095 / ce); for (let i = 0; i < p.v; i++) { const g = p.ov + i, c = ((X[0][g] * k[0] | 0) + nx_ * ((X[1][g] * k[1] | 0) + ny_ * (X[2][g] * k[2] | 0))) * 16 + ((nx[g] ^ 128) >> 6) * 4 + ((ny[g] ^ 128) >> 6), j = M_.get(c); if (j === undefined) { M_.set(c, i); dono[i] = i; } else dono[i] = j; }
        const r = new Uint16Array(a.length); let n = 0; for (let i = 0; i < a.length; i += 3) { const u = dono[a[i]], v = dono[a[i + 1]], w = dono[a[i + 2]]; if (u === v || v === w || u === w) continue; r[n++] = u; r[n++] = v; r[n++] = w; } const an = p.nv[p.nv.length - 1]; if (n / 3 < an.t * .8 && n) { J.push(r.subarray(0, n)); p.nv.push({ o: fim, t: n / 3 }); fim += n; } else p.nv.push(an); } }
      const IT = new Uint16Array(fim); { let k = 0; for (const j of J) { IT.set(j, k); k += j.length; } }
      gl.bindVertexArray(null); const vb = gl.createBuffer(), ib = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, vb); gl.bufferData(gl.ARRAY_BUFFER, V, gl.STATIC_DRAW); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, ib); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, IT, gl.STATIC_DRAW);
      const por = {}; pac.pecas.forEach(p => { por[p.id] = p; }); modelos[cen] = { vb, ib, por }; if (D && D.cen === cen) D.novo = true; return modelos[cen];
    };

    // ---------- o mapa vestido
    let D = null, vez = { mapa: -1, pecas: -1 }, foco = { x: 0, y: 0 }; const chata = o => { const q = D.P && D.P.por[o.p]; return q && q.chato; }, agora = () => performance.now();
    // chão pintado pelo motor, em blocos. l: retângulos em quadrados
    function veste(l, semMip) {
      const Z = D.Z, fz = motor.fantasma, v = motor.vez.pecas; if (fz) { motor.fantasma = null; motor.sujaPecas(); }
      for (const r of l) { const X0 = Math.max(0, Math.floor(r.x0 * Z)), Y0 = Math.max(0, Math.floor(r.y0 * Z)), X1 = Math.min(D.at.l, Math.ceil(r.x1 * Z)), Y1 = Math.min(D.at.a, Math.ceil(r.y1 * Z)), N = (X1 - X0) * (Y1 - Y0) > 262144 * 2 ? 1024 : 512;
        for (let y = Y0; y < Y1; y += N) for (let x = X0; x < X1; x += N) { limpa(); const [a, b, c] = motor.tintas({ x: x / Z, y: y / Z, z: Z, l: N, a: N }, true); limpa(); usa('cchao'); vai(D.at); recorta([x, y, Math.min(x + N, X1), Math.min(y + N, Y1)]); poe({ uG0: a, uG1: b, uG2: c, uDe: [x, y] }); cheia(); limpa(); } }
      if (fz) { motor.fantasma = fz; motor.sujaPecas(); motor.vez.pecas = v; } if (!semMip) mip(D.at);
    }
    // a primeira fase do chão novo: um quarto da finura, tudo de uma vez
    function rascunho(l) { const Z = D.Z, N = 256, e = 4; for (const r of l) { const X1 = Math.min(D.at.l, r.x1 * Z), Y1 = Math.min(D.at.a, r.y1 * Z); for (let y = Math.max(0, r.y0 * Z); y < Y1; y += N * e) for (let x = Math.max(0, r.x0 * Z); x < X1; x += N * e) { limpa(); const [a, b, c] = motor.tintas({ x: x / Z, y: y / Z, z: Z / e, l: N, a: N }, true); limpa(); usa('cchaoB'); vai(D.at); recorta([x, y, Math.min(x + N * e, X1), Math.min(y + N * e, Y1)]); poe({ uG0: a, uG1: b, uG2: c, uDe: [x, y], uE: [1 / N / e, 1 / N / e] }); cheia(); limpa(); } } mip(D.at); }
    const teto = () => { if (!D.lampadas) return; const m = D.m; limpa(); const g = motor.tintas({ x: 0, y: 0, z: 16, l: m.larg * 16, a: m.alt * 16 }, false)[1]; limpa(); usa('ctotal'); vai(D.ht); poe({ uG1: g }); cheia(); };
    // altura do chão de volta para a memória, quatro amostras por ponto: dezesseis vezes menos dados para ler
    const guarda = b => { let mn = 0; for (let i = 0; i < b.length; i += 3) if (b[i] < mn) mn = b[i]; D.fundo = Math.max(D.fundo, .7 - mn); };
    // ao andar pelo mundo: o que já se sabia muda de lugar, o novo começa pela altura crua, e a certa chega quando tudo assenta, sem parar o desenho
    function arrasta(velho, dx, dy) { const m = D.m, l = m.l, a = m.a, Q = M.POR_Q, X = dx * Q, Y = dy * Q, H = Float32Array.from(m.altura), x0 = Math.max(0, -X), x1 = Math.min(l, l - X); for (let j = Math.max(0, -Y); j < Math.min(a, a - Y); j++) { const v = (j + Y) * l; H.set(velho.subarray(v + x0 + X, v + x1 + X), j * l + x0); } D.H = H; }
    function pedeAltura() {
      const l = D.m.l, a = D.m.a; larga(D); limpa(); usa('cpacote'); vai(D.pac); poe({ uX: D.alt, uM: [l, a] }); cheia(); const b = gl.createBuffer(); gl.bindBuffer(gl.PIXEL_PACK_BUFFER, b); gl.bufferData(gl.PIXEL_PACK_BUFFER, l * a * 4, gl.STREAM_READ); gl.readPixels(0, 0, l / 4, a, gl.RGBA, gl.FLOAT, 0); gl.bindBuffer(gl.PIXEL_PACK_BUFFER, null); D.le = { b, s: gl.fenceSync(gl.SYNC_GPU_COMMANDS_COMPLETE, 0) }; gl.flush();
    }
    const larga = d => { if (d.le) { gl.deleteBuffer(d.le.b); gl.deleteSync(d.le.s); d.le = null; } };
    function chegaAltura(ja) { const e = D.le; if (!e || (!ja && gl.getSyncParameter(e.s, gl.SYNC_STATUS) !== gl.SIGNALED)) return false; gl.bindBuffer(gl.PIXEL_PACK_BUFFER, e.b); gl.getBufferSubData(gl.PIXEL_PACK_BUFFER, 0, D.H); gl.bindBuffer(gl.PIXEL_PACK_BUFFER, null); gl.deleteBuffer(e.b); gl.deleteSync(e.s); D.le = null; guarda(D.H); if (!motor.fila()) motor.pronta(); return true; }
    function leAltura(r) {
      chegaAltura(true);
      const m = D.m, l = m.l / 4, x0 = r ? Math.max(0, Math.floor(r.x0 / 4)) : 0, y0 = r ? Math.max(0, Math.floor(r.y0)) : 0, x1 = r ? Math.min(l, Math.ceil(r.x1 / 4)) : l, y1 = r ? Math.min(m.a, Math.ceil(r.y1)) : m.a, w = x1 - x0, h = y1 - y0; if (w < 1 || h < 1) return; limpa(); usa('cpacote'); vai(D.pac); recorta([x0, y0, x1, y1]); poe({ uX: D.alt, uM: [m.l, m.a] }); cheia(); limpa();
      const b = new Float32Array(w * h * 4); gl.readPixels(x0, y0, w, h, gl.RGBA, gl.FLOAT, b); for (let j = 0; j < h; j++) { D.H.set(b.subarray(j * w * 4, (j + 1) * w * 4), (y0 + j) * m.l + x0 * 4); } guarda(b);
    }
    // altura do chão como a malha mostra, com a água cheia
    eu.chao = (x, y) => { const m = D.m, X = M.lim(x * M.POR_Q - .5, 0, m.l - 1.001), Y = M.lim(y * M.POR_Q - .5, 0, m.a - 1.001), i = X | 0, j = Y | 0, u = X - i, v = Y - j, H = D.H, k = j * m.l + i, h = (H[k] * (1 - u) + H[k + 1] * u) * (1 - v) + (H[k + m.l] * (1 - u) + H[k + m.l + 1] * u) * v, g = M.canalEm(m, 'agua', M.lim(x, 0, m.larg), M.lim(y, 0, m.alt)); return h + M.sua(.34, .6, g) * .34 - .13 * M.sua(.36, .52, g); };
    const alisa = () => { const d = motor.dentro(); if (d.liso) { D.alt = d.alt; return; } if (!D.al) D.al = alvo([tex(D.m.l, D.m.a, gl.R16F)]); limpa(); usa('cliso'); vai(D.al); poe({ uX: d.alt }); cheia(); D.alt = D.al.ts[0]; };
    const sobeAgua = () => { gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, D.ag.t); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 1); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, 0, D.m.l, D.m.a, gl.RGBA, gl.UNSIGNED_BYTE, D.m.chaoB); };

    function monta(desliza) {
      const t0 = agora(), m = motor.atual(), V = D, igual = V && V.m.larg === m.larg && V.m.alt === m.alt, Z = Math.min(64, Math.floor(Math.min(gl.getParameter(gl.MAX_TEXTURE_SIZE), motor.nivel > 1 ? 2048 : motor.leve || motor.nivel ? 3072 : 4096) / Math.max(m.larg, m.alt))), l = m.larg * Z, a = m.alt * Z, n = niveis(l, a), novo = () => alvo([tex(l, a, gl.RGBA8, { niv: n }), tex(l, a, gl.RGBA8, { niv: n })]);
      // no mundo a janela anda de quadra em quadra: o que já estava pintado só muda de lugar
      const LM = 1 << 18, dx = V ? m.ox - V.m.ox - Math.round((m.ox - V.m.ox) / LM) * LM : 0, dy = V ? m.oy - V.m.oy : 0, anda = desliza && igual && V.cen === motor.tema && Math.abs(dx) < m.larg - 20 && Math.abs(dy) < m.alt - 20;
      D = { m, cen: motor.tema, T: M.TEMAS[motor.tema], P: motor.pecas(), Z, fundo: 1.15, gru: new Map(), vaos: [], lis: null }; if (igual) D.fundo = V.fundo; for (const k of ['at', 'at2', 'ht', 'lm', 'ag', 'pac', 'H', 'al']) if (igual && V[k]) D[k] = V[k];
      if (V) larga(V); if (!anda) motor.termina();
      if (V) { V.vaos.forEach(v => gl.deleteVertexArray(v)); V.gru.forEach(soltaGrupo); (V.bufs || []).forEach(b => gl.deleteBuffer(b)); if (!igual) { ['at', 'at2', 'ht', 'lm', 'pac', 'al'].forEach(k => solta(V[k])); gl.deleteTexture(V.ag.t); } } D.bufs = [];
      if (!igual) { D.at = novo(); D.at.ts.forEach(t => fino(gl.TEXTURE_2D, t.t)); D.ht = alvo([tex(m.larg * 16, m.alt * 16, gl.R16F)]); D.lm = alvo([tex(m.larg * 12, m.alt * 12, f16), tex(m.larg * 12, m.alt * 12, f16)]); D.ag = tex(m.l, m.a, gl.RGBA8); D.pac = alvo([tex(m.l / 4, m.a, CHEIO, { perto: true })]); D.H = new Float32Array(m.l * m.a); }
      let falta = [{ x0: 0, y0: 0, x1: m.larg, y1: m.alt }];
      if (anda) { const B = 6, x0 = dx < 0 ? B - dx : 0, y0 = dy < 0 ? B - dy : 0, x1 = dx > 0 ? m.larg - B - dx : m.larg, y1 = dy > 0 ? m.alt - B - dy : m.alt, velho = D.at, C0 = gl.COLOR_ATTACHMENT0, R = [x0 * Z, y0 * Z, x1 * Z, y1 * Z]; D.at = D.at2 || novo(); D.at2 = null; D.at.ts.forEach(t => fino(gl.TEXTURE_2D, t.t)); limpa(); gl.bindFramebuffer(gl.READ_FRAMEBUFFER, velho.fb); gl.bindFramebuffer(gl.DRAW_FRAMEBUFFER, D.at.fb);
        // copiar com copyTexSubImage2D fazia o Chrome no Windows perder o que se pinta depois nessa textura
        for (let i = 0; i < 2; i++) { gl.readBuffer(C0 + i); gl.drawBuffers(i ? [gl.NONE, C0 + 1] : [C0, gl.NONE]); gl.blitFramebuffer(R[0] + dx * Z, R[1] + dy * Z, R[2] + dx * Z, R[3] + dy * Z, ...R, gl.COLOR_BUFFER_BIT, gl.NEAREST); } gl.drawBuffers([C0, C0 + 1]); gl.readBuffer(C0); if (motor.leve || motor.nivel) solta(velho); else D.at2 = velho; falta = [{ x0: 0, y0: 0, x1: m.larg, y1: y0 }, { x0: 0, y0: y1, x1: m.larg, y1: m.alt }, { x0: 0, y0, x1: x0, y1 }, { x0: x1, y0, x1: m.larg, y1 }].filter(r => r.x1 > r.x0 && r.y1 > r.y0); }
      const T = [agora()], tq = () => T.push(agora()); if (anda) { motor.obra(foco, 1); rascunho(falta); } else veste(falta); tq(); alisa(); if (anda) arrasta(V.H, dx, dy); else leAltura(); tq(); sobeAgua(); tq(); D.ped = []; for (let y = 0; y < m.alt; y += LADO) for (let x = 0; x < m.larg; x += LADO) if (abertoEm(x, y)) D.ped.push([x, y]); tq(); pecas(true); tq(); eu.info.etapas = T.slice(1).map((t, i) => Math.round(t - T[i])); eu.info.monta = Math.round(agora() - t0); eu.info.andou = anda;
    }
    const abertoEm = (x, y) => { const k = D.m.masc; if (!k) return true; const Q = M.POR_Q, l = D.m.l, x1 = Math.min(l - 1, (x + LADO) * Q), y1 = Math.min(D.m.a - 1, (y + LADO) * Q); for (let j = y * Q; j <= y1; j += 3) for (let i = x * Q; i <= x1; i += 3) if (k[(j * l + i) * 2] > 120) return true; return false; };
    // depois de pintar: na hora, só o pedaço mexido; alturas, luzes e peças assentam em seguida
    function pintou(r) { const q = M.POR_Q; veste([{ x0: r.x0 / q - 2.5, y0: r.y0 / q - 2.5, x1: r.x1 / q + 2.5, y1: r.y1 / q + 2.5 }]); alisa(); sobeAgua(); D.sombra = null; const b = { x0: r.x0 - 30, y0: r.y0 - 30, x1: r.x1 + 30, y1: r.y1 + 30 }; if (D.assenta) D.assenta.r = M.junta([D.assenta.r, b]); else D.assenta = { r: b, t: agora() }; }
    function assenta() { leAltura(D.assenta.r); D.assenta = null; pecas(true); }
    function sincroniza() {
      const v = motor.vez; let novidade = false; if (!D || vez.mapa !== v.mapa) { const segue = D && v.desliza && vez.mapa === v.mapa - 1; vez = { ...v }; monta(segue); motor.mexidos = []; vez.pecas = motor.vez.pecas; return; }
      { const o = motor.obra(foco, motor.nivel ? 1 : 2); if (o) { if (o[0]) { veste(o[2].map(([i, j]) => ({ x0: i * 16, y0: j * 16, x1: Math.min(D.m.larg, i * 16 + 16), y1: Math.min(D.m.alt, j * 16 + 16) }))); if (!motor.fila()) { alisa(); pedeAltura(); D.sombra = null; } } else rascunho(o[1]); alisa(); } }
      if (motor.mexidos.length) { const r = M.junta(motor.mexidos); motor.mexidos = []; pintou(r); novidade = true; } if (vez.pecas !== v.pecas) { vez.pecas = v.pecas; pecas(false); } if (D.novo) { D.novo = false; pecas(true); } if (chegaAltura(false)) { pecas(true); novidade = true; }
      if (D.assenta && (!novidade || agora() - D.assenta.t > 160)) assenta(); eu.falta = !!(D.assenta || D.le || motor.fila());
    }

    // malha do chão: pedaços de 4x4 quadrados, três finuras
    const LADO = 4; const grade = {}; const bufC = gl.createBuffer(); let vaoC = null;
    function gradeDe(n) { if (grade[n]) return grade[n]; const w = n + 3, I = new Uint16Array((w - 1) * (w - 1) * 6); let k = 0; for (let j = 0; j < w - 1; j++) for (let i = 0; i < w - 1; i++) { const a = j * w + i; I[k++] = a; I[k++] = a + 1; I[k++] = a + w; I[k++] = a + 1; I[k++] = a + w + 1; I[k++] = a + w; } gl.bindVertexArray(null); const b = gl.createBuffer(); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, b); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, I, gl.STATIC_DRAW); return grade[n] = { b, c: k, n }; }
    const vetores = (dad, passo, ats) => { const v = gl.createVertexArray(), b = gl.createBuffer(); D.vaos.push(v); D.bufs.push(b); gl.bindVertexArray(v); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, dad, gl.STATIC_DRAW); ats.forEach(([i, n, o]) => { gl.enableVertexAttribArray(i); gl.vertexAttribPointer(i, n, gl.FLOAT, false, passo, o); }); gl.bindVertexArray(null); return { v, b, n: dad.byteLength / passo }; };

    // a beira da maquete: o contorno do que está aberto, seja qual for a forma
    function beira() {
      const m = D.m, V = [], Q = M.POR_Q, k = m.masc, lado = (x0, y0, x1, y1, nx, ny) => { for (const [x, y, b] of [[x0, y0, 0], [x1, y1, 0], [x1, y1, 1], [x0, y0, 0], [x1, y1, 1], [x0, y0, 1]]) V.push(x, y, b, nx, ny); };
      if (!k) { const px = (n, f) => { for (let i = 0; i < n * 6; i++) f(i / 6, (i + 1) / 6); }; px(m.larg, (a, b) => { lado(a, 0, b, 0, 0, -1); lado(a, m.alt, b, m.alt, 0, 1); }); px(m.alt, (a, b) => { lado(0, a, 0, b, -1, 0); lado(m.larg, a, m.larg, b, 1, 0); }); }
      else { const l = m.l, a = m.a, v = (i, j) => i < 0 || j < 0 || i >= l || j >= a ? 0 : k[(j * l + i) * 2], C = 127.5;
        for (let j = -1; j < a; j++) for (let i = -1; i < l; i++) { const p = v(i, j), q = v(i + 1, j), r = v(i + 1, j + 1), s = v(i, j + 1), c = (p > C) + (q > C) + (r > C) + (s > C); if (!c || c === 4) continue; const e = [], c1 = (u, w) => (C - u) / (w - u); if ((p > C) !== (q > C)) e.push([c1(p, q), 0]); if ((q > C) !== (r > C)) e.push([1, c1(q, r)]); if ((s > C) !== (r > C)) e.push([c1(s, r), 1]); if ((p > C) !== (s > C)) e.push([0, c1(p, s)]);
          let nx = p + s - q - r, ny = p + q - s - r; const h = Math.hypot(nx, ny) || 1; nx /= h; ny /= h; const X = u => M.lim((i + .5 + u) / Q, 0, m.larg), Y = u => M.lim((j + .5 + u) / Q, 0, m.alt); for (let z = 0; z + 1 < e.length; z += 2) lado(X(e[z][0]), Y(e[z][1]), X(e[z + 1][0]), Y(e[z + 1][1]), nx, ny); } }
      D.bei = vetores(new Float32Array(V), 20, [[0, 3, 0], [1, 2, 12]]);
    }

    // paredes: caixas com quina quebrada
    function paredes() {
      const w = D.T.parede, e = w.esp / 2, ch = .045, V = [], pt = {}, no = (x, y) => x.toFixed(2) + ',' + y.toFixed(2), segs = D.m.paredes.filter(q => !q.t); segs.forEach(s => { pt[no(s.x1, s.y1)] = (pt[no(s.x1, s.y1)] || 0) + 1; pt[no(s.x2, s.y2)] = (pt[no(s.x2, s.y2)] || 0) + 1; });
      const quad = (a, b, c, d, n, us) => { [[a, 0], [b, 1], [c, 2], [a, 0], [c, 2], [d, 3]].forEach(([p, i]) => V.push(p[0], p[1], p[2], n[0], n[1], n[2], us[i][0], us[i][1])); };
      // trechos curtos acompanham o chão que sobe e desce
      for (const s0 of segs) { const L0 = Math.hypot(s0.x2 - s0.x1, s0.y2 - s0.y1); if (L0 < .01) continue; const n = Math.ceil(L0 / 1.01); for (let k = 0; k < n; k++) { const s = { x1: M.mis(s0.x1, s0.x2, k / n), y1: M.mis(s0.y1, s0.y2, k / n), x2: M.mis(s0.x1, s0.x2, (k + 1) / n), y2: M.mis(s0.y1, s0.y2, (k + 1) / n) }, dx = s.x2 - s.x1, dy = s.y2 - s.y1, L = L0 / n, tx = dx / L, ty = dy / L, nx = -ty, ny = tx, ponta = (x, y) => pt[no(x, y)] > 1 ? e * (Math.abs(tx * ty) > .01 ? .5 : 1) : 0, e1 = k ? 0 : ponta(s0.x1, s0.y1), e2 = k < n - 1 ? 0 : ponta(s0.x2, s0.y2);
        const A = [s.x1 - tx * e1, s.y1 - ty * e1], B = [s.x2 + tx * e2, s.y2 + ty * e2], u0 = A[0] * tx + A[1] * ty, u1 = B[0] * tx + B[1] * ty, at = (p, o, z) => [p[0] + nx * o, p[1] + ny * o, z], q = e - ch;
        quad(at(A, -q, 1), at(B, -q, 1), at(B, q, 1), at(A, q, 1), [0, 0, 1], [[u0, -q], [u1, -q], [u1, q], [u0, q]]);
        for (const f of [-1, 1]) { const N = [nx * f, ny * f]; quad(at(A, q * f, 1), at(B, q * f, 1), at(B, e * f, 0), at(A, e * f, 0), [N[0] * .7, N[1] * .7, .71], [[u0, 0], [u1, 0], [u1, .1], [u0, .1]]); quad(at(A, e * f, 0), at(B, e * f, 0), at(B, e * f, -1), at(A, e * f, -1), [N[0], N[1], 0], [[u0, 0], [u1, 0], [u1, 1], [u0, 1]]); }
        for (const [p, f, tem] of [[A, -1, !k], [B, 1, k === n - 1]]) { if (!tem) continue; const N = [tx * f, ty * f, 0], v = p[0] * nx + p[1] * ny; quad(at(p, -e, 0), at(p, e, 0), at(p, e, -1), at(p, -e, -1), N, [[v - e, 0], [v + e, 0], [v + e, 1], [v - e, 1]]); quad(at(p, -q, 1), at(p, q, 1), at(p, e, 0), at(p, -e, 0), N, [[v - q, 0], [v + q, 0], [v + e, 0], [v - e, 0]]); } } }
      if (!D.par) D.par = vetores(new Float32Array(V), 32, [[0, 3, 0], [1, 3, 12], [2, 2, 24]]); else { gl.bindVertexArray(null); gl.bindBuffer(gl.ARRAY_BUFFER, D.par.b); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(V), gl.DYNAMIC_DRAW); D.par.n = V.length / 8; }
    }

    // ---------- peças em pé, agrupadas por desenho. Só o grupo que mudou é refeito
    const soltaGrupo = h => { gl.deleteVertexArray(h.v); gl.deleteBuffer(h.b); }, portaDe = w => { const f = D.P && D.P.fam[w.t === 1 ? 'porta' : w.t === 2 ? 'janela' : 'porta_aberta']; return f && f[0]; };
    function pecas(tudo) {
      const m = D.m, P = D.P, vis = M.aVista(m, P), sinal = m.paredes.map(w => w.x1 + ' ' + w.y1 + ' ' + w.x2 + ' ' + w.y2 + ' ' + w.t).join('|'), muro = tudo || sinal !== D.sinal, mexe = new Set(), chao = []; let acende = tudo; D.sinal = sinal; if (!P) { if (muro) paredes(); D.lis = vis.slice(); return; }
      const difere = o => { const q = P.por[o.p]; if (!q) return; if (q.chato) { const r = Math.hypot(q.lx, q.ly) * o.e * .55 + .3; chao.push({ x0: o.x - r, y0: o.y - r, x1: o.x + r, y1: o.y + r }); } else mexe.add(q.id); if (q.emite) acende = true; };
      if (tudo) { D.gru.forEach(soltaGrupo); D.gru.clear(); } else { const a = new Set(D.lis), b = new Set(vis); for (const o of D.lis) if (!b.has(o)) difere(o); for (const o of vis) if (!a.has(o)) difere(o); if (muro) for (const f of ['porta', 'janela', 'porta_aberta']) if (P.fam[f]) mexe.add(P.fam[f][0].id); }
      D.lis = vis.slice(); if (muro) paredes(); if (chao.length) veste(chao.length > 12 ? [M.junta(chao)] : chao);
      if (tudo || mexe.size) { const G = new Map(), pega = q => { if (!tudo && !mexe.has(q.id)) return null; let h = G.get(q.id); if (!h) G.set(q.id, h = { q, d: [] }); return h.d; };
        for (const w of m.paredes) if (w.t) { const q = portaDe(w), d = q && pega(q); if (d) junta(d, q, (w.x1 + w.x2) / 2, (w.y1 + w.y2) / 2, Math.atan2(w.y2 - w.y1, w.x2 - w.x1), Math.hypot(w.x2 - w.x1, w.y2 - w.y1), false, true); }
        for (const o of vis) { const q = P.por[o.p], d = q && !q.chato && dentroDaBeira(o) && pega(q); if (d) junta(d, q, o.x, o.y, o.g, o.e, o.f, false); }
        for (const id of mexe) if (!G.has(id) && D.gru.has(id)) { soltaGrupo(D.gru.get(id)); D.gru.delete(id); }
        G.forEach((h, id) => { if (D.gru.has(id)) soltaGrupo(D.gru.get(id)); D.gru.set(id, grupo(h)); }); D.sombra = null; } else if (muro) D.sombra = null;
      if (D.fan) { soltaGrupo(D.fan); D.fan = null; } const z = motor.fantasma, q = z && P.por[z.p]; if (q && !q.chato) { const h = { q, d: [] }; junta(h.d, q, z.x, z.y, z.g, z.e, z.f, false); D.fan = grupo(h); D.sombra = null; }
      if (acende || muro) luzes();
    }
    const dentroDaBeira = o => { const m = D.m; if (o.x < 0 || o.y < 0 || o.x > m.larg || o.y > m.alt) return false; return !m.masc || m.masc[(Math.min(m.a - 1, o.y * M.POR_Q | 0) * m.l + Math.min(m.l - 1, o.x * M.POR_Q | 0)) * 2] > 120; };
    const junta = (d, q, x, y, g, e, f, porta) => { const r = M.Sorte(((x + D.m.ox) * 971 + (y + D.m.oy) * 1373 | 0) + 5), v = q.grupo === 'natureza' ? .07 : .03, k = 1 + (r() - .5) * v * 2; d.push(x, y, g, e, f ? -1 : 1, eu.chao(x, y), porta ? 1 : 0, q.grupo === 'construcoes' && e > 1.2 ? 1 - .8 / e : 0, k * (1 + (r() - .5) * v), k, k * (1 + (r() - .5) * v)); };
    function grupo(h) {
      const mod = modelos[D.cen], p = h.p = mod && mod.por[h.q.id]; h.t = p ? 'modelo' : 'erguida'; h.n = h.d.length / 11; h.d = new Float32Array(h.d); h.raio = Math.hypot(h.q.lx, h.q.ly) / 2 + h.q.altura * .5; h.v = gl.createVertexArray(); h.b = gl.createBuffer(); gl.bindVertexArray(h.v); for (const i of [4, 5, 6]) { gl.enableVertexAttribArray(i); gl.vertexAttribDivisor(i, 1); }
      if (p) { const o = p.ov * 16; gl.bindBuffer(gl.ARRAY_BUFFER, mod.vb); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 3, gl.UNSIGNED_SHORT, false, 16, o); gl.enableVertexAttribArray(3); gl.vertexAttribPointer(3, 2, gl.UNSIGNED_BYTE, true, 16, o + 6); gl.enableVertexAttribArray(1); gl.vertexAttribPointer(1, 2, gl.BYTE, true, 16, o + 8); gl.enableVertexAttribArray(2); gl.vertexAttribPointer(2, 4, gl.UNSIGNED_BYTE, true, 16, o + 12); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, mod.ib); h.c = p.t * 3; }
      else { h.gx = Math.max(6, Math.round(h.q.lx * 14)); h.gy = Math.max(6, Math.round(h.q.ly * 14)); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, malhaPlana(h.gx, h.gy)); h.c = h.gx * h.gy * 6; } gl.bindVertexArray(null); return h;
    }
    // só vai para a placa o que aparece, e o que está longe vai na versão magra
    const LE = motor.leve ? 1.8 : 1; let mala = new Float32Array(44 * 256);
    function separa(h, com, vis) {
      const n = h.n, d = h.d, L = h.p && h.p.nv, c = [0, 0, 0]; if (mala.length < n * 33) mala = new Float32Array(n * 44); const cap = n * 11; for (let i = 0; i < n; i++) { const o = i * 11, x = d[o], y = d[o + 1], e = d[o + 3]; let v = vis.v[Math.min(vis.a - 1, Math.max(0, y / LADO | 0)) * vis.l + Math.min(vis.l - 1, Math.max(0, x / LADO | 0))]; if (!v) { if (h.raio * e < 1.1 || !com.ve(x, y, h.raio * e + 1)) continue; v = com.z; } const k = !L || eu.cheio ? 0 : v * e < 15 * LE ? 2 : v * e < 34 * LE ? 1 : 0, w = k * cap + c[k]++ * 11; for (let j = 0; j < 11; j++) mala[w + j] = d[o + j]; }
      const t = c[0] + c[1] + c[2]; if (!t) return c; gl.bindBuffer(gl.ARRAY_BUFFER, h.b); gl.bufferData(gl.ARRAY_BUFFER, t * 44, gl.DYNAMIC_DRAW); let o = 0; for (let k = 0; k < 3; k++) if (c[k]) { gl.bufferSubData(gl.ARRAY_BUFFER, o, mala, k * cap, c[k] * 11); o += c[k] * 44; } return c;
    }
    const planas = {}; const malhaPlana = (gx, gy) => { const k = gx + 'x' + gy; if (planas[k]) return planas[k]; const I = new Uint32Array(gx * gy * 6), w = gx + 1; let n = 0; for (let j = 0; j < gy; j++) for (let i = 0; i < gx; i++) { const a = j * w + i; I[n++] = a; I[n++] = a + 1; I[n++] = a + w; I[n++] = a + 1; I[n++] = a + w + 1; I[n++] = a + w; } const b = planas[k] = gl.createBuffer(); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, b); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, I, gl.STATIC_DRAW); return b; };
    function luzes() {
      const lu = [], m = D.m, P = D.P, poeL = (q, x, y, g, e, f) => { if (!q || !q.emite) return; const c = Math.cos(g), s = Math.sin(g), ex = q.emite.x * e * (f ? -1 : 1), ey = q.emite.y * e, mi = e < .55 ? e : 1, mx = Math.max(q.lx, q.ly); lu.push(x + c * ex - s * ey, y + s * ex + c * ey, (2.6 + q.emite.f * 1.8) * Math.sqrt(e) + (mx > 3.5 ? mx * .45 * mi : 0), Math.max(.9, Math.min(2.4, q.altura * e + .5)), ...q.emite.c.map(z => z * q.emite.f * (mi < 1 ? .5 : 1)), mx * e * .5); };
      if (P) { for (const w of m.paredes) if (w.t) poeL(portaDe(w), (w.x1 + w.x2) / 2, (w.y1 + w.y2) / 2, Math.atan2(w.y2 - w.y1, w.x2 - w.x1), Math.hypot(w.x2 - w.x1, w.y2 - w.y1), false); for (const o of M.aVista(m, P)) poeL(P.por[o.p], o.x, o.y, o.g, o.e, o.f); }
      D.lampadas = lu.length / 8; teto(); limpa(); vai(D.lm); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT); if (!lu.length) return; if (!D.lv) { D.lv = gl.createVertexArray(); D.lb = gl.createBuffer(); D.vaos.push(D.lv); D.bufs.push(D.lb); gl.bindVertexArray(D.lv); gl.bindBuffer(gl.ARRAY_BUFFER, D.lb); [0, 1].forEach(i => { gl.enableVertexAttribArray(i); gl.vertexAttribPointer(i, 4, gl.FLOAT, false, 32, i * 16); gl.vertexAttribDivisor(i, 1); }); } gl.bindVertexArray(D.lv); gl.bindBuffer(gl.ARRAY_BUFFER, D.lb); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(lu), gl.DYNAMIC_DRAW); usa('luz'); poe({ uM: [m.larg, m.alt], uHt: D.ht.ts[0] }); gl.enable(gl.BLEND); gl.blendEquation(gl.FUNC_ADD); gl.blendFunc(gl.ONE, gl.ONE); gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, D.lampadas); gl.disable(gl.BLEND);
    }

    // ---------- desenho da cena (câmera ou sombra)
    function cena(com, so) {
      const s = so ? 'S' : '', de = com.de, mt = de.mat, m = D.m, z = so ? 24 : com.z; com = { ...com, uAlt: D.alt, uAg: D.ag, uM: [m.larg, m.alt], uMk: de.masc, uSo: so ? 1 : 0, uO: [m.ox, m.oy], uSem: m.semNum % 9973, uMc: mt.cor, uMn: mt.nor, uRoc: 8, uFundoZ: D.fundo };
      const pas = z / M.POR_Q >= 2 || so ? 1 : z / M.POR_Q >= 1 ? 2 : 4, n = LADO * M.POR_Q / pas, g = gradeDe(n), vis = D.ped.filter(p => com.ve(p[0] + LADO / 2, p[1] + LADO / 2, LADO)); let tri = g.c / 3 * vis.length; const VI = { l: Math.ceil(m.larg / LADO), a: Math.ceil(m.alt / LADO) }; VI.v = new Float32Array(VI.l * VI.a); for (const p of vis) VI.v[p[1] / LADO * VI.l + p[0] / LADO] = com.perto ? com.perto(p[0] + LADO / 2, p[1] + LADO / 2) : z;
      if (!vaoC) { vaoC = gl.createVertexArray(); gl.bindVertexArray(vaoC); gl.bindBuffer(gl.ARRAY_BUFFER, bufC); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0); gl.vertexAttribDivisor(0, 1); }
      gl.bindVertexArray(vaoC); gl.bindBuffer(gl.ARRAY_BUFFER, bufC); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(vis.flat()), gl.DYNAMIC_DRAW); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, g.b); usa('chao' + s); poe({ ...com, uN: n, uPasso: LADO / n, uA0: D.at.ts[0], uA1: D.at.ts[1], uOnda: D.T.ondas }); if (vis.length) gl.drawElementsInstanced(gl.TRIANGLES, g.c, gl.UNSIGNED_SHORT, 0, vis.length);
      if (!com.solto && !(m.z > 0)) { if (!D.bei) beira(); usa('corte' + s); gl.bindVertexArray(D.bei.v); poe({ ...com, uTc: [D.fundo, 0, 0], uA0b: D.at.ts[0] }); gl.drawArrays(gl.TRIANGLES, 0, D.bei.n); tri += D.bei.n / 3; }
      if (D.par && D.par.n) { const w = D.T.parede; usa('parede' + s); poe({ ...com, uAltP: w.alt, uCorte: eu.corte, uNeon: w.neon ? 1 : 0, uNe: (w.neon || ['#000000', '#000000']).flatMap(M.hex), uTin: M.hex(D.T.arte.tinta) }); gl.bindVertexArray(D.par.v); gl.drawArrays(gl.TRIANGLES, 0, D.par.n); tri += D.par.n / 3; }
      const P = D.P, L = [...D.gru.values()].sort((a, b) => a.t < b.t ? 1 : a.t > b.t ? -1 : 0); if (D.fan) L.push(D.fan); let ult = ''; for (const h of L) { if (ult !== h.t) { ult = h.t; usa(h.t + s); poe({ ...com, ...de.cobre, uCli: de.clima, uTemC: de.usa.some(z => z) ? 1 : 0, uCorte: eu.corte, uF: [P.l, P.a], uD: P.d, uCor: P.cor, uRel: P.rel, uBri: P.bri }); }
        const q = h.q, c = separa(h, com, VI); if (!(c[0] + c[1] + c[2])) continue; gl.bindVertexArray(h.v); poe({ uRe: [q.x, q.y, q.w, q.h], uAltura: q.altura }); if (h.p) poe({ uMin: h.p.min, uTam: h.p.tam }); else poe({ uG: [h.gx, h.gy] }); let o = 0; for (let k = 0; k < 3; k++) { if (!c[k]) continue; gl.vertexAttribPointer(4, 4, gl.FLOAT, false, 44, o); gl.vertexAttribPointer(5, 4, gl.FLOAT, false, 44, o + 16); gl.vertexAttribPointer(6, 3, gl.FLOAT, false, 44, o + 32); o += c[k] * 44; const nv = h.p && h.p.nv[k]; if (nv) gl.drawElementsInstanced(gl.TRIANGLES, nv.t * 3, gl.UNSIGNED_SHORT, nv.o * 2, c[k]); else gl.drawElementsInstanced(gl.TRIANGLES, h.c, gl.UNSIGNED_INT, 0, c[k]); tri += (nv ? nv.t : h.c / 3) * c[k]; } }
      gl.bindVertexArray(null); return tri;
    }
    const LS = Math.min(motor.leve ? 2048 : 4096, gl.getParameter(gl.MAX_TEXTURE_SIZE)), norm = v => { const l = Math.hypot(...v) || 1; return v.map(x => x / l); }, cruz = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]; let sh = null;
    // a sombra cobre só o pedaço de chão que aparece: de perto fica nítida
    function sombra(L, c, de, solto) {
      const m = D.m, P = [[0, 0], [c.l, 0], [0, c.a], [c.l, c.a], [c.l / 2, 0], [c.l / 2, c.a]].map(([x, y]) => { const [o, d] = c.raio(x, y), t = d[2] < -.05 ? -o[2] / d[2] : 1e3; return [M.lim(o[0] + d[0] * t, -1, m.larg + 1), M.lim(o[1] + d[1] * t, -1, m.alt + 1)]; }), xs = P.map(p => p[0]), ys = P.map(p => p[1]); let x = (Math.min(...xs) + Math.max(...xs)) / 2, y = (Math.min(...ys) + Math.max(...ys)) / 2, r = Math.max(6, Math.hypot(Math.max(...xs) - x, Math.max(...ys) - y)) + 2.5; r = Math.pow(1.25, Math.ceil(Math.log(r) / Math.log(1.25))); const T = Math.hypot(m.larg, m.alt) / 2 + 1; if (r > T * .8) { r = T; x = m.larg / 2; y = m.alt / 2; } else { const s = r * .12; x = Math.round(x / s) * s; y = Math.round(y / s) * s; r *= 1.13; }
      const ch = [...L.dir, eu.corte, x, y, r, solto ? 1 : 0].map(v => (+v).toFixed(3)).join(); if (D.sombra === ch) return; D.sombra = ch; if (!sh) sh = alvo([], tex(LS, LS, gl.DEPTH_COMPONENT24, { sombra: true }));
      const l = L.dir, a = norm([-l[1], l[0], 0]), b = cruz(l, a), ce = v => x * v[0] + y * v[1], vz = 7 * Math.abs(b[2]) + 1, C = [0, m.larg].flatMap(X => [0, m.alt].flatMap(Y => [-D.fundo, 8].map(Z => X * l[0] + Y * l[1] + Z * l[2]))), F = [[ce(a) - r, ce(a) + r], [ce(b) - r * Math.max(.4, l[2]) - vz, ce(b) + r * Math.max(.4, l[2]) + vz], [Math.min(...C) - .3, Math.max(...C) + .3]], e = [a, b, l].map((v, i) => { const q = F[i], s = 2 / (q[1] - q[0]) * (i === 2 ? -1 : 1); return [v[0] * s, v[1] * s, v[2] * s, -(q[0] + q[1]) / 2 * s]; });
      D.sm = new Float32Array([e[0][0], e[1][0], e[2][0], 0, e[0][1], e[1][1], e[2][1], 0, e[0][2], e[1][2], e[2][2], 0, e[0][3], e[1][3], e[2][3], 1]); D.px = Math.max(.045, r / 1400) / (F[0][1] - F[0][0]);
      limpa(); vai(sh); gl.enable(gl.DEPTH_TEST); gl.depthFunc(gl.LEQUAL); gl.clearDepth(1); gl.clear(gl.DEPTH_BUFFER_BIT); gl.enable(gl.POLYGON_OFFSET_FILL); gl.polygonOffset(1.5, 2); const R = r + 14; cena({ uSM: D.sm, de, solto, ve: (X, Y) => Math.abs(X - x) < R && Math.abs(Y - y) < R }, true); limpa();
    }

    // ---------- câmera: giro e inclinação em radianos, z = pixels por quadrado no alvo
    eu.camera = (v, l, a) => {
      const g = v.g, i = v.i, sg = Math.sin(g), cg = Math.cos(g), si = Math.sin(i), ci = Math.cos(i), u0 = [sg, -cg, 0], r = [cg, sg, 0], f = [u0[0] * si, u0[1] * si, -ci], u = [u0[0] * ci, u0[1] * ci, si], t = Math.tan(v.fov / 2), d = a / 2 / v.z / t, m = motor.atual(), R = Math.hypot(m.larg, m.alt) + 14, o = [v.x, v.y, v.h || 0];
      const c = { r, u, f, t: o, d, tan: t, asp: l / a, n: Math.max(.3, d - R), F: d + R, l, a };
      c.proj = p => { const q = [p[0] - o[0], p[1] - o[1], p[2] - o[2]], e = b => q[0] * b[0] + q[1] * b[1] + q[2] * b[2], w = e(f) + d; return [(e(r) / (w * t * c.asp) * .5 + .5) * l, (.5 - e(u) / (w * t) * .5) * a, w]; };
      c.raio = (sx, sy) => { const X = (sx / l * 2 - 1) * t * c.asp, Y = (1 - sy / a * 2) * t; return [[0, 1, 2].map(k => o[k] - f[k] * d), norm([0, 1, 2].map(k => f[k] + r[k] * X + u[k] * Y))]; };
      return c;
    };
    // ponto do chão debaixo do cursor
    eu.aponta = (c, sx, sy) => { if (!D) return null; const [o, d] = c.raio(sx, sy); if (d[2] > -.02) return null; const m = D.m, fim = (-3 - o[2]) / d[2]; let t = (6 - o[2]) / d[2]; for (let k = 0; k < 900 && t < fim; k++) { const x = o[0] + d[0] * t, y = o[1] + d[1] * t, z = o[2] + d[2] * t; if (x > 0 && y > 0 && x < m.larg && y < m.alt) { const h = eu.chao(x, y); if (z <= h + .01) return [x, y, h]; t += Math.max(.02, (z - h) * .35); } else t += .08; } return null; };

    // ---------- alvos de tela e quadro
    function alvos(l, a) {
      const h = [Math.ceil(l / 2), Math.ceil(a / 2)], q = [Math.ceil(l / 4), Math.ceil(a / 4)], Q = { l, a, cena: alvo([tex(l, a, f16, { niv: 6 }), tex(l, a, f16)], tex(l, a, gl.DEPTH_COMPONENT24, { perto: true })), ao: alvo([tex(...h, gl.RG16F)]), ao2: alvo([tex(...h, gl.RG16F)]), c1: alvo([tex(...q, f16)]), c2: alvo([tex(...q, f16)]), es: alvo([tex(...h, f16)]), topo: null };
      if (eu.msaa > 1) { const fb = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, fb); const rb = [[f16, gl.COLOR_ATTACHMENT0], [f16, gl.COLOR_ATTACHMENT1], [gl.DEPTH_COMPONENT24, gl.DEPTH_ATTACHMENT]].map(([f, at]) => { const r = gl.createRenderbuffer(); gl.bindRenderbuffer(gl.RENDERBUFFER, r); gl.renderbufferStorageMultisample(gl.RENDERBUFFER, eu.msaa, f, l, a); gl.framebufferRenderbuffer(gl.FRAMEBUFFER, at, gl.RENDERBUFFER, r); return r; }); gl.drawBuffers([gl.COLOR_ATTACHMENT0, gl.COLOR_ATTACHMENT1]); if (gl.checkFramebufferStatus(gl.FRAMEBUFFER) !== gl.FRAMEBUFFER_COMPLETE) { rb.forEach(r => gl.deleteRenderbuffer(r)); gl.deleteFramebuffer(fb); eu.msaa = 1; } else { Q.ms = { fb, rb, ts: [], l, a }; Q.res = [0, 1].map(k => { const b = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, b); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, Q.cena.ts[k].t, 0); return b; }); } }
      return Q;
    }
    const soltaAlvos = Q => { if (!Q) return; ['cena', 'ms', 'ao', 'ao2', 'c1', 'c2', 'es', 'topo'].forEach(k => solta(Q[k])); (Q.res || []).forEach(f => gl.deleteFramebuffer(f)); };
    const desce = Q => { if (!Q.ms) return; const { l, a } = Q; gl.bindFramebuffer(gl.READ_FRAMEBUFFER, Q.ms.fb); [0, 1].forEach(i => { gl.readBuffer(gl.COLOR_ATTACHMENT0 + i); gl.bindFramebuffer(gl.DRAW_FRAMEBUFFER, Q.res[i]); gl.blitFramebuffer(0, 0, l, a, 0, 0, l, a, gl.COLOR_BUFFER_BIT, gl.NEAREST); }); gl.bindFramebuffer(gl.DRAW_FRAMEBUFFER, Q.cena.fb); gl.blitFramebuffer(0, 0, l, a, 0, 0, l, a, gl.DEPTH_BUFFER_BIT, gl.NEAREST); };
    // névoa do mestre (js/nevoa.js): um ponto por célula, 255 é coberto. n: número da versão
    let vt = null, vn = -1; eu.poeVeu = (u, l, a, n) => { if (n === vn && vt && vt.l === l && vt.a === a) return; if (vt && (vt.l !== l || vt.a !== a)) { gl.deleteTexture(vt.t); vt = null; } if (!vt) vt = tex(l, a, gl.R8); vn = n; gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, vt.t); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 1); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, 0, l, a, gl.RED, gl.UNSIGNED_BYTE, u); };
    let QT = null; eu.descansa = () => { soltaAlvos(QT); QT = null; };

    /* v: {x,y,h,z,g,i,fov}; op: as opções do motor, mais cor (pincel) e solto (mundo: a beira some na névoa em vez de virar corte).
       mist: 0 = desenho de cima, 1 = maquete. peda: {L,A,x,y,l,a} desenha só um pedaço de uma imagem maior, em destino. */
    eu.quadro = (v, op, mist = 1, peda, destino) => {
      const l = peda ? peda.l : tela.width, a = peda ? peda.a : tela.height, LL = peda ? peda.L : l, AA = peda ? peda.A : a; foco = { x: v.x, y: v.y }; motor.guiado = true; limpa(); sincroniza(); limpa(); const m = D.m, T = D.T, A = T.arte, H3 = M.hex; let Q;
      if (peda) Q = peda.q || (peda.q = alvos(l, a)); else { if (QT && (QT.l !== l || QT.a !== a)) { soltaAlvos(QT); QT = null; } Q = QT = QT || alvos(l, a); }
      if (mist < 1) { if (!Q.topo) Q.topo = alvo([tex(l, a, gl.RGBA8)]); motor.quadro({ x: v.x - l / 2 / v.z, y: v.y - a / 2 / v.z, z: v.z, l, a }, op, Q.topo); limpa(); }
      const L = motor.luz(T, op.hora, false), Ld = motor.luz(T, op.hora, true), c = eu.camera(v, LL, AA), de = motor.dentro(); fino(gl.TEXTURE_2D_ARRAY, de.mat.cor); fino(gl.TEXTURE_2D_ARRAY, de.mat.nor); sombra(L, c, de, !!op.solto);
      const cs = peda ? [LL / l, AA / a, LL / l - 2 * peda.x / l - 1, AA / a - 2 * (AA - peda.y - a) / a - 1] : [1, 1, 0, 0], x0 = peda ? peda.x : 0, y0 = peda ? peda.y : 0;
      const cam = { uCr: c.r, uCu: c.u, uCf: c.f, uCt: c.t, uCp: [c.d, c.tan, c.asp, 0], uCn: [c.n, c.F], uCs: cs }, luz = { ...cam, uL: L.dir, uSol: L.sol, uCeu: L.ceu, uSolD: Ld.sol, uCeuD: Ld.ceu, uLamp: L.lamp, uLampD: Ld.lamp, uEm: L.em, uSM: D.sm, uSh: sh.dz, uLm: D.lm.ts[0], uLd: D.lm.ts[1], uPx: D.px, uT: op.tempo || 0, z: v.z, de, solto: !!op.solto };
      luz.ve = (x, y, r) => { for (const h of [0, 3]) { const p = c.proj([x, y, h]), k = r * v.z * 1.3 * c.d / Math.max(1, p[2]); if (p[0] > x0 - k && p[1] > y0 - k && p[0] < x0 + l + k && p[1] < y0 + a + k) return true; } return false; };
      luz.perto = (x, y) => v.z * c.d / Math.max(1, c.proj([x, y, 0])[2]);
      vai(Q.ms || Q.cena); gl.enable(gl.DEPTH_TEST); gl.depthFunc(gl.LEQUAL); gl.clearBufferfv(gl.COLOR, 0, [0, 0, 0, 0]); gl.clearBufferfv(gl.COLOR, 1, [0, 0, 0, 0]); gl.clearBufferfv(gl.DEPTH, 0, [1]); eu.info.tri = Math.round(cena(luz, false)); limpa(); desce(Q);
      const [cor, g1] = Q.cena.ts, dz = Q.cena.dz, TL = [l, a], papel = H3(op.fundo || '#1c1710');
      usa('ao'); vai(Q.ao); poe({ ...cam, uDz: dz, uG1: g1, uTl: TL, uZ: v.z }); cheia(); usa('aob'); vai(Q.ao2); poe({ uX: Q.ao.ts[0], uD: [1, 0] }); cheia(); vai(Q.ao); poe({ uX: Q.ao2.ts[0], uD: [0, 1] }); cheia();
      gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, cor.t); gl.generateMipmap(gl.TEXTURE_2D);
      usa('espelho'); vai(Q.es); poe({ ...cam, uX: cor, uDz: dz, uG1: g1, uTl: TL, uMol: A.molhado, uCeu: L.ceu.map(x => x * .8 + .01) }); cheia();
      usa('clarao'); vai(Q.c1); poe({ uX: cor }); cheia(); const br = M.lim(v.z * .016, .35, 2.2); for (let k = 0; k < 2; k++) { const e = br * (k ? 2.6 : 1); usa('gauss'); vai(Q.c2); poe({ uX: Q.c1.ts[0], uD: [e, 0] }); cheia(); vai(Q.c1); poe({ uX: Q.c2.ts[0], uD: [0, e] }); cheia(); }
      const pn = op.pincel; usa('final'); vai(destino || null); if (!destino) gl.viewport(0, 0, l, a); poe({ ...cam, uX: cor, uG1: g1, uDz: dz, uAo: Q.ao.ts[0], uCl: Q.c1.ts[0], uEs: Q.es.ts[0], uTopo: Q.topo ? Q.topo.ts[0] : Q.c1.ts[0], uSh: sh.dz, uSM: D.sm, uTl: TL, uM: [m.larg, m.alt], uO: [m.ox, m.oy], uZ: v.z, uT: op.tempo || 0, uNev: op.nevoa || 0, uChuva: op.chuva || 0, uCli: de.clima, uTemC: de.usa.some(z => z) ? 1 : 0, uNoite: L.noite, uFundoZ: D.fundo, uMix: mist, uTin: H3(A.tinta), uSo: H3(A.sombra), uBr: H3(A.brilho), uNc: H3(T.nevoaCor), uGc: H3(A.tinta), uPapel: papel, uLin: H3(op.linha || '#6a5c44'), uPc: H3((pn && pn.cor) || '#ffffff'), uAs: [A.sat, A.contraste, A.grao, op.solto ? A.vinheta * .5 : A.vinheta], uAr: [A.traco, A.hachura], uGr: [op.grade || 0, op.gradeForca || .3], uPin: pn ? [pn.x, pn.y, pn.r, pn.ativo ? 1 : 0] : [0, 0, 0, 0], uSem: m.semNum % 9973, uSolto: op.solto ? 1 : 0, uVeuF: vt ? op.veu || 0 : 0, uVeu: vt || Q.c1.ts[0], uVeA: op.veuA || [0, 0, 0], uVeB: op.veuB || [0, 0, 0], ...motor.bruma(op) }); cheia(); limpa(); gl.bindVertexArray(null); motor.guiado = false;
    };
    /* a mesma vista numa imagem grande, em ladrilhos com folga para sombra e brilho não marcarem a emenda */
    eu.foto = async (v, op, L, A, passo) => {
      const cv = document.createElement('canvas'); cv.width = L; cv.height = A; const x = cv.getContext('2d'); if (!x) throw new Error('memoria'); const N = 1024, mg = Math.min(128, Math.ceil(v.z * .9)), T = N + 2 * mg, d = alvo([tex(T, T, gl.RGBA8)]), buf = new Uint8ClampedArray(N * N * 4), p = { L, A, l: T, a: T, x: 0, y: 0 }, vol = new Uint8ClampedArray(N * N * 4), fz = motor.fantasma; motor.fantasma = null; motor.sujaPecas(); let k = 0; const tot = Math.ceil(L / N) * Math.ceil(A / N);
      try { for (let b = 0; b < A; b += N) for (let c = 0; c < L; c += N) { p.x = c - mg; p.y = b - mg; do eu.quadro(v, { ...op, pincel: null, nitido: 1 }, 1, p, d); while (eu.falta); vai(d); gl.readPixels(mg, mg, N, N, gl.RGBA, gl.UNSIGNED_BYTE, buf); for (let j = 0; j < N; j++) vol.set(buf.subarray((N - 1 - j) * N * 4, (N - j) * N * 4), j * N * 4); x.putImageData(new ImageData(vol, N, N), c, b); passo && passo(++k / tot); await new Promise(r => setTimeout(r)); } } finally { soltaAlvos(p.q); solta(d); motor.fantasma = fz; motor.sujaPecas(); }
      return cv;
    };
    eu.sinc = () => { limpa(); sincroniza(); limpa(); gl.bindVertexArray(null); }; eu.dados = () => D; return eu;
  };
})(window.M);
