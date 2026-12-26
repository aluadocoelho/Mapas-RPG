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
  const CAM = `uniform vec3 uCr,uCu,uCf,uCt; uniform vec4 uCp; uniform vec2 uCn; uniform vec4 uCs,uPl; // uCp: distância, tangente, proporção. uPl: no reflexo de um espelho, o plano dele: o que está atrás fica de fora
vec4 proj(vec3 p){ float pl=dot(p.xy,uPl.xy)-uPl.z; p-=uCt; float w=dot(p,uCf)+uCp.x; vec4 o=vec4(vec2(dot(p,uCr)/(uCp.y*uCp.z),dot(p,uCu)/uCp.y)*uCs.xy+uCs.zw*w,(w*(uCn.y+uCn.x)-2.*uCn.y*uCn.x)/(uCn.y-uCn.x),w); if(uPl.w>0.) o.z=pl*uPl.w-w; return o; }
vec3 olho(){ return uCt-uCf*uCp.x; }
vec3 mundo(vec2 uv,float dz){ float w=uCn.x*uCn.y/(uCn.y-dz*(uCn.y-uCn.x)); vec2 q=(uv*2.-1.-uCs.zw)/uCs.xy*w*uCp.y; return uCt+uCr*q.x*uCp.z+uCu*q.y+uCf*(w-uCp.x); }
`;
  const ALT = `uniform sampler2D uAlt,uAg,uVaz; uniform vec2 uM; uniform int uTemV; // uVaz: no domínio do abismo não há água, há buraco
float alt(vec2 p){ vec2 uv=p/uM; float a=texture(uAg,uv).a,h=texture(uAlt,uv).r; if(uTemV>0&&a>.4){ vec2 d=texture(uVaz,uv).rg; if(abs(d.x*255.-5.)<.5&&d.y>.5) return h-smoothstep(.44,.66,a)*2.8; } return h+smoothstep(.34,.6,a)*.34-.13*smoothstep(.36,.52,a); }
`;
  // luz comum a chão, parede e peça
  const LUZ = `uniform vec3 uL,uSol,uCeu,uSolD,uCeuD; uniform float uLamp,uLampD,uEm; uniform sampler2D uMk; uniform mat4 uSM; uniform sampler2DShadow uSh; uniform sampler2D uLm,uLd; uniform float uPx;
layout(location=0) out vec4 o0; layout(location=1) out vec4 o1;
float ign(){ return fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715)))); }
float sombra(vec3 p,vec3 n){ vec3 q=(uSM*vec4(p+n*.035+uL*.03,1.)).xyz*.5+.5; if(q.x<0.||q.y<0.||q.x>1.||q.y>1.) return 1.; float a=ign()*6.283,s=0.; for(int k=0;k<9;k++){ float r=sqrt((float(k)+.5)/9.)*uPx,t=a+float(k)*2.39996; s+=texture(uSh,vec3(q.xy+vec2(cos(t),sin(t))*r,q.z-.0006)); } return s/9.; }
void acende(vec3 p,vec3 c,vec3 n,float em,float gl,float ao,float tinta,float alcance){ vec3 cor=pow(max(c,0.),vec3(2.2)); float nl=max(0.,dot(n,uL)),de=texture(uMk,p.xy/uM).g; vec3 sol=mix(uSol,uSolD,de),ceu=mix(uCeu,uCeuD,de); float so=nl>0.?sombra(p,n):0.;
 { float cl_=max(c.r,max(c.g,c.b)),es_=min(c.r,min(c.g,c.b)); sol=mix(sol,vec3(dot(sol,vec3(.3,.5,.2)))*vec3(.93,1.,1.10),smoothstep(.64,.82,es_)*(1.-smoothstep(.10,.18,cl_-es_))*smoothstep(-.06,.0,c.b-c.r)); } // neve: branco sem cor recebe o sol sem o amarelo, para não parecer areia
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
  /* aP.z diz que ponto do muro é aquele: 1 alto, 0 quina, -1 pé; no vão de porta e janela, 2 alto, 3 quina, 4 fundo da verga, 5 soleira, 7 peitoril; 6 e 8 são as vigas finas dos dois.
     aQ: o nó de onde sai a altura (igual para os dois lados da parede, e por isso o alto não rasga na ladeira) e a altura da folha da porta. */
  const VS_PAREDE = CAB + CAM + ALT + `layout(location=0) in vec3 aP; layout(location=1) in vec3 aN; layout(location=2) in vec2 aU; layout(location=3) in vec3 aQ; uniform float uCorte,uAltP; uniform mat4 uSM; uniform int uSo; out vec3 vP,vN; out vec2 vU; out float vV;
float assento(vec2 p){ float c=alt(p),s=c*2.; for(int k=0;k<4;k++){ vec2 d=vec2(k<2?float(k)*2.-1.:0.,k<2?0.:float(k)*2.-5.); s+=alt(p+d*.7)+alt(p+d*1.4)*.5; } return max(s/8.,c-.4); }
float pe(vec2 p){ return min(alt(p),min(min(alt(p+vec2(.5,0.)),alt(p-vec2(.5,0.))),min(alt(p+vec2(0.,.5)),alt(p-vec2(0.,.5)))))-.35; }
void main(){ float a=uAltP*uCorte,k=aP.z,sobe=smoothstep(.985,.93,-uCf.z)*smoothstep(.72,1.,uCorte); vec3 p=vec3(aP.xy,0.);
 if(k<-.5) p.z=min(pe(p.xy),assento(aQ.xy)); else if(k<1.5) p.z=assento(aQ.xy)+a-(1.-k)*.05; else if(k>6.5) p.z=alt(aQ.xy)+aQ.z*mix(.4,1.,smoothstep(.3,1.,uCorte)); else if(k>4.5&&k<5.5) p.z=alt(aQ.xy)-.012;
 else if(sobe<.01) p.z=-9.; else if(k>3.5) p.z=alt(aQ.xy)+aQ.z; else { float t=assento(aQ.xy)+a-(k-2.)*.05; p.z=mix(alt(aQ.xy)+aQ.z,t,sobe); }
 vP=p; vN=aN; vU=aU; vV=abs(k-6.)<.1||abs(k-8.)<.1?1.:0.; gl_Position=uSo>0?uSM*vec4(p,1.):proj(p); }`;
  const FS_PAREDE = CAB + CAM + ALT + LUZ + M.GLSL_RUIDO + M.GLSL_SOMBRA + `in vec3 vP,vN; in vec2 vU; in float vV; uniform sampler2DArray uMc,uMn; uniform float uCorte,uAltP,uNeon; uniform vec3 uNe[2],uTin,uVer; uniform vec2 uO; uniform int uSem;
void main(){ vec3 g=normalize(vN); bool topo=g.z>.62; vec2 qt=(vP.xy+uO)/5.,ql=vec2(vU.x,-vP.z)/3.4,q=topo?qt:ql,dx=topo?dFdx(qt):dFdx(ql),dy=topo?dFdy(qt):dFdy(ql); vec4 c=textureGrad(uMc,vec3(q,10),dx,dy),n=textureGrad(uMn,vec3(q,10),dx,dy); n.xy=n.xy*2.-1.; vec3 cor=c.rgb*mix(.7,1.,n.z); if(uTemS>0) cor=pedraS(cor,sombra(vP.xy/uM)); vec3 N=g; float e=0.,b=vP.z-alt(vP.xy),a=uAltP*uCorte;
 if(topo) N=normalize(vec3(g.xy+n.xy*.55,g.z)); else { vec3 t=normalize(vec3(-g.y,g.x,0.)); N=normalize(g+t*n.x*.6-vec3(0.,0.,1.)*n.y*.6); }
 if(vV>.5){ float l=dot(cor,vec3(.33)),r=gn(vec2(dot(vP.xy,abs(g.x)>abs(g.y)?vec2(0.,1.):vec2(1.,0.))*2.5,vP.z*26.+vU.y*22.),4)*.5+.5; cor=uVer*(.72+.42*r)*(.8+.3*l); N=g; if(uNeon>0.&&abs(g.z)<.5){ e=1.-smoothstep(.16,.24+fwidth(vU.y),abs(vU.y-.5)); cor=mix(cor,mix(uNe[1],uNe[0],smoothstep(-.12,.12,gn((vP.xy+uO)/7.,uSem+31))),e); } } // só a viga fina é de outro material: o muro passa por cima dela sem mudar de desenho
 float corte=smoothstep(.98,.6,uCorte); if(topo) cor=mix(cor*1.04,cor*.35+uTin*.12,corte*.8); float ao=topo?1.:mix(.45,1.,smoothstep(0.,.55,b));
 if(uNeon>0.){ vec3 ne=mix(uNe[0],uNe[1],smoothstep(-.12,.12,gn((vP.xy+uO)/7.,uSem+31))); float f=topo&&vV<.5&&g.z>.98?1.-smoothstep(.02,.035+fwidth(vU.y),abs(vU.y)):0.; cor=mix(cor,ne,f); e=max(e,f); }
 acende(vP,cor,N,e,n.w,ao,.9,topo?.8:1.); }`;

  // ---------------------------------------------------------------- peças
  const INST = `layout(location=4) in vec4 aI; layout(location=5) in vec4 aJ; layout(location=6) in vec3 aK; // x,y,giro,escala | espelho,altura do chão,corta,rebaixa | tom
uniform float uCorte; uniform mat4 uSM; uniform int uSo; uniform vec4 uRe; uniform vec2 uF; uniform float uD,uAltura;
vec3 leva(vec3 l){ l*=aI.w; l.x*=aJ.x; l.z*=1.-aJ.w; if(aJ.z>.5) l.z*=mix(.4,1.,smoothstep(.3,1.,uCorte)); float c=cos(aI.z),s=sin(aI.z); return vec3(aI.x+c*l.x-s*l.y,aI.y+s*l.x+c*l.y,aJ.y+l.z); }
vec3 vira(vec3 n){ n.x*=aJ.x; float c=cos(aI.z),s=sin(aI.z); return vec3(c*n.x-s*n.y,s*n.x+c*n.y,n.z); }
`;
  // uFinca: o pé da construção desce até o chão onde o terreno cai, em vez de ficar no ar. Com 2, vL.z segue negativo no trecho que desceu, e a pintura faz ali um alicerce de pedra
  const VS_MODELO = CAB + CAM + ALT + INST + `uniform float uFinca; layout(location=0) in vec3 aP; layout(location=1) in vec2 aN; layout(location=2) in vec4 aC; layout(location=3) in vec2 aG; uniform vec3 uMin,uTam;
out vec3 vP,vN,vL,vCo; out vec2 vE; out float vFo; flat out vec3 vTom; flat out vec3 vGi;
void main(){ vL=uMin+aP/4095.*uTam; vec3 n=vec3(aN,1.-abs(aN.x)-abs(aN.y)); if(n.z<0.) n.xy=(1.-abs(n.yx))*vec2(n.x>=0.?1.:-1.,n.y>=0.?1.:-1.); vN=vira(normalize(n)); vP=leva(vL); if(uFinca>0.&&vL.z<.02){ float c=min(alt(vP.xy),min(min(alt(vP.xy+vec2(.5,0.)),alt(vP.xy-vec2(.5,0.))),min(alt(vP.xy+vec2(0.,.5)),alt(vP.xy-vec2(0.,.5))))),d=aJ.y-c; if(d>.04){ float z0=vP.z; vP.z=max(c-.3*smoothstep(.04,.3,d),z0-2.5); if(uFinca>1.5) vL.z-=(z0-vP.z)/aI.w; } } vCo=aC.rgb*aC.rgb; vE=vec2(aC.a,aG.x); vFo=aG.y; vTom=aK; vGi=vec3(cos(aI.z),sin(aI.z),aJ.x); gl_Position=uSo>0?uSM*vec4(vP,1.):proj(vP); }`;
  const COBRE = M.GLSL_SOMBRA + `uniform vec4 uPe[3]; // tinta das peças de um plano (mesa.tema.peca); sem ela, a cor é a original
vec3 tinge(vec3 k,float nz,float em){ if(uPe[0].w<=0.) return k; float l=clamp(dot(k,vec3(.3,.55,.15))*1.6,0.,1.); vec3 c=mix(k,mix(uPe[0].rgb,uPe[1].rgb,l),uPe[0].w); return mix(k,mix(c,uPe[2].rgb,uPe[2].w*smoothstep(.75,.25,nz)),1.-em); }
uniform sampler2D uCli; uniform vec2 uO; uniform int uTemC,uSem; uniform float uComum; uniform vec4 uCob; uniform vec3 uCoC[4];
vec3 cobre(vec3 k,vec3 n,vec3 p,float em){ k=tinge(k,n.z,em); if(uTemC==0) return k; vec2 uv=p.xy/uM; vec4 q=texture(uCli,uv)*uCob; float t=max(max(q.r,q.g),max(q.b,q.a)); if(texture(uMk,uv).g>.5) return k; if(uTemS>0) k=cobreS(alheia(k,sombra(uv),uComum*(1.-em)),sombra(uv),n.z*1.1-.12+gn((p.xy+uO)*5.,uSem+27)*.35,1.-em); if(t<.01) return k; vec3 co=t==q.r?uCoC[0]:t==q.g?uCoC[1]:t==q.b?uCoC[2]:uCoC[3]; float lu=dot(k,vec3(.33)),s=t*smoothstep(.40,.80,n.z+gn((p.xy+uO)*5.,uSem+27)*.35+(lu-.4)*.25)*(1.-em); return mix(k,co*(.80+.26*lu),s); }
void contorno(vec3 p,vec3 n){ if(uTemS==0||uComum==0.) return; vec2 uv=p.xy/uM; if(texture(uMk,uv).g>.5) return; vec2 sb=sombra(uv); if(sb.y<.02) return; int d=int(sb.x); float r=1.-max(0.,dot(n,normalize(olho()-p))); o0.rgb+=pow(uSAr[d].rgb,vec3(2.2))*r*r*r*uSRe[d].y*sb.y; }
`;
  const FS_MODELO = CAB + CAM + ALT + LUZ + M.GLSL_RUIDO + COBRE + `in vec3 vP,vN,vL,vCo; in vec2 vE; in float vFo; flat in vec3 vTom; flat in vec3 vGi; uniform sampler2D uCor,uRel,uBri; uniform vec4 uRe; uniform vec2 uF; uniform float uD,uAltura; 
void main(){ vec3 n=normalize(vN),c=vCo; if(dot(n,uCf)>.2) n=-n; /* toldo, vela e capa de telha: quem mostra o avesso recebe luz pelo avesso */ float em=vE.x,gl=vE.y; 
 // a folha vista de cima continua valendo onde a malha coincide com ela: telha, tampo, lataria
 vec2 uv=(uRe.xy+vL.xy*uD+uRe.zw*.5)/uF; vec4 f=texture(uCor,uv); vec3 r=texture(uRel,uv).rgb; float tol=vFo>.5?.34:.20; float w=(1.-smoothstep(tol*.5,tol,abs(r.b*uAltura-vL.z)))*smoothstep(-.05,.30,n.z)*smoothstep(.6,.9,f.a); c*=1.25; vec3 b=texture(uBri,uv).rgb; w*=mix(1.,smoothstep(.4,.75,n.z),b.r); // néon visto de cima não escorre pelos lados
 vec3 ln=abs(vec3(vGi.x*n.x+vGi.y*n.y,vGi.x*n.y-vGi.y*n.x,n.z)); vec3 pl=smoothstep(.25,.75,ln/(ln.x+ln.y+ln.z)); pl/=pl.x+pl.y+pl.z+1e-4; c*=.93+.14*dot(pl,vec3(gn(vL.yz*5.,3),gn(vL.xz*5.+9.,3),gn(vL.xy*5.,3))); // grão medido no plano de cada face: na parede em pé não vira risco
 if(vFo<.5) c*=mix(.80,1.,smoothstep(0.,.35,vL.z)); c=mix(c,f.rgb,w); em=mix(em,b.r,w); gl=mix(gl,b.g,w);
 vec2 m=r.xy*2.-1.; m.x*=vGi.z; m=vec2(vGi.x*m.x-vGi.y*m.y,vGi.y*m.x+vGi.x*m.y); n=normalize(mix(n,vec3(m,sqrt(max(.05,1.-dot(m,m)))),w*.8)); if(vFo>.5) n=normalize(n+vec3(0.,0.,.25));
 if(vL.z<-.04&&abs(n.z)<.6){ vec2 l=vec2(vGi.x*n.x+vGi.y*n.y,vGi.x*n.y-vGi.y*n.x),q=vec2(abs(l.x)>abs(l.y)?vL.y:vL.x,vL.z)/vec2(.46,.285); q.x+=.5*mod(floor(q.y),2.); vec2 i=floor(q),o=abs(fract(q)-.5)*vec2(.46,.285),d=vec2(.23,.1425)-o,fw=fwidth(vL.xz)+fwidth(vL.yy); float h=fract(sin(dot(i,vec2(12.98,78.23)))*43758.5),j=smoothstep(.002,.018+max(fw.x,fw.y),min(d.x,d.y)),k=smoothstep(-.04,-.09,vL.z); // alicerce: as mesmas fiadas da torre
  c=mix(c,vec3(.74,.68,.57)*(.70+.42*h)*(.86+.28*gn(vec2(q.x*3.,q.y*2.)+h*9.,3))*mix(.42,1.,j),k); em*=1.-k; gl*=1.-k; }
 c*=mix(vTom,vec3(1.),em); c=cobre(c,n,vP,em); acende(vP,c,n,em,gl,1.,vFo>.5?.30:.85,exp(-max(0.,vP.z-1.6)*.8)); contorno(vP,n); }`;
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
  const FS_ESPELHO = CAB + CAM + `uniform sampler2D uX,uDz,uG1; uniform vec2 uTl; uniform float uMol; uniform int uFino; uniform vec3 uCeu; out vec4 o; void main(){ vec2 uv=gl_FragCoord.xy*2./uTl; float dz=textureLod(uDz,uv,0.).r; vec4 g=textureLod(uG1,uv,0.); float gl=smoothstep(.45,.9,g.z)*step(.95,g.w)+uMol*smoothstep(.12,.55,g.z)*step(.95,g.w)*.8; if(dz>=1.||gl<.02||g.w<.95){ o=vec4(0.); return; }
 vec3 P=mundo(uv,dz); vec2 nx=g.xy*mix(.55,.22,step(.8,g.z)); vec3 n=vec3(nx,sqrt(max(.02,1.-dot(nx,nx)))),V=normalize(P-olho()),R=reflect(V,n); R.z=max(R.z,.05); float fr=.10+.90*pow(1.-max(0.,-dot(V,n)),3.); float ig=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715)))); float t=.05+.12*ig,pa=.13; vec3 c=uCeu*.5; float ac=0.;
 for(int k=0;k<30;k++){ vec4 q=proj(P+vec3(0.,0.,.02)+R*t); vec2 s=q.xy/q.w*.5+.5; if(s.x<0.||s.y<0.||s.x>1.||s.y>1.) break; float D=textureLod(uDz,s,0.).r; if(D<1.){ float w=uCn.x*uCn.y/(uCn.y-D*(uCn.y-uCn.x)); float df=q.w-w; if(df>0.&&df<.25+pa*1.6){ if(uFino>0){ float t0=max(t-pa/1.11,.02),t1=t; for(int j=0;j<5;j++){ float m=(t0+t1)*.5; q=proj(P+vec3(0.,0.,.02)+R*m); vec2 z=q.xy/q.w*.5+.5; D=textureLod(uDz,z,0.).r; if(D<1.&&q.w>uCn.x*uCn.y/(uCn.y-D*(uCn.y-uCn.x))){ t1=m; s=z; } else t0=m; } } c=textureLod(uX,s,clamp(log2(1.+t*2.)*mix(1.6,.9,step(.8,g.z)),0.,5.)).rgb; ac=smoothstep(0.,.06,min(min(s.x,1.-s.x),min(s.y,1.-s.y))); break; } } t+=pa; pa*=1.11; }
 o=vec4(min(mix(uCeu*.5,c,ac),vec3(6.)),clamp(gl*fr*1.5,0.,.85)); }`;
  const FS_FINAL = CAB + CAM + M.GLSL_RUIDO + M.GLSL_SOMBRA + M.GLSL_AR + `uniform sampler2D uMk; uniform sampler2D uX,uG1,uDz,uAo,uCl,uEs,uTopo; uniform sampler2DShadow uSh; uniform mat4 uSM; uniform vec2 uTl,uM,uO; uniform float uZ,uT,uNev,uNoite,uFundoZ,uMix; uniform vec3 uTin,uSo,uBr,uNc,uGc,uPapel,uLin,uL,uPc; uniform vec4 uAs; uniform vec2 uAr,uGr; uniform vec4 uPin; uniform float uSolto,uChuva,uVeuF; uniform sampler2D uVeu; uniform vec3 uVeA,uVeB; uniform sampler2D uCli; uniform int uTemC; uniform int uSem; out vec4 o;
` + M.GLSL_BRUMA + `void main(){ vec2 uv=gl_FragCoord.xy/uTl; ivec2 ip=ivec2(gl_FragCoord.xy); float dz=texelFetch(uDz,ip,0).r; vec3 v; vec2 sb=vec2(0.);
 vec3 P=mundo(uv,dz); vec4 g=texelFetch(uG1,ip,0);
 if(dz<1.){ v=texelFetch(uX,ip,0).rgb; float em=clamp(texelFetch(uX,ip,0).a,0.,1.); vec4 es=texture(uEs,uv); v=mix(v,es.rgb,es.a*(1.-em)); float ao=texture(uAo,uv).r; v*=mix(mix(vec3(.16,.15,.22),vec3(1.),ao),vec3(1.),em); vec3 cl=texture(uCl,uv).rgb; v+=cl*.55;
  if(uNev>0.){ float n=fbg((P.xy+uO)/6.5+vec2(uT*.012,0.),4,.55,uSem+60)*.5+.5; float f=clamp(uNev*(1.25*smoothstep(.28,.75,n)+.35)*(1.-smoothstep(.2,2.4,P.z)*.85),0.,.93); v=mix(v,pow(uNc,vec3(2.2))*mix(.85,.16,uNoite)+cl*.6,f); }
  sb=sombra(P.xy/uM)*vec2(1.,1.-step(.5,texture(uMk,P.xy/uM).g)); v=brumaS(v,sb,P.xy+uO,P.z,uT,uSem,uNoite,cl);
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
 fl=max(fl,sb.y); v=arS(v,sb,gq,uT,uSem,uChuva,uNoite);
 if(uChuva>0.&&fl<.98){ vec2 q=gq; float r=0.; for(int c=0;c<3;c++){ float e=26.+float(c)*17.; vec2 u=vec2(q.x*e*2.2+q.y*e*.42,q.y*e*.16-uT*(1.6+float(c)*.5)); ivec2 i=ivec2(floor(u)); vec2 f=fract(u); float z=h1(i,c+3); r+=step(.86,z)*smoothstep(.07,.0,abs(f.x-.5))*smoothstep(0.,.3,f.y)*smoothstep(1.,.5,f.y)*.35; } v+=r*(1.-fl)*uChuva*vec3(.55,.65,.8); }
 if(uSolto>.5){ vec3 lo=mix(uNc,uPapel,.35+.45*uNoite); float n=fbg((P.xy+uO)/9.,4,.55,uSem+90),e=dz<1.?min(min(P.x,P.y),min(uM.x-P.x,uM.y-P.y)):-1.; v=mix(lo,v,smoothstep(.5,11.,e+n*5.)*(dz<1.?1.-bruma(P.xy,P.xy+uO,uv,uT,uSem,4.):1.)); }
 if(uVeuF>0.&&dz<1.){ vec3 e=olho(),d=normalize(P-e); float q=fbg((e.xy-d.xy*e.z/min(d.z,-.05)+uO)/5.,4,.55,uSem+140)*.5+.5; v=mix(v,mix(uVeA,uVeB,smoothstep(.25,.75,q)),texture(uVeu,P.xy/uM).r*uVeuF); }
 vec2 c=(uv*2.-1.-uCs.zw)/uCs.xy*.5; v*=1.-uAs.w*.8*smoothstep(.30,.80,length(c*vec2(1.,.92))); 
 if(uMix<1.) v=mix(texture(uTopo,vec2(uv.x,1.-uv.y)).rgb,v,uMix); o=vec4(clamp(v,0.,1.),1.); }`;

  /* motor: M.Motor já ligado à mesma tela. Quem manda é ele: aqui só se lê o que mudou e se veste de novo. */
  M.Inclinado = function (motor, tela) {
    const gl = motor.gl, eu = { corte: 1, msaa: motor.leve ? 1 : 4, info: {}, falta: false }, aniso = gl.getExtension('EXT_texture_filter_anisotropic'), CHEIO = gl.getExtension('EXT_color_buffer_float') ? gl.RGBA32F : gl.RGBA16F, f16 = gl.RGBA16F;

    // ---------- programas
    const progs = {}, fontes = {}; let pr = null; const comp = (t, s) => { const x = gl.createShader(t); gl.shaderSource(x, s); gl.compileShader(x); return x; };
    const prog = (n, vs, fs) => { if (!n.includes('@')) fontes[n] = [vs, fs]; const p = gl.createProgram(), a = comp(gl.VERTEX_SHADER, vs), b = comp(gl.FRAGMENT_SHADER, fs); gl.attachShader(p, a); gl.attachShader(p, b); gl.linkProgram(p); progs[n] = { p, a, b, u: null }; };
    const AM = new Set([gl.SAMPLER_2D, gl.SAMPLER_2D_ARRAY, gl.SAMPLER_2D_SHADOW]);
    const KPc = gl.getExtension('KHR_parallel_shader_compile'), Va = M.variantes('inclinado', fontes, prog, KPc && (k => !!progs[k].u || gl.getProgramParameter(progs[k].p, KPc.COMPLETION_STATUS_KHR))), terr = () => D && D.m.terrenos && D.m.terrenos.length ? D.m.terrenos : null; eu.aqueceTerreno = id => Va.aquece(id); eu.terrenoPronto = id => Va.pronta(id); // terrenos especiais (js/terrenos.js)
    function usa(n) {
      const tl = terr(), tv = tl && Va.nome(n, tl), q = progs[tv || n]; if (!q.u) { if (!gl.getProgramParameter(q.p, gl.LINK_STATUS)) throw new Error(n + ': ' + gl.getShaderInfoLog(q.a) + gl.getShaderInfoLog(q.b) + gl.getProgramInfoLog(q.p)); q.u = {}; gl.useProgram(q.p); let un = 0; for (let i = 0, k = gl.getProgramParameter(q.p, gl.ACTIVE_UNIFORMS); i < k; i++) { const f = gl.getActiveUniform(q.p, i), l = gl.getUniformLocation(q.p, f.name); if (!l) continue; const s = AM.has(f.type); q.u[f.name.replace('[0]', '')] = { l, t: f.type, un: s ? un : -1 }; if (s) gl.uniform1i(l, un++); } }
      gl.useProgram(q.p); pr = q; if (tv) { poe(Va.valores(tl)); for (const o of tl) { const f = M.TERRENOS[o.id].uniformes; if (f) poe(f(D.m, o, n, motor)); } }
    }
    function poe(o) { for (const k in o) { const f = pr.u[k], v = o[k]; if (!f || v == null) continue; if (f.un >= 0) { gl.activeTexture(gl.TEXTURE0 + f.un); gl.bindTexture(f.t === gl.SAMPLER_2D_ARRAY ? gl.TEXTURE_2D_ARRAY : gl.TEXTURE_2D, v.t || v); } else switch (f.t) { case gl.FLOAT: v.length ? gl.uniform1fv(f.l, v) : gl.uniform1f(f.l, v); break; case gl.INT: gl.uniform1i(f.l, v); break; case gl.INT_VEC2: gl.uniform2iv(f.l, v); break; case gl.FLOAT_VEC2: gl.uniform2fv(f.l, v); break; case gl.FLOAT_VEC3: gl.uniform3fv(f.l, v); break; case gl.FLOAT_VEC4: gl.uniform4fv(f.l, v); break; case gl.FLOAT_MAT4: gl.uniformMatrix4fv(f.l, false, v); break; } } }
    [['cchao', VS_TELA, FS_CHAO], ['cchaoB', VS_TELA, FS_CHAOB], ['ctotal', VS_TELA, FS_TOTAL], ['cpacote', VS_TELA, FS_PACOTE], ['cliso', VS_TELA, FS_LISO], ['luz', VS_LUZ, FS_LUZ], ['chao', VS_CHAO, FS_CHAO3], ['chaoS', VS_CHAO, FS_CHAO_S], ['corte', VS_CORTE, FS_CORTE], ['corteS', VS_CORTE, FS_NADA], ['parede', VS_PAREDE, FS_PAREDE], ['paredeS', VS_PAREDE, FS_NADA], ['modelo', VS_MODELO, FS_MODELO], ['modeloS', VS_MODELO, FS_NADA], ['erguida', VS_ERGUIDA, FS_ERGUIDA], ['erguidaS', VS_ERGUIDA, FS_ERGUIDA_S], ['ao', VS_TELA, FS_AO], ['aob', VS_TELA, FS_AOB], ['clarao', VS_TELA, FS_CLARAO], ['gauss', VS_TELA, FS_GAUSS], ['espelho', VS_TELA, FS_ESPELHO], ['final', VS_TELA, FS_FINAL]].forEach(p => prog(...p));
    eu.oficina = { gl, prog, usa, poe, CAB, CAM, ALT, LUZ, D: () => D }; const kp = gl.getExtension('KHR_parallel_shader_compile'); eu.pronto = async passo => { if (!kp) return; const l = Object.values(progs); for (;;) { const f = l.filter(q => q.u || gl.getProgramParameter(q.p, kp.COMPLETION_STATUS_KHR)).length; passo && passo(f / l.length); if (f === l.length) return; await new Promise(r => setTimeout(r, 40)); } };

    // ---------- texturas e alvos
    const tex = (l, a, f, o = {}) => { const t = gl.createTexture(); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, t); gl.texStorage2D(gl.TEXTURE_2D, o.niv || 1, f, l, a); const q = o.perto ? gl.NEAREST : gl.LINEAR; gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, o.niv > 1 ? gl.LINEAR_MIPMAP_LINEAR : q); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, q); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE); if (o.sombra) { gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_COMPARE_MODE, gl.COMPARE_REF_TO_TEXTURE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_COMPARE_FUNC, gl.LEQUAL); } return { t, l, a }; };
    const alvo = (ts, dz) => { const fb = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, fb); ts.forEach((t, i) => gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0 + i, gl.TEXTURE_2D, t.t, 0)); if (dz) gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.TEXTURE_2D, dz.t, 0); gl.drawBuffers(ts.length ? ts.map((_, i) => gl.COLOR_ATTACHMENT0 + i) : [gl.NONE]); const r = ts[0] || dz; return { fb, ts, dz, l: r.l, a: r.a }; };
    const solta = al => { if (!al) return; al.ts.forEach(t => gl.deleteTexture(t.t)); if (al.dz) gl.deleteTexture(al.dz.t); (al.rb || []).forEach(r => gl.deleteRenderbuffer(r)); gl.deleteFramebuffer(al.fb); };
    const vai = al => { gl.bindFramebuffer(gl.FRAMEBUFFER, al ? al.fb : null); gl.viewport(0, 0, al ? al.l : tela.width, al ? al.a : tela.height); };
    const vazio = gl.createVertexArray(), cheia = () => { gl.bindVertexArray(vazio); gl.drawArrays(gl.TRIANGLES, 0, 3); }, niveis = (l, a) => Math.floor(Math.log2(Math.max(l, a))) + 1;
    const limpa = () => { gl.disable(gl.DEPTH_TEST); gl.disable(gl.BLEND); gl.disable(gl.CULL_FACE); gl.disable(gl.SCISSOR_TEST); gl.disable(gl.POLYGON_OFFSET_FILL); gl.depthMask(true); gl.colorMask(true, true, true, true); };
    const recorta = r => { gl.enable(gl.SCISSOR_TEST); gl.scissor(r[0], r[1], r[2] - r[0], r[3] - r[1]); }, mip = al => al.ts.forEach(t => { gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, t.t); gl.generateMipmap(gl.TEXTURE_2D); });
    const vistos = new WeakSet(), fino = (alv, t) => { if (!aniso || vistos.has(t)) return; vistos.add(t); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(alv, t); gl.texParameterf(alv, aniso.TEXTURE_MAX_ANISOTROPY_EXT, 8); };

    // vidro, espelho e muros de material próprio (js/materiais-gl.js)
    const X = M.MatInclinado({ gl, motor, eu, progs, prog, usa, poe, tex, alvo, solta, vai, cheia, limpa, niveis, vetores: (...a) => vetores(...a), dados: () => D, GL: { CAB, CAM, ALT, LUZ, VS_PAREDE, VS_TELA, FS_NADA }, VERGA: () => M.hex(VERGA[D.cen] || '#6b4c33') });

    // o castelo visto por fora (js/castelo-fora.js)
    const FO = M.fora ? M.fora.naInclinada({ gl, prog, usa, poe, GL: { CAB, CAM, ALT, LUZ, COBRE, FS_NADA } }) : null; eu.comCastelo = () => FO && FO.forja(); const semDentro = () => M.semTetos(FO ? M.fora.semDentro(D.m) : D.m, D.P);

    // casas desenhadas na hora (js/casas-gl.js)
    const CS = motor.casas; CS.inclina(prog, { CAB, CAM, ALT, LUZ, COBRE, FS_NADA, VS_MODELO, FS_MODELO });
    const ehCasa = q => M.CASAS.tem(D.m.cenario || D.cen, q), casas = (l, vis) => { const j = []; for (const o of vis) { const q = D.P.por[o.p]; if (q && M.CASAS.nova(D.m, o, q) && dentroDaBeira(o)) j.push({ o, q, chao: eu.chao(o.x, o.y) + (o.z || 0) }); } CS.solta(D[l]); D[l] = CS.junta(D.m, j); D.sombra = null; };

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
      // onde a verga começa: o alto da folha, no meio do vão; na porta aberta, o alto da folha que sai do muro
      for (const p of pac.pecas) if (/^(porta|janela|porta_aberta)$/.test(p.id)) { let h = 0; const c = (k, i) => X[k][i] / 4095 * p.tam[k] + p.min[k]; for (let i = p.ov, f = i + p.v; i < f; i++) if (Math.abs(c(0, i)) < .26 || p.id === 'porta_aberta' && Math.abs(c(1, i)) > .25) h = Math.max(h, c(2, i)); p.meio = h; }
      const por = {}; pac.pecas.forEach(p => { por[p.id] = p; }); modelos[cen] = { vb, ib, por }; if (D && cen.startsWith(D.cen)) D.novo = true; return modelos[cen];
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
    eu.chao = (x, y) => { const m = D.m, X = M.lim(x * M.POR_Q - .5, 0, m.l - 1.001), Y = M.lim(y * M.POR_Q - .5, 0, m.a - 1.001), i = X | 0, j = Y | 0, u = X - i, v = Y - j, H = D.H, k = j * m.l + i, h = (H[k] * (1 - u) + H[k + 1] * u) * (1 - v) + (H[k + m.l] * (1 - u) + H[k + m.l + 1] * u) * v, g = M.canalEm(m, 'agua', M.lim(x, 0, m.larg), M.lim(y, 0, m.alt)), r = h + M.sua(.34, .6, g) * .34 - .13 * M.sua(.36, .52, g); return m.terrenos ? M.chaoTerreno(m, x, y, r) : r; };
    const alisa = () => { const d = motor.dentro(); if (d.liso) { D.alt = d.alt; return; } if (!D.al) D.al = alvo([tex(D.m.l, D.m.a, gl.R16F)]); limpa(); usa('cliso'); vai(D.al); poe({ uX: d.alt }); cheia(); D.alt = D.al.ts[0]; };
    const sobeAgua = () => { gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, D.ag.t); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 1); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, 0, D.m.l, D.m.a, gl.RGBA, gl.UNSIGNED_BYTE, D.m.chaoB); };

    function monta(desliza) {
      const t0 = agora(), m = motor.atual(), V = D, igual = V && V.m.larg === m.larg && V.m.alt === m.alt, Z = Math.min(64, Math.floor(Math.min(gl.getParameter(gl.MAX_TEXTURE_SIZE), motor.nivel > 1 ? 2048 : motor.leve || motor.nivel ? 3072 : 4096) / Math.max(m.larg, m.alt))), l = m.larg * Z, a = m.alt * Z, n = niveis(l, a), novo = () => alvo([tex(l, a, gl.RGBA8, { niv: n }), tex(l, a, gl.RGBA8, { niv: n })]);
      // no mundo a janela anda de quadra em quadra: o que já estava pintado só muda de lugar
      const LM = 1 << 18, dx = V ? m.ox - V.m.ox - Math.round((m.ox - V.m.ox) / LM) * LM : 0, dy = V ? m.oy - V.m.oy : 0, anda = desliza && igual && V.cen === motor.tema && Math.abs(dx) < m.larg - 20 && Math.abs(dy) < m.alt - 20;
      // D.topo: o ponto mais alto, com construção em cima. Só passa do comum onde há terreno especial
      D = { m, cen: motor.tema, T: M.TEMAS[motor.tema], P: motor.pecas(), Z, fundo: 1.15, gru: new Map(), vaos: [], lis: null }; if (igual) D.fundo = V.fundo; D.topo = D.baixo = 0; if (m.terrenos && m.terrenos.length) { let t = 0; for (let k = 0; k < m.altura.length; k += 7) if (m.altura[k] > t) t = m.altura[k]; D.topo = t + 6; for (const l of m.terrenos) { const h = M.TERRENOS[l.id].altos; if (h) { D.baixo = Math.min(D.baixo, h[0]); D.topo = Math.max(D.topo, h[1]); } } } for (const k of ['at', 'at2', 'ht', 'lm', 'ag', 'pac', 'H', 'al']) if (igual && V[k]) D[k] = V[k];
      if (V) larga(V); const aos = !anda && eu.semEspera && !!motor.obras(); if (!anda && !aos) motor.termina();
      if (V) { V.vaos.forEach(v => gl.deleteVertexArray(v)); V.gru.forEach(soltaGrupo); CS.solta(V.cas); CS.solta(V.cfan); (V.bufs || []).forEach(b => gl.deleteBuffer(b)); if (!igual) { ['at', 'at2', 'ht', 'lm', 'pac', 'al'].forEach(k => solta(V[k])); gl.deleteTexture(V.ag.t); } } D.bufs = [];
      if (!igual) { D.at = novo(); D.at.ts.forEach(t => fino(gl.TEXTURE_2D, t.t)); D.ht = alvo([tex(m.larg * 16, m.alt * 16, gl.R16F)]); D.lm = alvo([tex(m.larg * 12, m.alt * 12, f16), tex(m.larg * 12, m.alt * 12, f16)]); D.ag = tex(m.l, m.a, gl.RGBA8); D.pac = alvo([tex(m.l / 4, m.a, CHEIO, { perto: true })]); D.H = new Float32Array(m.l * m.a); }
      let falta = [{ x0: 0, y0: 0, x1: m.larg, y1: m.alt }];
      if (anda) { const B = 6, x0 = dx < 0 ? B - dx : 0, y0 = dy < 0 ? B - dy : 0, x1 = dx > 0 ? m.larg - B - dx : m.larg, y1 = dy > 0 ? m.alt - B - dy : m.alt, velho = D.at, C0 = gl.COLOR_ATTACHMENT0, R = [x0 * Z, y0 * Z, x1 * Z, y1 * Z]; D.at = D.at2 || novo(); D.at2 = null; D.at.ts.forEach(t => fino(gl.TEXTURE_2D, t.t)); limpa(); gl.bindFramebuffer(gl.READ_FRAMEBUFFER, velho.fb); gl.bindFramebuffer(gl.DRAW_FRAMEBUFFER, D.at.fb);
        // copiar com copyTexSubImage2D fazia o Chrome no Windows perder o que se pinta depois nessa textura
        for (let i = 0; i < 2; i++) { gl.readBuffer(C0 + i); gl.drawBuffers(i ? [gl.NONE, C0 + 1] : [C0, gl.NONE]); gl.blitFramebuffer(R[0] + dx * Z, R[1] + dy * Z, R[2] + dx * Z, R[3] + dy * Z, ...R, gl.COLOR_BUFFER_BIT, gl.NEAREST); } gl.drawBuffers([C0, C0 + 1]); gl.readBuffer(C0); if (motor.leve || motor.nivel) solta(velho); else D.at2 = velho; falta = [{ x0: 0, y0: 0, x1: m.larg, y1: y0 }, { x0: 0, y0: y1, x1: m.larg, y1: m.alt }, { x0: 0, y0, x1: x0, y1 }, { x0: x1, y0, x1: m.larg, y1 }].filter(r => r.x1 > r.x0 && r.y1 > r.y0); }
      const T = [agora()], tq = () => T.push(agora()); if (anda || aos) { motor.obra(foco, 1); rascunho(falta); } else veste(falta); tq(); alisa(); if (anda) arrasta(V.H, dx, dy); else if (eu.semEspera) { D.H.set(m.altura); if (!motor.fila()) pedeAltura(); } else leAltura(); tq(); sobeAgua(); tq(); D.ped = []; for (let y = 0; y < m.alt; y += LADO) for (let x = 0; x < m.larg; x += LADO) if (abertoEm(x, y)) D.ped.push([x, y]); tq(); pecas(true); tq(); eu.info.etapas = T.slice(1).map((t, i) => Math.round(t - T[i])); eu.info.monta = Math.round(agora() - t0); eu.info.andou = anda;
    }
    const abertoEm = (x, y) => { const k = D.m.masc; if (!k) return true; const Q = M.POR_Q, l = D.m.l, x1 = Math.min(l - 1, (x + LADO) * Q), y1 = Math.min(D.m.a - 1, (y + LADO) * Q); for (let j = y * Q; j <= y1; j += 3) for (let i = x * Q; i <= x1; i += 3) if (k[(j * l + i) * 2] > 120) return true; return false; };
    // depois de pintar: na hora, só o pedaço mexido; alturas, luzes e peças assentam em seguida
    function pintou(r) { const q = M.POR_Q; veste([{ x0: r.x0 / q - 2.5, y0: r.y0 / q - 2.5, x1: r.x1 / q + 2.5, y1: r.y1 / q + 2.5 }]); alisa(); sobeAgua(); D.sombra = null; const b = { x0: r.x0 - 30, y0: r.y0 - 30, x1: r.x1 + 30, y1: r.y1 + 30 }; if (D.assenta) D.assenta.r = M.junta([D.assenta.r, b]); else D.assenta = { r: b, t: agora() }; }
    function assenta() { leAltura(D.assenta.r); D.assenta = null; pecas(true); }
    function sincroniza() {
      const v = motor.vez; let novidade = false; if (!D || vez.mapa !== v.mapa) { const segue = D && v.desliza && vez.mapa === v.mapa - 1; vez = { ...v }; monta(segue); motor.mexidos = []; vez.pecas = motor.vez.pecas; eu.falta = true; return; }
      { const o = motor.obra(foco, motor.nivel ? 1 : 2); if (o) { if (o[0]) { veste(o[2].map(([i, j]) => ({ x0: i * 16, y0: j * 16, x1: Math.min(D.m.larg, i * 16 + 16), y1: Math.min(D.m.alt, j * 16 + 16) }))); if (!motor.fila()) { alisa(); pedeAltura(); D.sombra = null; } } else rascunho(o[1]); alisa(); } }
      if (motor.mexidos.length) { const r = M.junta(motor.mexidos); motor.mexidos = []; pintou(r); novidade = true; } if (vez.pecas !== v.pecas || (novidade && D.mais && D.mais.fora)) { vez.pecas = v.pecas; pecas(false); } if (D.novo) { D.novo = false; pecas(true); } if (chegaAltura(false)) { pecas(true); novidade = true; }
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

    /* paredes: a planta vira uma rede de nós e trechos, e cada encontro (canto, T, cruz, curva) é cortado em meia-esquadria.
       Os dois lados de um nó usam os mesmos pontos, então não sobra fresta nem ponta; porta e janela entram na rede como vão, com verga em cima e soleira embaixo. */
    const VERGA = { dnd: '#6a4a2f', cthulhu: '#4d4038', cyberpunk: '#39404f', moderno: '#8b5f3d' };
    function rede(lista, perto = .08) {
      const nos = [], cel = new Map(), ck = (i, j) => i * 100003 + j, arestas = [], tem = new Set();
      const viz = (x, y, r, f) => { for (let j = Math.floor(y - r); j <= Math.floor(y + r); j++) for (let i = Math.floor(x - r); i <= Math.floor(x + r); i++) for (const n of cel.get(ck(i, j)) || []) f(n); };
      const no = (x, y) => { let me = null, md = perto; viz(x, y, perto, n => { const d = Math.hypot(n.x - x, n.y - y); if (d < md) { md = d; me = n; } }); if (me) return me; const n = { x, y, l: [], i: nos.length }, k = ck(Math.floor(x), Math.floor(y)); nos.push(n); if (!cel.has(k)) cel.set(k, []); cel.get(k).push(n); return n; };
      const L = lista.map(w => ({ w, a: no(w.x1, w.y1), b: no(w.x2, w.y2) })).sort((p, q) => (q.w.t ? 1 : 0) - (p.w.t ? 1 : 0)), poe = (a, b, w) => { const k = Math.min(a.i, b.i) + '_' + Math.max(a.i, b.i); if (a === b || tem.has(k)) return; tem.add(k); const s = { a, b, w: w.t ? w : null, u: 0, m: w.m | 0, v: w.v | 0 }; arestas.push(s); a.l.push(s); b.l.push(s); };
      for (const { w, a, b } of L) {
        // trecho que passa por cima de um nó alheio se parte nele; o comprido se parte para acompanhar o chão
        const dx = b.x - a.x, dy = b.y - a.y, C = Math.hypot(dx, dy); if (C < .02) continue; const no_ = [];
        if (!w.t) { const v = new Set(), n = Math.ceil(C); for (let i = 0; i <= n; i++) viz(a.x + dx * i / n, a.y + dy * i / n, .6, q => { if (q === a || q === b || v.has(q)) return; v.add(q); const s = ((q.x - a.x) * dx + (q.y - a.y) * dy) / C; if (s > perto && s < C - perto && Math.abs((q.x - a.x) * dy - (q.y - a.y) * dx) / C < perto * .75) no_.push([s, q]); }); no_.sort((p, q) => p[0] - q[0]); }
        let de = a, s0 = 0; for (const [s, q] of [...no_, [C, b]]) { const k = w.t ? 1 : Math.max(1, Math.ceil((s - s0) / 1.06)), p = de; let ant = p; for (let i = 1; i < k; i++) { const m = no(M.mis(p.x, q.x, i / k), M.mis(p.y, q.y, i / k)); poe(ant, m, w); ant = m; } poe(ant, q, w); de = q; s0 = s; }
      }
      return { nos: nos.filter(n => n.l.length), arestas };
    }
    function malhaParedes() {
      const e = D.T.parede.esp / 2, ch = .045, comum = [], mais = X.sacos(), { nos, arestas } = rede(semDentro().paredes);
      let V = comum; X.parte(nos, arestas); const outro = (s, n) => s.a === n ? s.b : s.a, folha = t => { const q = portaDe({ t }), m = modelos[D.cen], alto = w => w && m && (m.por[w.id] || {}).meio || 0, h = alto(q); return h > .5 ? h : alto(portaDe({ t: 1 })) || (q ? q.altura * .86 : .8); }; // porta de correr aberta não tem folha à vista: vale a fechada
      for (const n of nos) {
        const l = n.l.map(s => { const o = outro(s, n), h = Math.hypot(o.x - n.x, o.y - n.y); return { s, x: (o.x - n.x) / h, y: (o.y - n.y) / h, g: Math.atan2(o.y - n.y, o.x - n.x) }; }).sort((p, q) => p.g - q.g), N = l.length; n.d = new Map(l.map(q => [q.s, q])); n.par = new Map();
        l.forEach((p, i) => { const q = l[(i + 1) % N]; let m; if (N === 1) { p.e = [-p.y, p.x]; p.d = [p.y, -p.x]; return; } const v = ((q.g - p.g) % 6.283185307 + 6.283185307) % 6.283185307 / 2, k = Math.min(2.4, 1 / Math.max(.01, Math.sin(v))), c = Math.cos(p.g + v), s = Math.sin(p.g + v); m = [c * k, s * k]; p.e = m; q.d = m; });
        // a pedra segue pela parede que continua: na curva e no canto sempre, no T só pelo lado reto
        if (N === 2) { if (l[0].s.m === l[1].s.m) { n.par.set(l[0].s, l[1].s); n.par.set(l[1].s, l[0].s); } } else for (const p of l) for (const q of l) if (p !== q && p.s.m === q.s.m && p.x * q.x + p.y * q.y < -.9 && !n.par.has(p.s) && !n.par.has(q.s)) { n.par.set(p.s, q.s); n.par.set(q.s, p.s); }
      }
      const feito = new Set(), segue = (s, n, u) => { while (s && !feito.has(s)) { feito.add(s); const o = outro(s, n), C = Math.hypot(o.x - n.x, o.y - n.y); s.u = n === s.a ? [u, u + C] : [u + C, u]; u += C; s = o.par.get(s); n = o; } };
      for (const n of nos) for (const s of n.l) if (!n.par.has(s)) segue(s, n, n.x * n.d.get(s).x + n.y * n.d.get(s).y); for (const s of arestas) segue(s, s.a, 0);
      const quad = (P, N, U, Q) => { for (const i of [0, 1, 2, 0, 2, 3]) V.push(P[i][0], P[i][1], P[i][2], ...(N[i] || N[0]), U[i][0], U[i][1], Q[i][0], Q[i][1], Q[i][2] || 0); };
      // na curva suave o lado é liso; na quina, seco
      const lisa = (n, s, x, y) => { const o = n.par.get(s), q = o && n.l.length === 2 && n.d.get(o); if (!q) return [x, y]; const p = n.d.get(s); if (-(p.x * q.x + p.y * q.y) < .8) return [x, y]; const tx = p.x - q.x, ty = p.y - q.y, h = Math.hypot(tx, ty), k = Math.sign(-ty * x + tx * y) || 1; return [-ty / h * k, tx / h * k]; };
      for (const s of arestas) {
        V = s.m ? mais.saco(s.m) : comum; if (!s.w && M.ehVidro(s.m)) { mais.vidraca(s, e); continue; }
        const { a, b } = s, q0 = s.m ? M.muroDe(s.m) : null, A = a.d.get(s), B = b.d.get(s), q = e - ch, ab = [A.e, B.d], ad = [A.d, B.e], f = s.w ? folha(s.w.t) : 0, meio = [(a.x + b.x) / 2, (a.y + b.y) / 2, f], Ta = [a.x, a.y, f], Tb = [b.x, b.y, f], [u, v] = s.u, alto = s.w ? 2 : 1, quina = s.w ? 3 : 0, em = (n, m, r, z) => [n.x + m[0] * r, n.y + m[1] * r, z], K = [0, 0, 1];
        for (const [m, sn] of [[ab, 1], [ad, -1]]) { const nx = -A.y * sn, ny = A.x * sn, Na = lisa(a, s, nx, ny), Nb = lisa(b, s, nx, ny), n3 = (n, k, z) => [n[0] * k, n[1] * k, z];
          quad([em(a, m[0], 0, alto), em(b, m[1], 0, alto), em(b, m[1], q, alto), em(a, m[0], q, alto)], [K], [[u, 0], [v, 0], [v, q * sn], [u, q * sn]], [Ta, Tb, Tb, Ta]);
          quad([em(a, m[0], q, alto), em(b, m[1], q, alto), em(b, m[1], e, quina), em(a, m[0], e, quina)], [K, K, n3(Nb, 1, 0), n3(Na, 1, 0)], [[u, q], [v, q], [v, e], [u, e]], [Ta, Tb, Tb, Ta]);
          const cs = q0 && q0.quina ? [X.canto(a, s), X.canto(b, s)] : null, lado = (z0, z1, Q0, Q1) => quad([em(a, m[0], e, z0), em(b, m[1], e, z0), em(b, m[1], e, z1), em(a, m[0], e, z1)], [n3(Na, 1, 0), n3(Nb, 1, 0), n3(Nb, 1, 0), n3(Na, 1, 0)], cs ? [[u, cs[0]], [v, cs[1]], [v, cs[1]], [u, cs[0]]] : [[u, 0], [v, 0], [v, 1], [u, 1]], [Q0[0], Q0[1], Q1[1], Q1[0]]), V0 = V; if (q0 && q0.fora && X.rua(D.m, a, b, nx, ny)) V = mais.saco(q0.fora);
          if (!s.w) lado(0, -1, [Ta, Tb], [Ta, Tb]); else { lado(3, 4, [Ta, Tb], [meio, meio]); lado(5, -1, [meio, meio], [Ta, Tb]); } V = V0; }
        if (s.w) { quad([em(a, ab[0], e, 4), em(b, ab[1], e, 4), em(b, ad[1], e, 4), em(a, ad[0], e, 4)], [[0, 0, -1]], [[u, -e], [v, -e], [v, e], [u, e]], [meio, meio, meio, meio]); quad([em(a, ab[0], e, 5), em(b, ab[1], e, 5), em(b, ad[1], e, 5), em(a, ad[0], e, 5)], [K], [[u, -e], [v, -e], [v, e], [u, e]], [meio, meio, meio, meio]); }
        if (s.w) {
          V = comum; const fino = (z0, z1, k, r) => { const p = z => [meio[0], meio[1], z]; for (const [m, sn] of [[ab, 1], [ad, -1]]) { const N = [-A.y * sn, A.x * sn, 0]; quad([em(a, m[0], r, k), em(b, m[1], r, k), em(b, m[1], r, k), em(a, m[0], r, k)], [N], [[u, 0], [v, 0], [v, 1], [u, 1]], [p(z1), p(z1), p(z0), p(z0)]); }
            for (const [z, n] of [[z1, 1], [z0, -1]]) quad([em(a, ab[0], r, k), em(b, ab[1], r, k), em(b, ad[1], r, k), em(a, ad[0], r, k)], [[0, 0, n]], [[u, -r], [v, -r], [v, r], [u, r]], [p(z), p(z), p(z), p(z)]);
            for (const [n, m1, m2] of [[a, ab[0], ad[0]], [b, ab[1], ad[1]]]) { const d = n.d.get(s); quad([em(n, m1, r, k), em(n, m2, r, k), em(n, m2, r, k), em(n, m1, r, k)], [[-d.x, -d.y, 0]], [[-r, 0], [r, 0], [r, 1], [-r, 1]], [p(z1), p(z1), p(z0), p(z0)]); } };
          fino(f - .015, f + .065, 6, e + .03); if (s.w.t === 2) { const r = Math.max(e, .145); fino(-.35, .42, 7, r); fino(.42, .47, 8, r + .03); if (s.v) mais.janela(s, f); } if (s.m) V = mais.saco(s.m); }
        if (!s.w && M.jeitoMuro(s.m)) mais.espelho(s, e);
        // ponta solta, e a ombreira que aparece no vão da porta
        for (const [n, Q, m1, m2] of [[a, Ta, ab[0], ad[0]], [b, Tb, ab[1], ad[1]]]) { const p = n.d.get(s), so = n.l.length === 1, omb = !s.w && !so && n.l.some(o => o.w); if (!so && !omb) continue; const N = [-p.x, -p.y, 0], w = s.w ? [3, 4] : [0, -1]; quad([em(n, m1, e, w[0]), em(n, m2, e, w[0]), em(n, m2, e, w[1]), em(n, m1, e, w[1])], [N], [[-e, 0], [e, 0], [e, 1], [-e, 1]], s.w ? [Q, Q, meio, meio] : [Q, Q, Q, Q]); if (so) quad([em(n, m1, q, alto), em(n, m2, q, alto), em(n, m2, e, quina), em(n, m1, e, quina)], [K, K, N, N], [[-q, 1], [q, 1], [e, 1], [-e, 1]], [Q, Q, Q, Q]); }
      }
      D.mais = mais; return new Float32Array(comum);
    }
    eu.rede = rede; eu.ordemVidro = () => X.ordem(); eu.reflexos = () => (X.planos || []).length; eu.malhaParedes = () => malhaParedes();
    function paredes() {
      const V = malhaParedes(); if (!D.par) D.par = vetores(V, 44, [[0, 3, 0], [1, 3, 12], [2, 2, 24], [3, 3, 32]]); else { gl.bindVertexArray(null); gl.bindBuffer(gl.ARRAY_BUFFER, D.par.b); gl.bufferData(gl.ARRAY_BUFFER, V, gl.DYNAMIC_DRAW); D.par.n = V.length / 11; } X.sobe(D.mais);
    }

    // ---------- peças em pé, agrupadas por desenho. Só o grupo que mudou é refeito
    const soltaGrupo = h => { gl.deleteVertexArray(h.v); gl.deleteBuffer(h.b); }, portaDe = w => { const f = D.P && D.P.fam[w.t === 1 ? 'porta' : w.t === 2 ? 'janela' : 'porta_aberta']; return f && f[0]; };
    function pecas(tudo) {
      if (tudo) CS.folga(); if (D.cger !== CS.ger) { tudo = true; D.cger = CS.ger; } // paletas recomeçadas: tudo de novo
      const m = semDentro(), P = D.P, vis = M.aVista(m, P), sinal = m.paredes.map(w => w.x1 + ' ' + w.y1 + ' ' + w.x2 + ' ' + w.y2 + ' ' + w.t + (w.m || w.v ? ' ' + (w.m | 0) + ' ' + (w.v | 0) + X.lados(m, w) : '')).join('|'), muro = tudo || sinal !== D.sinal, mexe = new Set(), chao = []; let acende = tudo, casa = tudo; D.sinal = sinal; if (!P) { if (muro) paredes(); D.lis = vis.slice(); return; }
      const difere = o => { const q = P.por[o.p]; if (!q) return; if (q.chato) { const r = Math.hypot(q.lx, q.ly) * o.e * .55 + .3; chao.push({ x0: o.x - r, y0: o.y - r, x1: o.x + r, y1: o.y + r }); } else { if (ehCasa(q)) casa = true; mexe.add(q.id); } if (q.emite) acende = true; };
      if (tudo) { D.gru.forEach(soltaGrupo); D.gru.clear(); } else { const a = new Set(D.lis), b = new Set(vis); for (const o of D.lis) if (!b.has(o)) difere(o); for (const o of vis) if (!a.has(o)) difere(o); if (muro) for (const f of ['porta', 'janela', 'porta_aberta']) if (P.fam[f]) mexe.add(P.fam[f][0].id); }
      D.lis = vis.slice(); if (muro) paredes(); if (chao.length) veste(chao.length > 12 ? [M.junta(chao)] : chao);
      if (tudo || mexe.size) { const G = new Map(), pega = (q, z) => { if (!tudo && !mexe.has(q.id)) return null; const k = z ? q.id + '^' : q.id; let h = G.get(k); if (!h) G.set(k, h = { q, d: [], alto: !!z }); return h.d; }; // peça erguida não finca alicerce
        for (const w of m.paredes) if (w.t && !w.v) { const q = portaDe(w), d = q && pega(q); if (d) junta(d, q, (w.x1 + w.x2) / 2, (w.y1 + w.y2) / 2, Math.atan2(w.y2 - w.y1, w.x2 - w.x1), Math.hypot(w.x2 - w.x1, w.y2 - w.y1), false, true); }
        for (const o of vis) { const q = P.por[o.p], d = q && !q.chato && !M.CASAS.nova(m, o, q) && dentroDaBeira(o) && pega(q, o.z); if (d) junta(d, q, o.x, o.y, o.g, o.e, o.f, false, o.z || 0, o); }
        for (const m of mexe) for (const id of [m, m + '^']) if (!G.has(id) && D.gru.has(id)) { soltaGrupo(D.gru.get(id)); D.gru.delete(id); }
        G.forEach((h, id) => { if (D.gru.has(id)) soltaGrupo(D.gru.get(id)); D.gru.set(id, grupo(h)); }); D.sombra = null; } else if (muro) D.sombra = null;
      if (casa) casas('cas', vis); if (CA.monta(tudo)) D.sombra = null; CS.solta(D.cfan); D.cfan = null;
      if (D.fan) { soltaGrupo(D.fan); D.fan = null; } const z = motor.fantasma, q = z && P.por[z.p]; if (q && M.CASAS.nova(m, z, q)) casas('cfan', [z]); else if (q && !q.chato) { const h = { q, d: [] }; junta(h.d, q, z.x, z.y, z.g, z.e, z.f, false, z.z || 0, z); D.fan = grupo(h); D.sombra = null; }
      if (acende || muro) luzes();
    }
    const dentroDaBeira = o => { const m = D.m; if (o.x < 0 || o.y < 0 || o.x > m.larg || o.y > m.alt) return false; return !m.masc || m.masc[(Math.min(m.a - 1, o.y * M.POR_Q | 0) * m.l + Math.min(m.l - 1, o.x * M.POR_Q | 0)) * 2] > 120; };
    const junta = (d, q, x, y, g, e, f, porta, z = 0, o) => { const r = M.Sorte(((x + D.m.ox) * 971 + (y + D.m.oy) * 1373 | 0) + 5), v = q.grupo === 'natureza' ? .07 : .03, k = 1 + (r() - .5) * v * 2; d.push(x, y, g, e, f ? -1 : 1, eu.chao(x, y) + z, porta ? 1 : 0, q.grupo === 'construcoes' && e > 1.2 ? 1 - .8 / e : 0, ...(o && M.CASAS.tempele(D.cen, q) ? CS.pele(D.m, o, q) : [k * (1 + (r() - .5) * v), k, k * (1 + (r() - .5) * v)])); };
    function grupo(h) {
      let mod = modelos[D.cen]; if (h.q.img) mod = modelos[D.cen + '_' + (h.q.ter || 'sombrios')]; const p = h.p = mod && mod.por[h.q.id]; h.t = p ? (M.CASAS.tempele(D.cen, h.q) ? 'pele' : 'modelo') : 'erguida'; if (!p && M.CASAS.tempele(D.cen, h.q)) for (let i = 8; i < h.d.length; i += 11) h.d[i] = h.d[i + 1] = h.d[i + 2] = 1; h.finca = !h.alto && h.q.grupo === 'construcoes' && !/^(ponte|pier|barco|piscina)/.test(h.q.familia) ? (D.cen === 'dnd' || D.cen === 'cthulhu' ? 2 : 1) : 0; h.n = h.d.length / 11; h.d = new Float32Array(h.d); h.raio = Math.hypot(h.q.lx, h.q.ly) / 2 + h.q.altura * .5; h.v = gl.createVertexArray(); h.b = gl.createBuffer(); gl.bindVertexArray(h.v); for (const i of [4, 5, 6]) { gl.enableVertexAttribArray(i); gl.vertexAttribDivisor(i, 1); }
      if (p) { const o = p.ov * 16; gl.bindBuffer(gl.ARRAY_BUFFER, mod.vb); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 3, gl.UNSIGNED_SHORT, false, 16, o); gl.enableVertexAttribArray(3); gl.vertexAttribPointer(3, 2, gl.UNSIGNED_BYTE, true, 16, o + 6); gl.enableVertexAttribArray(1); gl.vertexAttribPointer(1, 2, gl.BYTE, true, 16, o + 8); gl.enableVertexAttribArray(2); gl.vertexAttribPointer(2, 4, gl.UNSIGNED_BYTE, true, 16, o + 12); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, mod.ib); h.c = p.t * 3; }
      else { h.gx = Math.max(6, Math.round(h.q.lx * 14)); h.gy = Math.max(6, Math.round(h.q.ly * 14)); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, malhaPlana(h.gx, h.gy)); h.c = h.gx * h.gy * 6; } gl.bindVertexArray(null); return h;
    }
    const CA = M.CascaInclinada({ gl, prog, fontes, usa, poe, CS, dados: () => D, modelos, junta: (...a) => junta(...a), grupo, soltaGrupo, separado: o => eu.chao(o.x, o.y) + (o.z || 0) }); // casa de telhado levantado (js/casca.js)
    // só vai para a placa o que aparece, e o que está longe vai na versão magra
    const LE = motor.leve ? 1.8 : 1; let mala = new Float32Array(44 * 256);
    function separa(h, com, vis) {
      const n = h.n, d = h.d, L = h.p && h.p.nv, c = [0, 0, 0]; if (mala.length < n * 33) mala = new Float32Array(n * 44); const cap = n * 11; for (let i = 0; i < n; i++) { const o = i * 11, x = d[o], y = d[o + 1], e = d[o + 3]; let v = vis.v[Math.min(vis.a - 1, Math.max(0, y / LADO | 0)) * vis.l + Math.min(vis.l - 1, Math.max(0, x / LADO | 0))]; if (!v) { if (h.raio * e < 1.1 || !com.ve(x, y, h.raio * e + 1)) continue; v = com.z; } const k = !L || eu.cheio ? 0 : v * e < 15 * LE ? 2 : v * e < 34 * LE ? 1 : 0, w = k * cap + c[k]++ * 11; for (let j = 0; j < 11; j++) mala[w + j] = d[o + j]; }
      const t = c[0] + c[1] + c[2]; if (!t) return c; gl.bindBuffer(gl.ARRAY_BUFFER, h.b); gl.bufferData(gl.ARRAY_BUFFER, t * 44, gl.DYNAMIC_DRAW); let o = 0; for (let k = 0; k < 3; k++) if (c[k]) { gl.bufferSubData(gl.ARRAY_BUFFER, o, mala, k * cap, c[k] * 11); o += c[k] * 44; } return c;
    }
    const planas = {}; const malhaPlana = (gx, gy) => { const k = gx + 'x' + gy; if (planas[k]) return planas[k]; const I = new Uint32Array(gx * gy * 6), w = gx + 1; let n = 0; for (let j = 0; j < gy; j++) for (let i = 0; i < gx; i++) { const a = j * w + i; I[n++] = a; I[n++] = a + 1; I[n++] = a + w; I[n++] = a + 1; I[n++] = a + w + 1; I[n++] = a + w; } const b = planas[k] = gl.createBuffer(); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, b); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, I, gl.STATIC_DRAW); return b; };
    function luzes() {
      const lu = [], m = semDentro(), P = D.P, poeL = (q, x, y, g, e, f, z = 0) => { if (!q || !q.emite) return; const c = Math.cos(g), s = Math.sin(g), ex = q.emite.x * e * (f ? -1 : 1), ey = q.emite.y * e, mi = e < .55 ? e : 1, mx = Math.max(q.lx, q.ly); lu.push(x + c * ex - s * ey, y + s * ex + c * ey, (2.6 + q.emite.f * 1.8) * Math.sqrt(e) + (mx > 3.5 ? mx * .45 * mi : 0), Math.max(.9, Math.min(2.4, q.altura * e + .5)) + z, ...q.emite.c.map(z => z * q.emite.f * (mi < 1 ? .5 : 1)), mx * e * .5); };
      for (const w of m.paredes) { const l = M.luzMuro(w, m.ox, m.oy); if (l) lu.push(...l); }
      if (P) { for (const w of m.paredes) if (w.t && !w.v) poeL(portaDe(w), (w.x1 + w.x2) / 2, (w.y1 + w.y2) / 2, Math.atan2(w.y2 - w.y1, w.x2 - w.x1), Math.hypot(w.x2 - w.x1, w.y2 - w.y1), false); for (const o of M.aVista(m, P)) poeL(P.por[o.p], o.x, o.y, o.g, o.e, o.f, o.z || 0); }
      D.lampadas = lu.length / 8; teto(); limpa(); vai(D.lm); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT); if (!lu.length) return; if (!D.lv) { D.lv = gl.createVertexArray(); D.lb = gl.createBuffer(); D.vaos.push(D.lv); D.bufs.push(D.lb); gl.bindVertexArray(D.lv); gl.bindBuffer(gl.ARRAY_BUFFER, D.lb); [0, 1].forEach(i => { gl.enableVertexAttribArray(i); gl.vertexAttribPointer(i, 4, gl.FLOAT, false, 32, i * 16); gl.vertexAttribDivisor(i, 1); }); } gl.bindVertexArray(D.lv); gl.bindBuffer(gl.ARRAY_BUFFER, D.lb); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(lu), gl.DYNAMIC_DRAW); usa('luz'); poe({ uM: [m.larg, m.alt], uHt: D.ht.ts[0] }); gl.enable(gl.BLEND); gl.blendEquation(gl.FUNC_ADD); gl.blendFunc(gl.ONE, gl.ONE); gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, D.lampadas); gl.disable(gl.BLEND);
    }

    // a malha própria de um terreno especial (T.malha: barriga de ilha, cachoeira em pé): posição e dois números por ponto, no programa do corte. Sai da placa junto com D.vaos e D.bufs
    function malhas() { if (D.mt) return D.mt; D.mt = []; for (const l of D.m.terrenos) { const f = M.TERRENOS[l.id].malha, r = f && f(D.m, l); if (!r || !r.v.length) continue; D.fundo = Math.max(D.fundo, r.fundo || 0); D.mt.push(vetores(r.v, 20, [[0, 3, 0], [1, 2, 12]])); } return D.mt; }

    // ---------- desenho da cena (câmera ou sombra)
    function cena(com, so) {
      const s = so ? 'S' : '', de = com.de, mt = de.mat, m = D.m, z = so ? 24 : com.z; com = { ...com, uAlt: D.alt, uAg: D.ag, uM: [m.larg, m.alt], uMk: de.masc, uVaz: de.cobre.uSom, uTemV: de.cobre.uTemS, uSo: so ? 1 : 0, uO: [m.ox, m.oy], uSem: m.semNum % 9973, uMc: mt.cor, uMn: mt.nor, uRoc: 8, uFundoZ: D.fundo };
      const pas = z / M.POR_Q >= 2 || so ? 1 : z / M.POR_Q >= 1 ? 2 : 4, n = LADO * M.POR_Q / pas, g = gradeDe(n), vis = D.ped.filter(p => com.ve(p[0] + LADO / 2, p[1] + LADO / 2, LADO)); let tri = g.c / 3 * vis.length; const VI = { l: Math.ceil(m.larg / LADO), a: Math.ceil(m.alt / LADO) }; VI.v = new Float32Array(VI.l * VI.a); for (const p of vis) VI.v[p[1] / LADO * VI.l + p[0] / LADO] = com.perto ? com.perto(p[0] + LADO / 2, p[1] + LADO / 2) : z;
      if (!vaoC) { vaoC = gl.createVertexArray(); gl.bindVertexArray(vaoC); gl.bindBuffer(gl.ARRAY_BUFFER, bufC); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0); gl.vertexAttribDivisor(0, 1); }
      gl.bindVertexArray(vaoC); gl.bindBuffer(gl.ARRAY_BUFFER, bufC); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(vis.flat()), gl.DYNAMIC_DRAW); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, g.b); usa('chao' + s); poe({ ...com, uN: n, uPasso: LADO / n, uA0: D.at.ts[0], uA1: D.at.ts[1], uOnda: D.T.ondas }); if (vis.length) gl.drawElementsInstanced(gl.TRIANGLES, g.c, gl.UNSIGNED_SHORT, 0, vis.length);
      if (!com.solto && !(m.z > 0)) { if (!D.bei) beira(); usa('corte' + s); gl.bindVertexArray(D.bei.v); poe({ ...com, uTc: [D.fundo, 0, 0], uA0b: D.at.ts[0] }); gl.drawArrays(gl.TRIANGLES, 0, D.bei.n); tri += D.bei.n / 3; }
      if (m.terrenos && malhas().length) { usa('corte' + s); poe({ ...com, uTc: [D.fundo, 0, 0], uA0b: D.at.ts[0] }); for (const t of D.mt) { gl.bindVertexArray(t.v); gl.drawArrays(gl.TRIANGLES, 0, t.n); tri += t.n / 3; } }
      if (D.par && D.par.n) { const w = D.T.parede; usa('parede' + s); poe({ ...com, ...de.cobre, uAltP: w.alt, uCorte: eu.corte, uNeon: w.neon ? 1 : 0, uNe: (w.neon || ['#000000', '#000000']).flatMap(M.hex), uTin: M.hex(D.T.arte.tinta), uVer: M.hex(VERGA[D.cen] || '#6b4c33') }); gl.bindVertexArray(D.par.v); gl.drawArrays(gl.TRIANGLES, 0, D.par.n); tri += D.par.n / 3; } tri += X.muros(com, s); if (FO) tri += FO(com, s, D.m, de);
      const P = D.P, L = [...D.gru.values()].sort((a, b) => a.t < b.t ? 1 : a.t > b.t ? -1 : 0); if (D.fan) L.push(D.fan); let ult = ''; for (const h of L) { if (ult !== h.t) { ult = h.t; usa(h.t === 'pele' && so ? 'modeloS' : h.t + s); poe({ ...com, ...de.cobre, uCli: de.clima, uTemC: de.usa.some(z => z) ? 1 : 0, uCorte: eu.corte, uF: [P.l, P.a], uD: P.d, uCor: P.cor, uRel: P.rel, uBri: P.bri, ...(h.t === 'pele' && !so ? CS.uni('dnd') : null) }); }
        if (h.t === 'pele' && !so) poe(CS.feicao(h.q)); const q = h.q, c = separa(h, com, VI); if (!(c[0] + c[1] + c[2])) continue; gl.bindVertexArray(h.v); poe({ uRe: [q.x, q.y, q.w, q.h], uAltura: q.altura, uComum: q.grupo !== 'construcoes' && (q.som || q.grupo !== 'rua') ? 0 : q.som ? -1 : 1 }); if (h.p) poe({ uMin: h.p.min, uTam: h.p.tam, uFinca: h.finca }); else poe({ uG: [h.gx, h.gy] }); let o = 0; for (let k = 0; k < 3; k++) { if (!c[k]) continue; gl.vertexAttribPointer(4, 4, gl.FLOAT, false, 44, o); gl.vertexAttribPointer(5, 4, gl.FLOAT, false, 44, o + 16); gl.vertexAttribPointer(6, 3, gl.FLOAT, false, 44, o + 32); o += c[k] * 44; const nv = h.p && h.p.nv[k]; if (nv) gl.drawElementsInstanced(gl.TRIANGLES, nv.t * 3, gl.UNSIGNED_SHORT, nv.o * 2, c[k]); else gl.drawElementsInstanced(gl.TRIANGLES, h.c, gl.UNSIGNED_INT, 0, c[k]); tri += (nv ? nv.t : h.c / 3) * c[k]; } }
      if (D.cas || D.cfan) { if (D.cas && D.cas.ger !== CS.ger) casas('cas', D.lis); usa('casa' + s); poe({ ...com, ...de.cobre, uCli: de.clima, uTemC: de.usa.some(z => z) ? 1 : 0, uComum: 1, ...(so ? null : CS.uni(D.m.cenario || D.cen)), uNoi: com.noite || 0 }); for (const j of [D.cas, D.cfan]) tri += CS.desenha(j, (x, y, r) => com.ve(x, y, r + 1), so ? () => 1 : (x, y) => com.perto ? com.perto(x, y) : z, 24 * LE); }
      if (CA.n) tri += CA.desenha(com, { ...com, ...de.cobre, uCli: de.clima, uTemC: de.usa.some(z => z) ? 1 : 0, uCorte: eu.corte, uF: [P.l, P.a], uD: P.d, uCor: P.cor, uRel: P.rel, uBri: P.bri }, s, D.T.parede.alt * eu.corte, { uComum: 1, ...(so ? null : CS.uni(D.m.cenario || D.cen)), uNoi: com.noite || 0 });
      if (eu.camada) tri += eu.camada(com, so) || 0; gl.bindVertexArray(null); return tri;
    }
    const LS = Math.min(motor.leve ? 2048 : 4096, gl.getParameter(gl.MAX_TEXTURE_SIZE)), norm = v => { const l = Math.hypot(...v) || 1; return v.map(x => x / l); }, cruz = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]; let sh = null;
    // a sombra cobre só o pedaço de chão que aparece: de perto fica nítida
    function sombra(L, c, de, solto) {
      const m = D.m, P = [[0, 0], [c.l, 0], [0, c.a], [c.l, c.a], [c.l / 2, 0], [c.l / 2, c.a]].map(([x, y]) => { const [o, d] = c.raio(x, y), t = d[2] < -.05 ? -o[2] / d[2] : 1e3; return [M.lim(o[0] + d[0] * t, -1, m.larg + 1), M.lim(o[1] + d[1] * t, -1, m.alt + 1)]; }), xs = P.map(p => p[0]), ys = P.map(p => p[1]); let x = (Math.min(...xs) + Math.max(...xs)) / 2, y = (Math.min(...ys) + Math.max(...ys)) / 2, r = Math.max(6, Math.hypot(Math.max(...xs) - x, Math.max(...ys) - y)) + 2.5; r = Math.pow(1.25, Math.ceil(Math.log(r) / Math.log(1.25))); const T = Math.hypot(m.larg, m.alt) / 2 + 1; if (r > T * .8) { r = T; x = m.larg / 2; y = m.alt / 2; } else { const s = r * .12; x = Math.round(x / s) * s; y = Math.round(y / s) * s; r *= 1.13; }
      const ch = [...L.dir, eu.corte, x, y, r, solto ? 1 : 0].map(v => (+v).toFixed(3)).join() + (FO ? M.fora.chave(m) : ''), alto = Math.max(8, D.topo, FO ? M.fora.alto(m) + .5 : 0); if (D.sombra === ch) return; D.sombra = ch; if (!sh) sh = alvo([], tex(LS, LS, gl.DEPTH_COMPONENT24, { sombra: true }));
      const l = L.dir, a = norm([-l[1], l[0], 0]), b = cruz(l, a), ce = v => x * v[0] + y * v[1], vz = (Math.max(alto, -D.baixo) - 1) * Math.abs(b[2]) + 1, C = [0, m.larg].flatMap(X => [0, m.alt].flatMap(Y => [Math.min(-D.fundo, D.baixo), alto].map(Z => X * l[0] + Y * l[1] + Z * l[2]))), F = [[ce(a) - r, ce(a) + r], [ce(b) - r * Math.max(.4, l[2]) - vz, ce(b) + r * Math.max(.4, l[2]) + vz], [Math.min(...C) - .3, Math.max(...C) + .3]], e = [a, b, l].map((v, i) => { const q = F[i], s = 2 / (q[1] - q[0]) * (i === 2 ? -1 : 1); return [v[0] * s, v[1] * s, v[2] * s, -(q[0] + q[1]) / 2 * s]; });
      D.sm = new Float32Array([e[0][0], e[1][0], e[2][0], 0, e[0][1], e[1][1], e[2][1], 0, e[0][2], e[1][2], e[2][2], 0, e[0][3], e[1][3], e[2][3], 1]); D.px = Math.max(.045, r / 1400) / (F[0][1] - F[0][0]);
      limpa(); vai(sh); gl.enable(gl.DEPTH_TEST); gl.depthFunc(gl.LEQUAL); gl.clearDepth(1); gl.clear(gl.DEPTH_BUFFER_BIT); gl.enable(gl.POLYGON_OFFSET_FILL); gl.polygonOffset(1.5, 2); const R = r + 14; cena({ uSM: D.sm, de, solto, ve: (X, Y) => Math.abs(X - x) < R && Math.abs(Y - y) < R }, true); limpa();
    }

    // ---------- câmera: giro e inclinação em radianos, z = pixels por quadrado no alvo
    eu.camera = (v, l, a) => {
      const g = v.g, i = v.i, sg = Math.sin(g), cg = Math.cos(g), si = Math.sin(i), ci = Math.cos(i), u0 = [sg, -cg, 0], r = [cg, sg, 0], f = [u0[0] * si, u0[1] * si, -ci], u = [u0[0] * ci, u0[1] * ci, si], t = Math.tan(v.fov / 2), d = a / 2 / v.z / t, m = motor.atual(), R = Math.hypot(m.larg, m.alt) + 14 + (eu.alto || 0), o = [v.x, v.y, v.h || 0];
      const c = { r, u, f, t: o, d, tan: t, asp: l / a, n: Math.max(.3, d - R), F: d + R, l, a };
      c.proj = p => { const q = [p[0] - o[0], p[1] - o[1], p[2] - o[2]], e = b => q[0] * b[0] + q[1] * b[1] + q[2] * b[2], w = e(f) + d; return [(e(r) / (w * t * c.asp) * .5 + .5) * l, (.5 - e(u) / (w * t) * .5) * a, w]; };
      c.raio = (sx, sy) => { const X = (sx / l * 2 - 1) * t * c.asp, Y = (1 - sy / a * 2) * t; return [[0, 1, 2].map(k => o[k] - f[k] * d), norm([0, 1, 2].map(k => f[k] + r[k] * X + u[k] * Y))]; };
      return c;
    };
    // a que altura a câmera olha. Em lugar baixo é zero, como sempre foi; numa serra ela acompanha o chão, já alisado, para não entrar no morro
    eu.alvoH = (x, y) => { if (!D || !D.H || D.topo <= 6) return 0; const m = D.m, piso = m.terrenos && m.terrenos.some(l => M.TERRENOS[l.id].mira) ? -99 : 0; /* mira: o lugar fica abaixo do zero, e a câmera olha para o fundo dele */ let s = 0; for (let k = 0; k < 24; k++) { const a = k * 2.4, r = 9 * Math.sqrt((k + .5) / 24); s += Math.max(piso, eu.chao(M.lim(x + Math.cos(a) * r, .1, m.larg - .1), M.lim(y + Math.sin(a) * r, .1, m.alt - .1))); } return s / 24; };
    // ponto do chão debaixo do cursor
    eu.aponta = (c, sx, sy) => { if (!D) return null; const [o, d] = c.raio(sx, sy); if (d[2] > -.02) return null; const m = D.m, fim = (Math.min(-3, D.baixo) - o[2]) / d[2]; let t = Math.max(0, (Math.max(6, D.topo) - o[2]) / d[2]); for (let k = 0; k < 900 && t < fim; k++) { const x = o[0] + d[0] * t, y = o[1] + d[1] * t, z = o[2] + d[2] * t; if (x > 0 && y > 0 && x < m.larg && y < m.alt) { const h = eu.chao(x, y); if (z <= h + .01) return [x, y, h]; t += Math.max(.02, (z - h) * .35); } else t += .08; } return null; };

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
    // semEspera: quem abre a mesa atrás de uma cortina não para a página. O chão nasce em rascunho e se veste aos poucos, como quando a mesa desliza, e as alturas vêm pela cerca.
    // Enquanto alturaVem(), o chão é o da planta e nada deve ser apoiado nele
    eu.semEspera = false; eu.alturaVem = () => !!D && (!!D.le || motor.fila() > 0);
    /* Programa que escreve em dois alvos só é compilado de verdade pelo Chrome no Windows no primeiro desenho, e ali a placa para: até 0,7 s num só. Aqui cada um desenha um
       triângulo vazio, um por vez, com folga entre eles. livre() diz se pode agora (falso espera; nulo desiste, e a próxima chamada segue de onde parou). */
    let aquecendo = null; eu.aquece = (livre, quais) => aquecendo || (aquecendo = (async () => {
      const dorme = ms => new Promise(r => setTimeout(r, ms)); await eu.pronto(); const l = (quais || Object.keys(progs)).filter(n => progs[n] && !progs[n].quente && fontes[n] && !n.includes('@') && /location ?= ?1\) ?out/.test(fontes[n][1])); if (!l.length) return true;
      for (const n of l) {
        for (let v; !(v = livre()); await dorme(200)) if (v === null) return false; if (progs[n].quente) continue; progs[n].quente = true; limpa(); const a = alvo([tex(4, 4, gl.RGBA8), tex(4, 4, gl.RGBA8)]), t2 = tex(4, 4, gl.RGBA8), ts = tex(4, 4, gl.DEPTH_COMPONENT24, { sombra: true }), t3 = { t: gl.createTexture() }; gl.bindTexture(gl.TEXTURE_2D_ARRAY, t3.t); gl.texStorage3D(gl.TEXTURE_2D_ARRAY, 1, gl.RGBA8, 4, 4, 1);
        try { usa(n); const o = {}; for (const k in pr.u) if (pr.u[k].un >= 0) o[k] = pr.u[k].t === gl.SAMPLER_2D_SHADOW ? ts : pr.u[k].t === gl.SAMPLER_2D_ARRAY ? t3 : t2; poe(o); vai(a); cheia(); } catch (e) { console.warn(e); } solta(a); [t2, ts, t3].forEach(t => gl.deleteTexture(t.t)); limpa(); gl.bindVertexArray(null); gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.useProgram(null);
        const s = gl.fenceSync(gl.SYNC_GPU_COMMANDS_COMPLETE, 0); gl.flush(); for (let i = 0; i < 300 && gl.getSyncParameter(s, gl.SYNC_STATUS) !== gl.SIGNALED; i++) await dorme(16); gl.deleteSync(s); await dorme(30); /* sem esperar, a conta de todos cairia na primeira pergunta feita à placa */
      } return true; })().finally(() => { aquecendo = null; }));
    // a pessoa foi embora da mesa: a maquete inteira sai da placa. A próxima nasce do começo, como na primeira vez
    eu.esquece = () => { eu.descansa(); const V = D; if (!V) return; larga(V); V.vaos.forEach(v => gl.deleteVertexArray(v)); V.gru.forEach(soltaGrupo); CS.solta(V.cas); CS.solta(V.cfan); (V.bufs || []).forEach(b => gl.deleteBuffer(b)); ['at', 'at2', 'ht', 'lm', 'pac', 'al'].forEach(k => V[k] && solta(V[k])); if (V.ag) gl.deleteTexture(V.ag.t); D = null; };
    eu.largaModelos = id => { const m = modelos[id]; if (!m) return; if (m.vb) { gl.deleteBuffer(m.vb); gl.deleteBuffer(m.ib); } delete modelos[id]; };
    let QT = null; eu.descansa = () => { soltaAlvos(QT); QT = null; };

    /* v: {x,y,h,z,g,i,fov}; op: as opções do motor, mais cor (pincel) e solto (mundo: a beira some na névoa em vez de virar corte).
       mist: 0 = desenho de cima, 1 = maquete. peda: {L,A,x,y,l,a} desenha só um pedaço de uma imagem maior, em destino. */
    eu.quadro = (v, op, mist = 1, peda, destino) => {
      const l = peda ? peda.l : tela.width, a = peda ? peda.a : tela.height, LL = peda ? peda.L : l, AA = peda ? peda.A : a; foco = { x: v.x, y: v.y }; motor.guiado = true; limpa(); sincroniza(); X.prepara(); limpa(); const m = D.m, T = D.T, A = T.arte, H3 = M.hex; let Q;
      if (peda) Q = peda.q || (peda.q = alvos(l, a)); else { if (QT && (QT.l !== l || QT.a !== a)) { soltaAlvos(QT); QT = null; } Q = QT = QT || alvos(l, a); }
      if (mist < 1) { if (!Q.topo) Q.topo = alvo([tex(l, a, gl.RGBA8)]); motor.quadro({ x: v.x - l / 2 / v.z, y: v.y - a / 2 / v.z, z: v.z, l, a }, op, Q.topo); limpa(); }
      const L = motor.luz(T, op.hora, false), Ld = motor.luz(T, op.hora, true), c = eu.camera(v, LL, AA), de = motor.dentro(); fino(gl.TEXTURE_2D_ARRAY, de.mat.cor); fino(gl.TEXTURE_2D_ARRAY, de.mat.nor); if (m.terrenos) malhas(); sombra(L, c, de, !!op.solto);
      const cs = peda ? [LL / l, AA / a, LL / l - 2 * peda.x / l - 1, AA / a - 2 * (AA - peda.y - a) / a - 1] : [1, 1, 0, 0], x0 = peda ? peda.x : 0, y0 = peda ? peda.y : 0;
      const cam = { uCr: c.r, uCu: c.u, uCf: c.f, uCt: c.t, uCp: [c.d, c.tan, c.asp, 0], uCn: [c.n, c.F], uCs: cs, uPl: [0, 0, 0, 0] }, luz = { ...cam, uL: L.dir, uSol: L.sol, uCeu: L.ceu, uSolD: Ld.sol, uCeuD: Ld.ceu, uLamp: L.lamp, uLampD: Ld.lamp, uEm: L.em, uSM: D.sm, uSh: sh.dz, uLm: D.lm.ts[0], uLd: D.lm.ts[1], uPx: D.px, uT: op.tempo || 0, uNt: L.noite, z: v.z, de, noite: L.noite, solto: !!op.solto }; if (!peda) eu.cam = c;
      const altos = D.topo > 6 ? [0, 3, D.topo / 2, D.topo, ...(D.baixo ? [D.baixo / 2, D.baixo] : [])] : [0, 3]; luz.ve = (x, y, r) => { for (const h of altos) { const p = c.proj([x, y, h]), k = r * v.z * 1.3 * c.d / Math.max(1, p[2]); if (p[0] > x0 - k && p[1] > y0 - k && p[0] < x0 + l + k && p[1] < y0 + a + k) return true; } return false; };
      luz.perto = (x, y) => v.z * c.d / Math.max(1, c.proj([x, y, 0])[2]);
      X.reflexos(luz, c, l, a, cena); vai(Q.ms || Q.cena); gl.enable(gl.DEPTH_TEST); gl.depthFunc(gl.LEQUAL); gl.clearBufferfv(gl.COLOR, 0, [0, 0, 0, 0]); gl.clearBufferfv(gl.COLOR, 1, [0, 0, 0, 0]); gl.clearBufferfv(gl.DEPTH, 0, [1]); eu.info.tri = Math.round(cena(luz, false)); X.espelhos(luz, c); limpa(); desce(Q); X.vidros(luz, Q, c, op, desce);
      const [cor, g1] = Q.cena.ts, dz = Q.cena.dz, TL = [l, a], papel = H3(op.fundo || '#1c1710');
      usa('ao'); vai(Q.ao); poe({ ...cam, uDz: dz, uG1: g1, uTl: TL, uZ: v.z }); cheia(); usa('aob'); vai(Q.ao2); poe({ uX: Q.ao.ts[0], uD: [1, 0] }); cheia(); vai(Q.ao); poe({ uX: Q.ao2.ts[0], uD: [0, 1] }); cheia();
      gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, cor.t); gl.generateMipmap(gl.TEXTURE_2D);
      usa('espelho'); vai(Q.es); poe({ ...cam, uX: cor, uDz: dz, uG1: g1, uTl: TL, uMol: A.molhado, uFino: m.pele ? 1 : 0, uCeu: L.ceu.map(x => x * .8 + .01) }); cheia();
      usa('clarao'); vai(Q.c1); poe({ uX: cor }); cheia(); const br = M.lim(v.z * .016, .35, 2.2); for (let k = 0; k < 2; k++) { const e = br * (k ? 2.6 : 1); usa('gauss'); vai(Q.c2); poe({ uX: Q.c1.ts[0], uD: [e, 0] }); cheia(); vai(Q.c1); poe({ uX: Q.c2.ts[0], uD: [0, e] }); cheia(); }
      const pn = op.pincel; usa('final'); vai(destino || null); if (!destino) gl.viewport(0, 0, l, a); poe({ ...cam, uX: cor, uG1: g1, uDz: dz, uAo: Q.ao.ts[0], uCl: Q.c1.ts[0], uEs: Q.es.ts[0], uTopo: Q.topo ? Q.topo.ts[0] : Q.c1.ts[0], uSh: sh.dz, uSM: D.sm, uTl: TL, uM: [m.larg, m.alt], uO: [m.ox, m.oy], uZ: v.z, uT: op.tempo || 0, uNev: op.nevoa || 0, uChuva: op.chuva || 0, uCli: de.clima, uMk: de.masc, ...de.cobre, uTemC: de.usa.some(z => z) ? 1 : 0, uNoite: L.noite, uFundoZ: D.fundo, uMix: mist, uTin: H3(A.tinta), uSo: H3(A.sombra), uBr: H3(A.brilho), uNc: H3(T.nevoaCor), uGc: H3(A.tinta), uPapel: papel, uLin: H3(op.linha || '#6a5c44'), uPc: H3((pn && pn.cor) || '#ffffff'), uAs: [A.sat, A.contraste, A.grao, op.solto ? A.vinheta * .5 : A.vinheta], uAr: [A.traco, A.hachura], uGr: [op.grade || 0, op.gradeForca || .3], uPin: pn ? [pn.x, pn.y, pn.r, pn.ativo ? 1 : 0] : [0, 0, 0, 0], uSem: m.semNum % 9973, uSolto: op.solto ? 1 : 0, uVeuF: vt ? op.veu || 0 : 0, uVeu: vt || Q.c1.ts[0], uVeA: op.veuA || [0, 0, 0], uVeB: op.veuB || [0, 0, 0], ...motor.bruma(op) }); cheia(); limpa(); gl.bindVertexArray(null); motor.guiado = false;
    };
    /* a mesma vista numa imagem grande, em ladrilhos com folga para sombra e brilho não marcarem a emenda */
    eu.foto = async (v, op, L, A, passo) => {
      const cv = document.createElement('canvas'); cv.width = L; cv.height = A; const x = cv.getContext('2d'); if (!x) throw new Error('memoria'); const N = 1024, mg = Math.min(128, Math.ceil(v.z * .9)), T = N + 2 * mg, d = alvo([tex(T, T, gl.RGBA8)]), buf = new Uint8ClampedArray(N * N * 4), p = { L, A, l: T, a: T, x: 0, y: 0 }, vol = new Uint8ClampedArray(N * N * 4), fz = motor.fantasma; motor.fantasma = null; motor.sujaPecas(); let k = 0; const tot = Math.ceil(L / N) * Math.ceil(A / N);
      try { for (let b = 0; b < A; b += N) for (let c = 0; c < L; c += N) { p.x = c - mg; p.y = b - mg; motor.mat.ja(() => { do eu.quadro(v, { ...op, pincel: null, nitido: 1 }, 1, p, d); while (eu.falta); }); vai(d); gl.readPixels(mg, mg, N, N, gl.RGBA, gl.UNSIGNED_BYTE, buf); for (let j = 0; j < N; j++) vol.set(buf.subarray((N - 1 - j) * N * 4, (N - j) * N * 4), j * N * 4); x.putImageData(new ImageData(vol, N, N), c, b); passo && passo(++k / tot); await new Promise(r => setTimeout(r)); } } finally { soltaAlvos(p.q); solta(d); motor.fantasma = fz; motor.sujaPecas(); }
      return cv;
    };
    eu.sinc = () => { limpa(); sincroniza(); limpa(); gl.bindVertexArray(null); }; eu.dados = () => D; return eu;
  };
})(window.M);
