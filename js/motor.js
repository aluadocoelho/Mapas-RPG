/* Motor de desenho em WebGL2. Tudo é altura; uma luz só ilumina tudo.
   Convenção: em todos os alvos a linha 0 é o alto do mapa. Só o último passo vira para a tela. */
(function (M) {
  'use strict';
  const CAB = `#version 300 es
precision highp float; precision highp int; precision highp sampler2DArray;
`;
  const VS_TELA = `#version 300 es
void main(){ vec2 p=vec2((gl_VertexID<<1)&2,gl_VertexID&2); gl_Position=vec4(p*2.-1.,0.,1.); }`;

  // ---------------------------------------------------------------- relevo (espaço do mapa)
  const FS_ENTRADA = CAB + M.GLSL_RUIDO + `
uniform sampler2D uH; uniform int uSem; uniform vec2 uO; out vec4 o; 
float H(ivec2 p){ return max(0.,texelFetch(uH,clamp(p,ivec2(0),textureSize(uH,0)-1),0).r); }
void main(){ ivec2 p=ivec2(gl_FragCoord.xy); float ru=fbg((vec2(p)+.5+uO)/16.,4,.55,uSem)*1.6;
 o=vec4(H(p)/3.,ru,(H(p+ivec2(1,0))-H(p-ivec2(1,0)))*3.,(H(p+ivec2(0,1))-H(p-ivec2(0,1)))*3.); }`;
  /* Cada camada da rede tem 16 canais, em quatro imagens. Uma por vez (uK), e não as quatro juntas: programa de várias saídas é compilado de novo no primeiro
     desenho, e só este custava 2,5 s da primeira abertura. A conta de cada canal é a mesma (T-081). */
  const fsRede = (ent) => CAB + `
uniform sampler2D uX0,uX1,uX2,uX3,uXk; uniform int uD,uK; layout(std140) uniform Pesos{ mat4 W[144]; vec4 b[4]; };
out vec4 o;
void main(){ ivec2 p=ivec2(gl_FragCoord.xy), lim=textureSize(uX0,0)-1; vec4 s=b[uK];
 for(int v=0;v<9;v++){ ivec2 q=clamp(p+ivec2(v%3-1,v/3-1)*uD,ivec2(0),lim);
  ${(ent ? [0] : [0, 1, 2, 3]).map(e => `s+=W[v*16+${e * 4}+uK]*texelFetch(uX${e},q,0);`).join(' ')} }
 ${ent ? '' : 's+=texelFetch(uXk,p,0);'}
 o=mix(s*.1,s,step(0.,s)); }`;
  const FS_SAIDA = CAB + `uniform sampler2D uX0,uX1,uX2,uX3,uH; uniform vec4 uW[4]; uniform float uB; out vec4 o;
void main(){ ivec2 p=ivec2(gl_FragCoord.xy); float d=uB+dot(texelFetch(uX0,p,0),uW[0])+dot(texelFetch(uX1,p,0),uW[1])+dot(texelFetch(uX2,p,0),uW[2])+dot(texelFetch(uX3,p,0),uW[3]);
 float h=texelFetch(uH,p,0).r; o=vec4(d*smoothstep(.02,.35,h)); }`;
  // sem rede: ruído em crista, só para comparar
  const FS_SEMREDE = CAB + M.GLSL_RUIDO + `uniform sampler2D uH; uniform int uSem; uniform vec2 uO; out vec4 o; void main(){ ivec2 p=ivec2(gl_FragCoord.xy); float h=texelFetch(uH,p,0).r; vec2 x=(vec2(p)+.5+uO)/18.; float r=abs(fbg(x,4,.5,uSem)); o=vec4(-min(h,1.5)*.55*(1.-r*2.2)*smoothstep(.05,1.,h)); }`;
  const FS_ALTURA = CAB + M.GLSL_RUIDO + `
uniform sampler2D uH,uE,uB; uniform float uEsc; uniform int uSem; uniform vec2 uO; out vec4 o;
float H(ivec2 p){ return texelFetch(uH,clamp(p,ivec2(0),textureSize(uH,0)-1),0).r; }
vec4 cub(float t){ float t2=t*t,t3=t2*t; return vec4(1.-3.*t+3.*t2-t3,4.-6.*t2+3.*t3,1.+3.*t+3.*t2-3.*t3,t3)/6.; }
void main(){ vec2 a=gl_FragCoord.xy/uEsc; vec2 q=a-.5; ivec2 i=ivec2(floor(q)); vec2 f=fract(q); vec4 cx=cub(f.x),cy=cub(f.y); float h=0.;
 for(int y=0;y<4;y++) for(int x=0;x<4;x++) h+=cx[x]*cy[y]*H(i+ivec2(x-1,y-1));
 vec2 uv=a/vec2(textureSize(uH,0)); vec4 b=texture(uB,uv); float feito=max(max(b.r,b.g),b.b);
 vec2 tx=.6/vec2(textureSize(uE,0)); float e=.25*(texture(uE,uv+tx).r+texture(uE,uv-tx).r+texture(uE,uv+vec2(tx.x,-tx.y)).r+texture(uE,uv+vec2(-tx.x,tx.y)).r);
 h+=e*(1.-smoothstep(.2,.7,feito)*.85);
 float m=smoothstep(.15,1.2,h); h+=m*.10*fbg((a+uO)/7.,4,.55,uSem+9)*(1.-feito*.8);
 h+=.035*fbg((a+uO)/26.,3,.5,uSem+3)*(1.-feito);
 h-=smoothstep(.34,.6,b.a)*.34; o=vec4(h); }`;
  const FS_NORMAL = CAB + `
uniform sampler2D uA; uniform float uQ; out vec4 o; // uQ = amostras por quadrado
float H(ivec2 p){ return texelFetch(uA,clamp(p,ivec2(0),textureSize(uA,0)-1),0).r; }
void main(){ ivec2 p=ivec2(gl_FragCoord.xy); float h=H(p); vec2 g=vec2(H(p+ivec2(1,0))-H(p-ivec2(1,0)),H(p+ivec2(0,1))-H(p-ivec2(0,1)))*.5*uQ;
 float oc=0.; for(int k=0;k<8;k++){ float a=float(k)*.7854+.3; vec2 d=vec2(cos(a),sin(a)); float m=0.; for(int s=1;s<=5;s++){ float r=float(s*s)*.075+.05; m=max(m,(H(p+ivec2(d*r*uQ))-h)/r); } oc+=m/sqrt(1.+m*m); }
 vec3 n=normalize(vec3(-g*.8,1.)); o=vec4(n.xy,h,clamp(1.-oc/8.*1.15,0.,1.)); }`;
  const FS_SOMBRA_LONGA = CAB + `
uniform sampler2D uA; uniform float uQ,uTeto; uniform vec3 uL; out vec4 o; // uTeto: nada no pedaço passa dessa altura, então o raio que a venceu pode parar
float H(vec2 p){ return texture(uA,p/vec2(textureSize(uA,0))).r; }
void main(){ vec2 p=gl_FragCoord.xy; float h=H(p)+.03; vec2 d=normalize(uL.xy); float te=uL.z/length(uL.xy); float oc=0.; float s=.12; for(int k=0;k<44;k++){ float r=h+s*te; if(r>uTeto)break; oc=max(oc,(H(p+d*s*uQ)-r)/(.06+s*.10)); s*=1.09; s+=.03; } o=vec4(1.-clamp(oc,0.,1.)); }`;

  // ---------------------------------------------------------------- camadas (espaço da tela)
  const FS_TERRENO = CAB + M.GLSL_RUIDO + M.GLSL_SOMBRA + `
uniform vec2 uV,uO; uniform sampler2D uK; uniform float uZ; uniform vec2 uM; uniform float uT; uniform int uSem;
uniform sampler2D uR,uA,uB; uniform sampler2DArray uC,uN; uniform vec2 uDobra; uniform float uNeve; uniform vec3 uAg[3]; uniform vec3 uEsp; uniform float uOnda,uFora; uniform int uVao; uniform sampler2D uBaixo; uniform vec4 uBx; // uVao: andar de cima, onde o que não tem piso é vazio
uniform sampler2D uCli; uniform int uTemC; uniform int uBC[${M.TOT_C}]; uniform vec3 uAgC[${M.TOT_C * 3}]; uniform vec3 uEsC[${M.TOT_C}]; uniform float uTopoC[${M.TOT_C}]; uniform float uPoeC[${M.TOT_C}]; // ambientes: neve, deserto, selva, vulcão e, do 4 em diante, os domínios sombrios
layout(location=0) out vec4 o0; layout(location=1) out vec4 o1; layout(location=2) out vec4 o2;
vec2 gX,gY; float mac; int cl=-1;
void mat(int k,vec2 p,out vec4 c,out vec4 n){ // duas cópias giradas, escolhidas por ruído largo: o olho não acha a repetição
 vec2 u=p/${M.LADRILHO.toFixed(1)}; vec2 v=mat2(.8,.6,-.6,.8)*u*(cl==4||cl==9?.47:.93)+.37; bool reto=k>=4&&k!=8&&k!=9; if(reto) v=u;
 float t=reto?0.:smoothstep(.42,.58,mac); if(cl>=0){ if(k<4) k+=uBC[cl]; else if(k==8||k==9) k+=uBC[cl]-4; }
 c=mix(textureGrad(uC,vec3(u,k),gX,gY),textureGrad(uC,vec3(v,k),gX,gY),t);
 vec4 a=textureGrad(uN,vec3(u,k),gX,gY),b=textureGrad(uN,vec3(v,k),gX,gY); a.xy=a.xy*2.-1.; b.xy=b.xy*2.-1.; b.xy=b.xy*mat2(.8,.6,-.6,.8); n=mix(a,reto?a:b,t); }
vec4 bic(sampler2D s,vec2 uv){ vec2 T=vec2(textureSize(s,0)); vec2 q=uv*T-.5; vec2 f=fract(q); q=floor(q)+.5; vec2 w0=(1.-f)*(1.-f)*(1.-f)/6., w1=(4.-6.*f*f+3.*f*f*f)/6., w3=f*f*f/6., w2=1.-w0-w1-w3; vec2 a=w0+w1,b=w2+w3; vec2 A=(q-1.+w1/a)/T,B=(q+1.+w3/b)/T; return a.y*(a.x*texture(s,A)+b.x*texture(s,vec2(B.x,A.y)))+b.y*(a.x*texture(s,vec2(A.x,B.y))+b.x*texture(s,B)); }
void main(){ vec2 p=uV+gl_FragCoord.xy/uZ,P=p+uO; vec2 uv=p/uM; gX=vec2(1./uZ/${M.LADRILHO.toFixed(1)},0.); gY=gX.yx;
 mac=fbg(P/3.1,3,.5,uSem+50)*.5+.5; float lar=fbg(P/8.,3,.5,uSem+70);
 vec4 R=bic(uR,uv); vec2 nn=R.xy; float h=R.z, oc=R.w; float decl=length(nn)/sqrt(max(.05,1.-dot(nn,nn)));
 vec2 dob=vec2(fbg(P*1.15,4,.55,uSem+11),fbg(P*1.15+7.7,4,.55,uSem+15));
 vec4 A=texture(uA,(p+dob*uDobra.x*2.4)/uM), B=texture(uB,uv), Bd=uDobra.y>0.?texture(uB,(p+dob*uDobra.y*2.)/uM):B;
 float w[7]; w[0]=A.r;w[1]=A.g;w[2]=A.b;w[3]=uDobra.y>0.?A.a:texture(uA,uv).a;w[4]=Bd.r;w[5]=B.g;w[6]=B.b; float ag=texture(uB,(p+dob*.16)/uM).a;
 float nv=uNeve; if(uTemC>0&&texture(uK,uv).g<.5){ vec4 q=texture(uCli,(p+dob*1.1)/uM); float b=1.-dot(q,vec4(1.)); for(int k=0;k<4;k++) if(q[k]>b){ b=q[k]; cl=k; } vec2 sb=sombra((p+dob*1.1)/uM); if(sb.y>.5) cl=4+int(sb.x);
  if(cl>=0){ nv=uTopoC[cl]; { float z=.5+.55*fbg(P*.62,4,.6,uSem+21); w[4]*=1.-.8*smoothstep(.10,-.10,z-uPoeC[cl]); w[3]*=1.-.8*smoothstep(.10,-.10,z-uPoeC[cl]*.55); } } }
 vec4 c,n; mat(0,P,c,n); vec3 cor=c.rgb; float hh=c.a; vec2 nd=n.xy; float ca=n.z, gl=n.w; float feito=0.; float bor=0.; float che=0.;
 float nit=clamp(1.6/uZ,.012,.2);
 for(int k=0;k<7;k++){ if(w[k]<.02) continue; vec4 d,e; mat(k+1,P,d,e); bool obra=k>=5||(k>=3&&uDobra.y<=0.); float am=obra?0.:(k==4?.22:.42);
  float q=w[k]+(d.a-.5)*am-(hh-.5)*am*.5; float s=smoothstep(.5-nit-am*.18,.5+nit+am*.18,q); 
  float degr=(k==3||k>=5)?.05:(k==4?-.05:0.); if(degr!=0.){ vec2 g=vec2(dFdx(s),dFdy(s))*uZ*degr; nd=nd*(1.-s)-clamp(g,-.8,.8); bor=max(bor,(1.-abs(s*2.-1.))*.3*step(.001,abs(degr))); }
  else nd*=1.-s; if(cl==3&&k==4) d.rgb*=vec3(.60,.55,.54); if(cl>3&&k>=3) { float lu=dot(d.rgb,vec3(.33)); d.rgb=mix(d.rgb,(mix(vec3(lu),d.rgb,.35)+.08)*(uSCob[cl-4].rgb+.10)*1.25,.85); } cor=mix(cor,d.rgb,s); che=max(che,s); hh=mix(hh,d.a,s); nd+=e.xy*s; ca=mix(ca,e.z,s); gl=mix(gl,e.w,s); if(k>=3) feito=max(feito,s); }
 cor*=1.-bor;
 // variação larga: seco no alto, fresco na baixa
 cor*=mix(1.,.86+.30*(lar*.5+.5),1.-feito*.7); cor=mix(cor,cor*vec3(1.10,1.02,.86),clamp(h*.22,0.,.5)*(1.-feito));
 // rocha onde fica íngreme
 { float d=decl+(hh-.5)*.22+lar*.12+smoothstep(.5,2.2,h)*.12; float s=smoothstep(.34,.62,d)*(1.-feito); s=max(s,smoothstep(2.1,3.2,h+lar*.8)*.85*(1.-feito)); if(s>.01){ vec4 d2,e; mat(8,P,d2,e); vec3 rc=d2.rgb*(.74+.46*smoothstep(.2,3.8,h)); cor=mix(cor,rc,s); nd=mix(nd,e.xy*1.25,s); ca=mix(ca,e.z,s); gl=mix(gl,e.w,s); hh=mix(hh,d2.a,s); } 
   float hs=h; if(h>nv-1.2){ hs=0.; for(int k=0;k<8;k++){ float a=float(k)*.785; hs+=texture(uR,uv+vec2(cos(a),sin(a))*(k%2==0?.45:.9)/uM).z; } hs=min(h,hs/8.+.25); } float t=smoothstep(nv-.45,nv+.45,hs+lar*.9+(hh-.5)*1.1-.22*min(decl,2.5)); t*=1.-feito; if(t>.01){ vec4 d2,e; mat(9,P,d2,e); cor=mix(cor,d2.rgb,t); nd=mix(nd,e.xy,t); ca=mix(ca,1.,t); gl*=1.-t; } }
 vec2 N=nn+nd*.62;
 // água
 float em=0.; if(cl>3){ em=gl*(1.-feito); gl*=.15; if(cl==4) em*=smoothstep(-.22,.38,fbg(P/11.+3.,4,.55,uSem+97))*1.15; } { float bw=max(nit,.03); float q=ag+(hh-.5)*.10; float s=smoothstep(.5-bw,.5+bw,q); float mo=smoothstep(.30,.5,q)*(1.-s)*(1.-feito); cor*=1.-.42*mo; gl=mix(gl,.35,mo);
  if(s>.003){ float f=clamp((q-.5)*2.1,0.,1.); f=f+.12*lar*f; vec3 g0=uAg[0],g1=uAg[1],g2=uAg[2],es0=uEsp; if(cl>=0){ g0=uAgC[cl*3]; g1=uAgC[cl*3+1]; g2=uAgC[cl*3+2]; es0=uEsC[cl]; } vec3 a=f<.35?mix(g0,g1,f/.35):mix(g1,g2,smoothstep(.35,1.,f)); a=mix(mix(cor,a,.55),a,smoothstep(0.,.3,f)); 
   vec2 u1=P/7.3+vec2(uT*.010,uT*.006),u2=P.yx/4.1-vec2(uT*.008,-uT*.011); vec4 e1=texture(uN,vec3(u1,11)),e2=texture(uN,vec3(u2,11)); vec2 on=(e1.xy+e2.yx-1.)*uOnda; float cr=texture(uC,vec3(u1,11)).a*texture(uC,vec3(u2,11)).a;
   a*=.9+.5*(cr-.2); float li=.5+.5*sin((q-.5)*46.-uT*.7+dob.x*7.); float es=(1.-smoothstep(.0,.055,q-.5))*.85+smoothstep(.72,.95,li)*(1.-smoothstep(.02,.24,q-.5))*.42*smoothstep(.35,.6,cr*2.2); em*=1.-s; if(cl==3||cl==4){ // lava: crosta escura rachada, com fogo nas frestas e no meio
    float v1=abs(fbg(P*.75+vec2(uT*.015,uT*.008),4,.55,uSem+90)),v2=abs(fbg(P*2.1-vec2(uT*.02,0.),3,.5,uSem+93)); float fo=max(1.-smoothstep(.02,.15,v1),(1.-smoothstep(.0,.10,v2))*.7); fo=max(fo,smoothstep(.55,1.,f)*(cl==4?.18+.60*smoothstep(.40,.68,fbg(P*.36+vec2(uT*.01,0.),4,.55,uSem+99)*.5+.5):.75))*smoothstep(.0,.10,q-.5); a=mix(vec3(.13,.07,.06)*(.7+hh*.7),mix(g0,mix(g1,g2,fo*fo),smoothstep(.3,.95,fo)),smoothstep(.12,.6,fo)); em=smoothstep(.15,.75,fo)*.85*s*(1.-feito); }
   else if(cl==9){ // abismo: o vazio lá embaixo, com estrelas e um fio de névoa na beira
    float pr=smoothstep(.0,.13,q-.5),ne=fbg(P*.32+vec2(uT*.012,-uT*.007),5,.55,uSem+94)*.5+.5; a=mix(cor*.62,mix(g1,g2,pr),smoothstep(.03,.12,q-.5)); { float ca2=q-.5+hh*.03+dob.x*.035,fa=.5+.5*sin(ca2*95.); a=mix(a,cor*mix(.18,.62,fa)*(1.-smoothstep(.0,.12,ca2)*.92),1.-smoothstep(.08,.14,ca2)); } a+=g0*smoothstep(.52,.9,ne)*.34*smoothstep(.08,.26,q-.5); float st=0.; for(int k=0;k<2;k++){ vec2 e=P*(2.3+float(k)*2.9); ivec2 i=ivec2(floor(e)); vec2 f2=fract(e)-.5-(h2(i,uSem+61+k)-.5)*.7; st+=step(.66,h1(i,uSem+71+k))*smoothstep(.09+1.2/uZ,.0,length(f2))*1.3*(.5+.5*sin(uT*.8+h1(i,uSem+5)*40.)*.6+.2); } st*=smoothstep(.05,.18,q-.5); a=mix(a,vec3(.80,.90,1.),clamp(st,0.,1.)); em=(st*.8+smoothstep(.5,.9,ne)*.16)*s*(1.-feito); }
   else { a=mix(a,es0,clamp(es,0.,.9)*(1.-feito*.85)); if(cl==5||cl==7||cl==8){ float v1=abs(fbg(P*.55+vec2(uT*.018,-uT*.011),4,.55,uSem+95)); em=((1.-smoothstep(.0,.16,v1))*.55+clamp(es,0.,1.)*.35+.07)*(cl==7?.45:1.)*s*(1.-feito); a=mix(a,mix(g0,es0,.35),(1.-smoothstep(.0,.13,v1))*.55*(cl==7?.4:1.)); if(cl==7){ float na=fbg(P*.42+vec2(uT*.006,0.),5,.6,uSem+98)+.28*(1.-smoothstep(.0,.16,q-.5)),np=smoothstep(.10,.17,na); a=mix(a,mix(vec3(.30,.34,.10),vec3(.50,.53,.20),smoothstep(.12,.45,na+cr*.2)),np*.86); em*=1.-np*.9; on*=1.-np*.8; } } }
   a=mix(a,cor*vec3(.36,.42,.46)+a*.10,feito); cor=mix(cor,a,s); che=max(che,s); N=mix(N,on*mix(.5,.18,feito)*(cl==9?0.:1.),s); oc=mix(oc,1.,s*.7); ca=mix(ca,1.,s); gl=mix(gl,cl==3||cl==4?.12:cl==9?.03:.92,s); } }
 cor*=mix(.62,1.,ca);
 bool fora=p.x<0.||p.y<0.||p.x>uM.x||p.y>uM.y||texture(uK,uv).r<.5;
 if(uVao>0){ vec2 q=(p-uBx.xy)/max(uBx.zw,.01); vec3 b=uBx.z>0.?textureLod(uBaixo,q,0.).rgb*.5:vec3(.03); cor=mix(b,cor,che); N*=che; gl*=che; } else che=1.;
 N/=max(1.,length(N)*1.04); o0=vec4(cor,che); o1=vec4(N,h+(hh-.5)*.03,1.); o2=vec4(em,gl,oc,1.); if(fora) { o0=vec4(0.,0.,0.,uVao>0?0.:1.); o1=vec4(0.,0.,-1.,1.); o2=vec4(0.,0.,1.,1.);} }`;

  const VS_SEG = `#version 300 es
precision highp float; layout(location=0) in vec4 aS; uniform vec2 uV,uT2; uniform float uZ,uRaio; out vec2 vP; flat out vec4 vS;
void main(){ vec2 a=aS.xy,b=aS.zw,d=b-a; float l=max(length(d),1e-4); d/=l; vec2 n=vec2(-d.y,d.x); vec2 q=vec2(gl_VertexID&1,gl_VertexID>>1)*2.-1.; vec2 p=(a+b)*.5+d*q.x*(l*.5+uRaio)+n*q.y*uRaio; vP=p; vS=aS; gl_Position=vec4((p-uV)*uZ/uT2*2.-1.,0.,1.); }`;
  const FS_SEG = CAB + `in vec2 vP; flat in vec4 vS; out vec4 o; void main(){ vec2 d=vS.zw-vS.xy; float t=clamp(dot(vP-vS.xy,d)/max(dot(d,d),1e-6),0.,1.); o=vec4(length(vP-vS.xy-d*t)); }`;
  const FS_PAREDE = CAB + M.GLSL_RUIDO + M.GLSL_SOMBRA + `
uniform vec2 uV,uO; uniform float uZ; uniform sampler2D uS,uR; uniform vec2 uM; uniform sampler2DArray uC,uN; uniform float uEsp,uAlt,uNeon; uniform vec3 uNe[2]; uniform int uPasso,uSem;
layout(location=0) out vec4 o0; layout(location=1) out vec4 o1; layout(location=2) out vec4 o2;
void main(){ vec2 px=gl_FragCoord.xy; float d=texelFetch(uS,ivec2(px),0).r; if(d>1.4) discard; vec2 p=uV+px/uZ,P=p+uO; 
 if(uPasso==0){ float a=.42*exp(-max(0.,d-uEsp*.5)*4.5); o0=vec4(vec3(.05,.04,.05)*a,a); o1=vec4(0.); o2=vec4(0.); return; }
 float jag=uNeon>0.?0.:(gn(P*5.,uSem+4)*.018); float m=uEsp*.5+jag; float nit=.8/uZ; float a=1.-smoothstep(m-nit,m+nit,d); if(a<.004) discard;
 vec2 T=vec2(textureSize(uS,0)); vec2 g=vec2(texelFetch(uS,ivec2(px)+ivec2(1,0),0).r-texelFetch(uS,ivec2(px)-ivec2(1,0),0).r,texelFetch(uS,ivec2(px)+ivec2(0,1),0).r-texelFetch(uS,ivec2(px)-ivec2(0,1),0).r); float gg=length(g); g=gg>1e-5?g/gg:vec2(0);
 float bi=smoothstep(m*.45,m,d); vec2 G=vec2(1./uZ/5.,0.); vec4 c=textureGrad(uC,vec3(P/5.,10),G,G.yx),n=textureGrad(uN,vec3(P/5.,10),G,G.yx); n.xy=n.xy*2.-1.;
 vec2 N=n.xy*.55+g*bi*.62; vec3 cor=c.rgb*mix(.7,1.,n.z)*(1.06-.22*bi); if(uTemS>0) cor=pedraS(cor,sombra(p/uM)); float e=0.,gl=n.w;
 if(uNeon>0.){ float f=1.-smoothstep(.018,.03+nit,d); vec3 ne=mix(uNe[0],uNe[1],smoothstep(-.12,.12,gn(P/7.,uSem+31))); cor=mix(cor,ne,f); e=f; }
 float h=texture(uR,clamp(p/uM,0.,1.)).z; o0=vec4(cor*a,a); o1=vec4(N*a,(h+uAlt-bi*.06)*a,a); o2=vec4(e*a,gl*a,a,a); }`;

  const VS_PECA = `#version 300 es
precision highp float; layout(location=0) in vec4 aP; layout(location=1) in vec4 aR; layout(location=2) in vec4 aX; layout(location=3) in vec4 aCor; layout(location=4) in float aZ; // aZ: quanto a peça está acima do chão
uniform vec2 uV,uT2,uM,uF; uniform float uZ,uD; uniform sampler2D uR; out vec2 vU,vP,vLo; flat out vec4 vG; flat out vec4 vC; flat out float vH0,vChato,vComum;
void main(){ vec2 q=vec2(gl_VertexID&1,gl_VertexID>>1); vec2 l=(q-.5)*aR.zw/uD; vLo=l; l*=aP.w; l.x*=aX.y; float c=cos(aP.z),s=sin(aP.z); vec2 p=aP.xy+vec2(c*l.x-s*l.y,s*l.x+c*l.y);
 vP=p; vU=(aR.xy+q*aR.zw)/uF; vG=vec4(c,s,aX.y,aX.x*aP.w); vC=aCor; vChato=aX.z; vComum=aX.w; vH0=textureLod(uR,clamp(aP.xy/uM,0.,1.),0.).z+aZ; gl_Position=vec4((p-uV)*uZ/uT2*2.-1.,0.,1.); }`;
  const FS_PECA = CAB + M.GLSL_RUIDO + M.GLSL_SOMBRA + M.GLSL_PALHA + `in vec2 vLo;
uniform vec4 uPe[3]; // tinta das peças de um plano (mesa.tema.peca); sem ela, a cor é a original
vec3 tinge(vec3 k,float nz,float em){ if(uPe[0].w<=0.) return k; float l=clamp(dot(k,vec3(.3,.55,.15))*1.6,0.,1.); vec3 c=mix(k,mix(uPe[0].rgb,uPe[1].rgb,l),uPe[0].w); return mix(k,mix(c,uPe[2].rgb,uPe[2].w*smoothstep(.75,.25,nz)),1.-em); }
in vec2 vU,vP; uniform sampler2D uCli,uK; uniform vec2 uM,uO; uniform int uTemC,uSem; uniform vec4 uCob; uniform vec3 uCoC[4]; flat in vec4 vG; flat in vec4 vC; flat in float vH0,vChato,vComum; uniform sampler2D uCor,uRel,uBri;
layout(location=0) out vec4 o0; layout(location=1) out vec4 o1; layout(location=2) out vec4 o2;
void main(){ vec4 c=texture(uCor,vU); float a=c.a*min(vC.a,1.); if(a<.01) discard; vec3 r=texture(uRel,vU).rgb; vec3 b=texture(uBri,vU).rgb; vec2 n=r.xy*2.-1.; n=mix(vec2(0.),n,step(.02,length(n))); n.x*=vG.z; n=vec2(vG.x*n.x-vG.y*n.y,vG.y*n.x+vG.x*n.y);
 if(vC.a>2.){ float mx=max(c.r,max(c.g,c.b)),L=dot(c.rgb,vec3(.3,.55,.15)),w=smoothstep(.22,.36,(mx-min(c.r,min(c.g,c.b)))/(mx+1e-4))*smoothstep(.10,.22,L)*smoothstep(.30,.42,r.z)*smoothstep(.34,.20,c.r-c.g); if(w>.01){ vec2 f=palha(vLo,(vC.a-1.)*.5); c.rgb=mix(c.rgb,c.rgb*mix(1.,.43/L,.62)*f.x,w); vec2 tg=vC.a>4.&&vC.a<6.?normalize(vec2(-vLo.y,vLo.x)+1e-5):vec2(1.,0.); tg.x*=vG.z; tg=vec2(vG.x*tg.x-vG.y*tg.y,vG.y*tg.x+vG.x*tg.y); n+=tg*w*(f.y*.45-dot(n,tg)*.70); } }
 vec3 k=c.rgb; k*=mix(vC.rgb*2.,vec3(1.),b.r); k=tinge(k,sqrt(max(0.,1.-dot(n,n))),b.r);
 if(uTemC>0){ vec2 uv=vP/uM; vec4 q=texture(uCli,uv)*uCob; float t=max(max(q.r,q.g),max(q.b,q.a)); if(t>.01&&texture(uK,uv).g<.5){ vec3 co=t==q.r?uCoC[0]:t==q.g?uCoC[1]:t==q.b?uCoC[2]:uCoC[3]; float pl=1.-length(n)+gn((vP+uO)*5.,uSem+27)*.5+(dot(c.rgb,vec3(.33))-.4)*.35; float s=t*smoothstep(.28,.72,pl)*(1.-b.r)*(vChato>.5?.6:1.); k=mix(k,co*(.80+.26*(dot(c.rgb,vec3(.33)))),s); }
  if(uTemS>0&&texture(uK,uv).g<.5) k=cobreS(alheia(k,sombra(uv),vComum*(1.-b.r)),sombra(uv),1.-length(n)+gn((vP+uO)*5.,uSem+27)*.5+(dot(c.rgb,vec3(.33))-.4)*.35,(1.-b.r)*(vChato>.5?.6:1.));
  if(uTemS>0&&vComum!=0.&&texture(uK,uv).g<.5){ vec2 sb=sombra(uv); if(sb.y>.02){ int d=int(sb.x); float bo=smoothstep(.45,.95,length(n))*uSRe[d].y*sb.y*(1.-b.r); k=mix(k,uSAr[d].rgb,bo*.6); b.r=max(b.r,bo*.22); } } }
 float ah=smoothstep(.35,.75,a); float h=vH0+r.z*vG.w; o0=vec4(k*a,a); if(vChato>.5){ o1=vec4(n*a*.0,0.,0.); o2=vec4(b.r*a,b.g*a,a,a); } else { o1=vec4(n*ah,h*ah,ah); o2=vec4(b.r*a,b.g*a,a,a); } }`;

  // ---------------------------------------------------------------- luz
  const FS_OCLUSAO = CAB + `
uniform sampler2D uG1,uSL; uniform vec2 uV,uM; uniform float uZ,uSs; uniform vec3 uL; uniform float uAlc,uAlM; out vec4 o;
void main(){ ivec2 T=textureSize(uG1,0); vec2 px=gl_FragCoord.xy*uAlc; ivec2 ip=ivec2(px); float h=texelFetch(uG1,min(ip,T-1),0).z; float ig=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))));
 vec2 d=normalize(uL.xy); float te=uL.z/length(uL.xy); float oc=0.; float s=.03+.05*ig; for(int k=0;k<34;k++){ float r=h+.05+s*te; vec2 q=px+d*s*uZ; if(r>uAlM||q.x<0.||q.y<0.) break; float H=texelFetch(uG1,min(ivec2(q),T-1),0).z; oc=max(oc,(H-r)/(.05+s*.13)); s+=.055+s*(uAlM>7.?.095:.075); }
 float so=1.-clamp(oc,0.,1.); vec2 p=uV+px/uZ; so=min(so,texture(uSL,p/uM).r);
 float ao=0.; for(int k=0;k<10;k++){ float a=(float(k)+ig)*.6283*1.0; float r=(k%2==0?.16:.42)*(.6+.8*ig); vec2 q=px+vec2(cos(a),sin(a))*r*uZ; float H=texelFetch(uG1,clamp(ivec2(q),ivec2(0),T-1),0).z; ao+=clamp((H-h-.04)/(r*2.2),0.,1.); } 
 o=vec4(mix(1.,so,uSs),clamp(1.-ao/10.*1.25,0.,1.),h*.1+.2,1.); }`;
  const FS_BORRA = CAB + `uniform sampler2D uX; out vec4 o; void main(){ ivec2 p=ivec2(gl_FragCoord.xy),T=textureSize(uX,0)-1; vec4 c=texelFetch(uX,p,0); vec3 s=vec3(0); for(int y=-2;y<=2;y++)for(int x=-2;x<=2;x++){ vec4 q=texelFetch(uX,clamp(p+ivec2(x,y),ivec2(0),T),0); float w=exp(-abs(q.b-c.b)*60.)*exp(-float(x*x+y*y)*.18); s+=vec3(q.rg,1.)*w; } o=vec4(s.xy/s.z,c.b,1.); }`;
  const VS_LUZ = `#version 300 es
precision highp float; layout(location=0) in vec4 aP; layout(location=1) in vec4 aC; uniform vec2 uV,uT2; uniform float uZ; out vec2 vP; flat out vec4 vL,vC;
void main(){ vec2 q=vec2(gl_VertexID&1,gl_VertexID>>1)*2.-1.; vec2 p=aP.xy+q*aP.z; vP=p; vL=aP; vC=aC; gl_Position=vec4((p-uV)*uZ/uT2*2.-1.,0.,1.); }`;
  const FS_LUZ = CAB + `in vec2 vP; flat in vec4 vL,vC; uniform sampler2D uG1; uniform vec2 uV; uniform float uZ; out vec4 o;
void main(){ vec2 d=vL.xy-vP; float r=length(d)/vL.z; if(r>1.) discard; float f=1.-r*r; f=f*f/(1.+r*r*9.); ivec2 T=textureSize(uG1,0); float b=1.; float ig=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))));
 float h0=texelFetch(uG1,clamp(ivec2((vP-uV)*uZ),ivec2(0),T-1),0).z; float l=length(d); for(int k=0;k<14;k++){ float t=(float(k)+ig)/14.; if(l*(1.-t)<vC.a) break; vec2 q=(vP+d*t-uV)*uZ; float H=texelFetch(uG1,clamp(ivec2(q),ivec2(0),T-1),0).z; float raio=mix(h0,vL.w,t); b=min(b,1.-clamp((H-raio-.12)*3.5,0.,1.)); }
 o=vec4(vC.rgb*f*b,1.); }`;
  const FS_ILUMINA = CAB + `
uniform sampler2D uG0,uG1,uG2,uOc,uLa,uCl; uniform vec3 uL,uSF,uCF,uSD,uCD; uniform vec2 uV,uM,uLp; uniform sampler2D uK; uniform float uZ,uEm,uMol,uRef; out vec4 o;
void main(){ float kd=texture(uK,(uV+gl_FragCoord.xy/uZ)/uM).g*step(texelFetch(uG1,ivec2(gl_FragCoord.xy),0).w,1.5); vec3 uSol=mix(uSF,uSD,kd),uCeu=mix(uCF,uCD,kd); float uLamp=mix(uLp.x,uLp.y,kd); ivec2 p=ivec2(gl_FragCoord.xy); vec2 uv=gl_FragCoord.xy/vec2(textureSize(uG0,0)); vec4 a=texelFetch(uG0,p,0),b=texelFetch(uG1,p,0),e=texelFetch(uG2,p,0); vec4 oc=texture(uOc,uv); 
 vec3 cor=pow(a.rgb,vec3(2.2)); vec3 n=vec3(b.xy,sqrt(max(.03,1.-dot(b.xy,b.xy)))); float nl=max(0.,dot(n,uL)); float so=oc.r; float ao=oc.g*mix(.35,1.,e.b);
 vec3 la=texture(uLa,uv).rgb; la/=1.+max(la.r,max(la.g,la.b))*.55; vec3 am=uCeu*(.62+.38*n.z-.18*(n.x+n.y)*.7)*ao; float gl=e.g;
 { float cl_=max(a.r,max(a.g,a.b)),es_=min(a.r,min(a.g,a.b)); uSol=mix(uSol,vec3(dot(uSol,vec3(.3,.5,.2)))*vec3(.93,1.,1.10),smoothstep(.64,.82,es_)*(1.-smoothstep(.10,.18,cl_-es_))*smoothstep(-.06,.0,a.b-a.r)); } // neve: branco sem cor recebe o sol sem o amarelo, para não parecer areia
 vec3 v=cor*(uSol*nl*so+am+la*uLamp*(.55+.45*n.z)*mix(.6,1.,oc.g));
 vec3 hv=normalize(uL+vec3(0,0,1)); float sp=pow(max(0.,dot(n,hv)),mix(12.,90.,gl))*gl; v+=uSol*sp*so*.55; 
 // chão molhado devolve a luz das lâmpadas esticada
 if(gl>.02){ vec3 rf=vec3(0); for(int k=1;k<=5;k++){ rf+=texture(uLa,uv+n.xy*.05+vec2(0.,-float(k)*.012)).rgb; } rf*=.2; rf/=1.+max(rf.r,max(rf.g,rf.b))*1.4; v+=rf*gl*gl*uLamp*(.035+.05*uMol); v+=uCeu*gl*gl*.08*(1.+3.*max(0.,-n.y));
  vec3 es=vec3(0); for(int k=1;k<14;k++){ float t=float(k)/14.; for(int s=-1;s<=1;s+=2) es+=texture(uCl,uv+vec2(n.x*.03,float(s)*t*uRef)).rgb*(1.-t); } v+=es/13.*gl*gl*(.25+.75*uMol)*smoothstep(.35,.8,gl)*1.3; }
 v+=pow(a.rgb,vec3(1.8))*e.r*uEm; o=vec4(v,1.); }`;
  const FS_CLARAO = CAB + `uniform sampler2D uG0,uG2; uniform float uEm; out vec4 o; void main(){ vec2 uv=gl_FragCoord.xy*4./vec2(textureSize(uG0,0)); vec3 c=vec3(0); for(int k=0;k<4;k++){ vec2 q=uv+(vec2(k&1,k>>1)*2.-1.)/vec2(textureSize(uG0,0)); float e=texture(uG2,q).r; c+=pow(texture(uG0,q).rgb,vec3(1.8))*e; } o=vec4(c*.25*uEm,1.); }`;
  const FS_GAUSS = CAB + `uniform sampler2D uX; uniform vec2 uD; out vec4 o; void main(){ vec2 T=vec2(textureSize(uX,0)); vec2 uv=gl_FragCoord.xy/T; vec3 s=vec3(0); float w=0.; for(int k=-7;k<=7;k++){ float g=exp(-float(k*k)/18.); s+=texture(uX,uv+uD*float(k)/T).rgb*g; w+=g; } o=vec4(s/w,1.); }`;

  // ---------------------------------------------------------------- acabamento
  /* Bruma do que ainda está chegando: cada quadra do mapa tem um ponto de 0 (nem chegou) a 1 (versão final). Fora do mapa é tudo bruma.
     uBru: tamanho coberto pelos pontos, força, e quanto dela fica sempre na beira da tela. */
  M.GLSL_BRUMA = `uniform sampler2D uMad; uniform vec4 uBru;
float bruma(vec2 p,vec2 P,vec2 tela,float t,int s,float larga){ if(uBru.z<=0.) return 0.; float n=fbg(P/8.+vec2(t*.02,t*.011),4,.55,s+90); float e=min(min(p.x,p.y),min(uM.x-p.x,uM.y-p.y)); float m=texture(uMad,p/uBru.xy).r; m=smoothstep(0.,1.,m+n*1.6*m*(1.-m))*smoothstep(0.,larga,e+n*larga*.5+.1); vec2 q=(tela*2.-1.)*vec2(.84,.78); return clamp(max(1.-m,uBru.w*smoothstep(.60,1.12,length(q)+n*.16)),0.,1.)*uBru.z; }
`;
  const FS_FINAL = CAB + M.GLSL_RUIDO + M.GLSL_SOMBRA + M.GLSL_AR + `uniform float uArS;
uniform sampler2D uX,uG0,uG1,uG2,uCl; uniform vec2 uV,uO,uM,uMarg,uTela; uniform sampler2D uK; uniform float uMk,uPap; uniform vec3 uLin; uniform float uZ,uVira,uT,uNev,uChuva; uniform sampler2D uCli; uniform int uTemC; uniform vec3 uTin,uSo,uBr,uNc; uniform vec4 uAr,uAs; uniform vec4 uGr; uniform vec3 uGc; uniform vec4 uPin; uniform vec3 uPc; uniform int uSem; uniform float uNoite; uniform vec3 uFundo,uJan; uniform int uVao; uniform sampler2D uBaixo; uniform vec4 uBx; uniform vec3 uL; out vec4 o;
` + M.GLSL_BRUMA + `float alt(ivec2 p){ return texelFetch(uG1,clamp(p,ivec2(0),textureSize(uG1,0)-1),0).z; }
vec3 alb(ivec2 p){ return texelFetch(uG0,clamp(p,ivec2(0),textureSize(uG0,0)-1),0).rgb; }
float risca(vec2 p,float a,float e,float l){ vec2 d=vec2(cos(a),sin(a)); float x=dot(p,vec2(-d.y,d.x))*e+gn(p*1.4,uSem+5)*.9; float f=abs(fract(x)-.5)*2.; float q=fwidth(x)*2.; return smoothstep(l+q,l-q,f); }
void main(){ vec2 g=gl_FragCoord.xy; if(uVira>.5) g.y=uTela.y-g.y; vec2 px=g+uMarg; ivec2 ip=ivec2(px); vec2 p=uV+px/uZ,P=p+uO; vec2 uv=px/vec2(textureSize(uX,0)); 
 vec3 v=texelFetch(uX,ip,0).rgb; vec3 cl=texture(uCl,uv).rgb; v+=cl*.55;
 // névoa em bancos, mais grossa na baixa
 if(uNev>0.){ float n=fbg(P/6.5+vec2(uT*.012,0.),4,.55,uSem+60)*.5+.5; float f=clamp(uNev*(1.25*smoothstep(.28,.75,n)+.35)*(1.-smoothstep(.3,3.2,alt(ip))*.75),0.,.93); vec3 nc=pow(uNc,vec3(2.2))*mix(.85,.16,uNoite)+cl*.6; v=mix(v,nc,f); }
 vec2 sb=uVao>0?vec2(0.):sombra(p/uM)*vec2(1.,1.-step(.5,texture(uK,p/uM).g)); v=brumaS(v,sb,P,alt(ip),uT,uSem,uNoite,cl);
 // curva de filme e gradação
 v=v*(1.+v*.12)/(1.+v*.62); v=pow(max(v,0.),vec3(1./2.2)); float lu=dot(v,vec3(.3,.59,.11)); v=mix(vec3(lu),v,uAs.x); v=mix(v,v*mix(uSo*1.7,vec3(1.),smoothstep(0.,.55,lu)),.45); v=mix(v,v*mix(vec3(1.),uBr*1.06,smoothstep(.4,1.,lu)),.6); v=(v-.5)*uAs.y+.5; 
 // traço de tinta: onde a altura salta e onde a cor muda de repente
 float es=clamp(uZ*.017,.75,3.); int k=max(1,int(es+.5)); float h=alt(ip); float sl=0.; float vi=0.; for(int i=0;i<8;i++){ ivec2 d=ivec2((i<3?-1:i<5?0:1),(i==0||i==3||i==5)?-1:(i==1||i==6)?0:1)*k; float q=h-alt(ip+d); sl=max(sl,-q); vi=max(vi,q); } vec3 c0=alb(ip+ivec2(k,0))-alb(ip-ivec2(k,0)),c1=alb(ip+ivec2(0,k))-alb(ip-ivec2(0,k)); float ec=length(c0)+length(c1);
 float var=.72+.5*gn(P*2.3,uSem+7); float li=.12+5.5/uZ; float tr=smoothstep(li,li*2.6,max(sl,vi*.8))*.95+smoothstep(.42,1.05,ec)*.26*min(1.,uZ/60.); tr=clamp(tr*var,0.,1.)*uAr.x*(1.-smoothstep(.1,.5,texelFetch(uG2,ip,0).r)); 
 float perto=smoothstep(9.,26.,uZ); v=mix(v,uTin,tr*mix(.45,1.,perto));
 // hachura de gravura na sombra
 if(uAr.y>0.){ float L=dot(v,vec3(.3,.59,.11)); float ee=clamp(uZ/7.,3.,9.); float s1=risca(P,.75,ee,.6*smoothstep(.33,.10,L+gn(P*.7,uSem+9)*.09)), s2=risca(P,-.55,ee*.9,.5*smoothstep(.15,.02,L)); float brl=texelFetch(uG2,ip,0).r; v=mix(v,uTin,max(s1*.55,s2*.6)*uAr.y*(1.-brl)); v=mix(v,v*1.13+.02,uAr.y*smoothstep(.4,.7,L)*risca(P,.75,ee,.3)*.25); }
 // chuva; na neve caem flocos, no vulcão caem cinzas
 float fl=0.; if(uTemC>0&&uChuva>0.){ vec4 q=texture(uCli,p/uM); fl=q.r+q.a; if(fl>.02){ vec2 g=(px+uJan.xy)/uJan.z; float r=0.; for(int c=0;c<4;c++){ float e=13.+float(c)*9.; vec2 u=g*e+vec2(sin(uT*.5+g.y*5.+float(c)*2.)*.35,-uT*(1.1+float(c)*.22)); ivec2 i=ivec2(floor(u)); vec2 f=fract(u)-.5-vec2(h1(i,c+20)-.5,h1(i,c+40)-.5)*.5; float z=h1(i,c+3); r+=step(.52,z)*smoothstep(.17,.03,length(f)/(.55+z*.7))*(.95-float(c)*.14); } v=mix(v,q.r>q.a?vec3(.97,.98,1.):vec3(.42,.38,.36),clamp(r*min(1.,uChuva*1.6),0.,.95)*fl); } }
 fl=max(fl,sb.y); if(uArS>0.) v=arS(v,sb,(px+uJan.xy)/uJan.z,uT,uSem,uChuva,uNoite);
 if(uChuva>0.&&fl<.98){ vec2 q=(g+uJan.xy)/uJan.z; float r=0.; for(int c=0;c<3;c++){ float e=26.+float(c)*17.; vec2 u=vec2(q.x*e*2.2+q.y*e*.42,q.y*e*.16-uT*(1.6+float(c)*.5)); ivec2 i=ivec2(floor(u)); vec2 f=fract(u); float z=h1(i,c+3); r+=step(.86,z)*smoothstep(.07,.0,abs(f.x-.5))*smoothstep(0.,.3,f.y)*smoothstep(1.,.5,f.y)*.35; } v+=r*(1.-fl)*uChuva*vec3(.55,.65,.8); }
 // andar de cima: onde não há piso aparece a foto do andar de baixo, desbotada, com a sombra da beirada
 float vz=0.; if(uVao>0){ float c=texelFetch(uG0,ip,0).a; vec2 q=(p-uBx.xy)/max(uBx.zw,.01),d=normalize(uL.xy)*uZ; vec3 b=uFundo; if(uBx.z>0.&&min(min(q.x,q.y),min(1.-q.x,1.-q.y))>0.){ b=texture(uBaixo,q).rgb; float s=0.; for(int k=1;k<7;k++) s+=texture(uG0,(px+d*float(k)*.16)/vec2(textureSize(uG0,0))).a; b=mix(uFundo,mix(vec3(dot(b,vec3(.3,.59,.11))),b,.6),.52)*(1.-s*.075); vz=1.; } v=mix(b,v,c); if(c>.5) vz=1.; }
 // grão de papel
 v+=(h1(ivec2(floor(P*70.)),uSem)-.5)*uAs.z*(.6+perto*.4)+ (vn(P*9.,100000,3)-.5)*uAs.z;
 // grade
 float gl=0.; if(uGr.x>.5||uPap>0.){ float d; if(uGr.x<1.5){ vec2 f=abs(fract(p-.5)-.5); d=min(f.x,f.y); } else { vec2 s=vec2(1.,1.7320508); vec2 q=P; vec2 a=mod(q,s)-s*.5,b=mod(q-s*.5,s)-s*.5; vec2 r=dot(a,a)<dot(b,b)?a:b; r=abs(r); d=.5-max(dot(r,s*.5),r.x); } float w=max(.5/uZ,.011); float l=1.-smoothstep(w,w+1./uZ,d); gl=l; if(uGr.x>.5){ float L=dot(v,vec3(.3,.59,.11)); v=mix(v,mix(uGc,vec3(1.)-uGc*.4,smoothstep(.42,.12,L)),l*uGr.y*mix(1.,.5,smoothstep(.42,.12,L))); } }
 vec2 b=min(p,uM-p); float dn=min(b.x,b.y); if(uMk>.5) dn=min(dn,(texture(uK,clamp(p/uM,0.,1.)).r-.5)*2.);
 if(uVao>0) dn=vz>.5?1.:-1.;
 float vg=length((p/uM-.5)*vec2(1.,.92)); v*=1.-uAs.w*smoothstep(.36,.78,vg);
 // borda do que já foi aberto: tinta e um leve escurecer; em volta, papel com a grade bem fraca
 if(uMk>.5){ v*=mix(.70,1.,smoothstep(0.,.6,dn)); v=mix(v,uTin,.85*(1.-smoothstep(.02+.6/uZ,.05+1.6/uZ,abs(dn)))); }
 vec3 pa=uFundo; if(uPap>0.){ float n=fbg(P/4.3,4,.55,uSem+80); pa*=1.+uPap*(.12*n-.34*smoothstep(-.8,0.,dn)); pa=mix(pa,uLin,gl*uPap*.30*(.75+.5*n)*smoothstep(6.,26.,uZ)); }
 v=mix(pa,v,smoothstep(-.5/uZ,.5/uZ,dn));
 if(uBru.z>0.) v=mix(v,mix(uNc,uFundo,.35+.45*uNoite),bruma(p,P,g/uTela,uT,uSem,5.));
 // cursor do pincel
 if(uPin.z>0.){ float d=length(p-uPin.xy)-uPin.z; float l=1.-smoothstep(.8/uZ,1.9/uZ,abs(d)); float l2=1.-smoothstep(1.6/uZ,3./uZ,abs(d)); v=mix(v,vec3(.04),l2*.4); v=mix(v,uPc,l*.95); v=mix(v,uPc,uPin.w*(1.-smoothstep(-uPin.z,0.,d))*.12); }
 o=vec4(clamp(v,0.,1.),1.); }`;

  M.FS_TERRENO = FS_TERRENO; M.VS_TELA_M = VS_TELA;
  M.Motor = function (tela) {
    const gl = tela.getContext('webgl2', { antialias: false, alpha: false, powerPreference: 'high-performance' });
    if (!gl) throw new Error('sem-webgl2');
    const ext = gl.getExtension('EXT_color_buffer_float'); gl.getExtension('EXT_color_buffer_half_float'); gl.getExtension('OES_texture_float_linear');
    if (!ext && !gl.getExtension('EXT_color_buffer_half_float')) throw new Error('sem-webgl2');
    const eu = { gl, tema: null, rede: true, qual: 1 };
    const vazio = gl.createVertexArray();
    const ALTA = ext ? gl.R32F : gl.R16F;

    // ---------- programas
    const comp = (t, s) => { const x = gl.createShader(t); gl.shaderSource(x, s); gl.compileShader(x); return x; };
    const progs = {}, fontes = {}; let terr = () => null; // terr: os terrenos especiais do mapa aberto (js/terrenos.js)
    function prog(nome, vs, fs, lig) {
      if (!nome.includes('@')) fontes[nome] = [vs, fs];
      const p = gl.createProgram(), a = comp(gl.VERTEX_SHADER, vs), b = comp(gl.FRAGMENT_SHADER, fs); gl.attachShader(p, a); gl.attachShader(p, b); gl.linkProgram(p);
      progs[nome] = { p, a, b, u: null, nome };
    }
    const KPc = gl.getExtension('KHR_parallel_shader_compile'), Va = M.variantes('motor', fontes, prog, KPc && (k => !!progs[k].u || gl.getProgramParameter(progs[k].p, KPc.COMPLETION_STATUS_KHR))); eu.aqueceTerreno = id => Va.aquece(id); eu.terrenoPronto = id => Va.pronta(id);
    function usa(nome) {
      const tl = terr(), tv = tl && Va.nome(nome, tl), q = progs[tv || nome];
      if (!q.u) {
        if (!gl.getProgramParameter(q.p, gl.LINK_STATUS)) throw new Error(nome + ': ' + gl.getShaderInfoLog(q.a) + gl.getShaderInfoLog(q.b) + gl.getProgramInfoLog(q.p));
        q.u = {}; const n = gl.getProgramParameter(q.p, gl.ACTIVE_UNIFORMS); let un = 0;
        gl.useProgram(q.p);
        for (let i = 0; i < n; i++) { const f = gl.getActiveUniform(q.p, i); const l = gl.getUniformLocation(q.p, f.name); if (!l) continue; const k = f.name.replace('[0]', ''); const am = f.type === gl.SAMPLER_2D || f.type === gl.SAMPLER_2D_ARRAY; q.u[k] = { l, t: f.type, n: f.size, un: am ? un : -1 }; if (am) gl.uniform1i(l, un++); }
      }
      gl.useProgram(q.p); eu.pr = q; if (tv) { poe(Va.valores(tl)); for (const o of tl) { const f = M.TERRENOS[o.id].uniformes; if (f) poe(f(D.m, o, nome, eu)); } } return q;
    }
    function poe(o) {
      for (const k in o) {
        const f = eu.pr.u[k], v = o[k]; if (!f) continue;
        if (f.un >= 0) { gl.activeTexture(gl.TEXTURE0 + f.un); gl.bindTexture(f.t === gl.SAMPLER_2D ? gl.TEXTURE_2D : gl.TEXTURE_2D_ARRAY, v.t || v); }
        else switch (f.t) { case gl.FLOAT: v.length ? gl.uniform1fv(f.l, v) : gl.uniform1f(f.l, v); break; case gl.INT: v.length ? gl.uniform1iv(f.l, v) : gl.uniform1i(f.l, v); break; case gl.FLOAT_VEC2: gl.uniform2fv(f.l, v); break; case gl.FLOAT_VEC3: gl.uniform3fv(f.l, v); break; case gl.FLOAT_VEC4: gl.uniform4fv(f.l, v); break; }
      }
    }
    const cheia = () => { gl.bindVertexArray(vazio); gl.drawArrays(gl.TRIANGLES, 0, 3); };

    // ---------- texturas e alvos
    const FMT = { [gl.RGBA8]: [gl.RGBA, gl.UNSIGNED_BYTE], [gl.RGBA16F]: [gl.RGBA, gl.HALF_FLOAT], [gl.R16F]: [gl.RED, gl.HALF_FLOAT], [gl.R32F]: [gl.RED, gl.FLOAT], [gl.R8]: [gl.RED, gl.UNSIGNED_BYTE], [gl.RG8]: [gl.RG, gl.UNSIGNED_BYTE] };
    function tex(l, a, f, filtro) {
      const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.texStorage2D(gl.TEXTURE_2D, 1, f, l, a);
      const q = filtro === undefined ? gl.LINEAR : filtro; gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, q); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, q); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
      return { t, l, a, f };
    }
    function alvo(ts) {
      const fb = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, fb); ts.forEach((t, i) => gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0 + i, gl.TEXTURE_2D, t.t, 0));
      gl.drawBuffers(ts.map((_, i) => gl.COLOR_ATTACHMENT0 + i)); return { fb, ts, l: ts[0].l, a: ts[0].a };
    }
    const solta = al => { if (!al) return; al.ts.forEach(t => gl.deleteTexture(t.t)); if (al.rb) gl.deleteRenderbuffer(al.rb); gl.deleteFramebuffer(al.fb); };
    const vai = al => { gl.bindFramebuffer(gl.FRAMEBUFFER, al ? al.fb : null); gl.viewport(0, 0, al ? al.l : tela.width, al ? al.a : tela.height); };

    prog('normalTex', VS_TELA, M.NORMAL_TEX);
    prog('entrada', VS_TELA, FS_ENTRADA); prog('rede0', VS_TELA, fsRede(true)); prog('rede', VS_TELA, fsRede(false)); prog('saida', VS_TELA, FS_SAIDA); prog('semrede', VS_TELA, FS_SEMREDE);
    prog('altura', VS_TELA, FS_ALTURA); prog('normal', VS_TELA, FS_NORMAL); prog('longa', VS_TELA, FS_SOMBRA_LONGA);
    prog('terreno', VS_TELA, FS_TERRENO); prog('seg', VS_SEG, FS_SEG); prog('parede', VS_TELA, FS_PAREDE); prog('peca', VS_PECA, FS_PECA);
    prog('oclusao', VS_TELA, FS_OCLUSAO); prog('borra', VS_TELA, FS_BORRA); prog('luz', VS_LUZ, FS_LUZ); prog('ilumina', VS_TELA, FS_ILUMINA); prog('clarao', VS_TELA, FS_CLARAO); prog('gauss', VS_TELA, FS_GAUSS); prog('final', VS_TELA, FS_FINAL);

    // ---------- materiais do cenário
    const TT = 512; const cacheMat = {}; const receita = t => { const n = 'receita' + t; if (!progs[n]) prog(n, VS_TELA, M.RECEITA(t)); return n; };
    // compila em paralelo, sem travar a página; a tela de abertura espera por isto
    const kp = gl.getExtension('KHR_parallel_shader_compile');
    // T-074: chamava-se prepara, e o prepara do relevo (T-033), mais abaixo, tomou o lugar dele: ninguém esperava a compilação e a primeira abertura congelava de 6 a 9 s
    eu.compila = async (id, passo) => { M.TEMAS[id].mat.concat([M.ONDA]).forEach(m => receita(m.t)); if (id !== 'dnd') casas.forja(); if (!kp) { if (eu.nivel) while (eu.adianta(id)) await calma(); return preClima(); } const l = Object.values(progs).filter(q => !q.u); for (;;) { const f = l.filter(q => gl.getProgramParameter(q.p, kp.COMPLETION_STATUS_KHR)).length; passo && passo((l.length ? f / l.length : 1) * .6); if (f === l.length) break; await new Promise(r => setTimeout(r, 40)); } await aquece(passo); if (eu.nivel) while (eu.adianta(id)) await calma(); preClima(); };
    // receitas dos ambientes compilam depois, sem ninguém esperar
    const preClima = () => { casas.forja(); M.CLIMA_ORD.forEach(c => M.CLIMAS[c].mat.forEach(m => receita(m.t))); };
    // a placa compila de novo quem escreve em vários alvos; um ponto invisível agora evita a travada no primeiro desenho
    let quente = false; const aquece = async passo => { if (quente) return; quente = true; const l = ['terreno', 'parede', 'peca']; for (let i = 0; i < l.length; i++) { await esquenta(l[i]); passo && passo(.6 + .4 * (i + 1) / l.length); } };
    const esquenta = async nome => { const a = alvo([0, 1, 2].map(k => tex(1, 1, k === 1 ? gl.RGBA16F : gl.RGBA8, gl.NEAREST))); gl.bindTexture(gl.TEXTURE_2D, null); gl.disable(gl.BLEND); usa(nome); vai(a); cheia(); const f = gl.fenceSync(gl.SYNC_GPU_COMMANDS_COMPLETE, 0); gl.flush(); for (let t = 0; t < 400; t++) { await new Promise(r => setTimeout(r, 25)); if (gl.clientWaitSync(f, 0, 0) !== gl.TIMEOUT_EXPIRED) break; } gl.deleteSync(f); solta(a); };
    // o castelo visto de cima entra com o mundo: preparado enquanto o planeta nasce nos trabalhadores, atrás da espera. Sem isto a tela parava 0,9 s ao chegar perto do primeiro
    let fora = null; const doFora = () => fora || (fora = M.fora.naDeCima({ gl, prog, usa, poe, vai })); let preparando = null;
    eu.preparaFora = () => preparando || (preparando = M.fora && kp ? (async () => { doFora().forja(); while (!gl.getProgramParameter(progs.casteloC.p, kp.COMPLETION_STATUS_KHR)) await new Promise(r => setTimeout(r, 40)); if (!progs.casteloC.u) await esquenta('casteloC'); })().catch(e => console.warn(e)) : Promise.resolve());
    /* o mesmo para um terreno especial (js/terrenos.js) que só existe em alguns mundos: a cópia dos sombreadores dele fica pronta atrás da espera, enquanto o planeta nasce.
       Compilar em paralelo não basta para quem pinta em três alvos: a placa compila esses de novo no primeiro desenho, e parava a chegada por mais de um segundo */
    const adiantados = {}; eu.preparaTerreno = id => adiantados[id] || (adiantados[id] = kp && !eu.nivel ? (async () => { Va.aquece(id); await Va.pronta(id, 12000); for (const n of ['terreno', 'peca']) if (progs[n + '@' + id]) await esquenta(n + '@' + id); })().catch(e => console.warn(e)) : Promise.resolve());
    /* us: ambientes usados no mapa; cada um soma 6 materiais ao fim da pilha. A pilha guarda as camadas já feitas: um ambiente novo só
       acrescenta as dele, e o computador simples as recebe uma por vez (eu.adianta). */
    const listaMat = id => { const g = M.TEMAS[id].mat.concat([M.ONDA]).map((m, i) => ({ ...m, s: i * 17 + 3 + id.length * 100 })), n = g.length; M.CLIMA_ORD.forEach((c, k) => M.climaTema(id, c).mat.forEach((m, i) => { g[n + k * 6 + i] = { ...m, s: 900 + k * 60 + i * 17 }; })); return { g, n }; }, N4 = M.CLIMA_ORD.length;
    // sb: domínios sombrios que já têm lugar na pilha, na ordem em que chegaram. Só os usados ocupam a placa
    function pilhaDe(id, us) {
      const cl = !!us && us.some(z => z); let P = cacheMat[id]; const novos = us ? M.SOMBRA_ORD.map((_, k) => k).filter(k => us[N4 + k] && !(P && P.sb.includes(k))) : []; if (!P || (cl && !P.cl) || novos.length) { const { g, n } = listaMat(id), V = P, sb = (V ? V.sb : []).concat(novos), n4 = g.length; sb.forEach((k, j) => M.CLIMAS[M.SOMBRA_ORD[k]].mat.forEach((m, i) => { g[n4 + j * 6 + i] = { ...m, s: 1300 + k * 60 + i * 17 }; })); P = cacheMat[id] = { ...arrs(cl ? g.length : n), g, n, cl, sb, feito: new Set(), mip: false, base: M.CLIMA_ORD.map((_, k) => n + k * 6).concat(M.SOMBRA_ORD.map((_, k) => sb.includes(k) ? n4 + sb.indexOf(k) * 6 : 0)) }; if (V) { V.feito.forEach(i => { for (const t of ['cor', 'nor']) passaCamada(V[t], P[t], i); P.feito.add(i); }); gl.deleteTexture(V.cor); gl.deleteTexture(V.nor); } }
      const falta = []; for (let i = 0; i < P.n; i++) if (!P.feito.has(i)) falta.push(i); if (cl) us.forEach((z, k) => { if (z) for (let i = 0; i < 6; i++) if (!P.feito.has(P.base[k] + i)) falta.push(P.base[k] + i); }); return [P, falta];
    }
    function materiais(id, us) { const [P, falta] = pilhaDe(id, us); if (falta.length) { faz(P, falta.map(i => [P.g[i], i])); falta.forEach(i => P.feito.add(i)); P.mip = false; } if (!P.mip) { mips(P); P.mip = true; } return P; }
    // o cenário trocou alguns materiais (outro plano do multiverso): só as camadas diferentes são refeitas
    eu.outroTema = id => { const P = cacheMat[id]; if (!P) return; listaMat(id).g.forEach((m, i) => { if (JSON.stringify(m) !== JSON.stringify(P.g[i])) { P.g[i] = m; P.feito.delete(i); } }); };
    // um passo da pilha: uma camada por vez, e no fim as versões reduzidas. Devolve se fez alguma coisa
    eu.adianta = (id = eu.tema) => { if (D && D.m && id === eu.tema) clima(); const [P, falta] = pilhaDe(id, D && id === eu.tema ? D.us : null); if (falta.length) { faz(P, [[P.g[falta[0]], falta[0]]]); P.feito.add(falta[0]); P.mip = false; return true; } if (!P.mip) { mips(P); P.mip = true; return true; } return false; };
    const calma = async () => { const f = gl.fenceSync(gl.SYNC_GPU_COMMANDS_COMPLETE, 0); gl.flush(); for (let t = 0; t < 1600; t++) { await new Promise(r => setTimeout(r, 16)); if (gl.clientWaitSync(f, 0, 0) !== gl.TIMEOUT_EXPIRED) break; } gl.deleteSync(f); };
    const arrs = n => { const niv = Math.log2(TT) + 1, arr = () => { const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D_ARRAY, t); gl.texStorage3D(gl.TEXTURE_2D_ARRAY, niv, gl.RGBA8, TT, TT, n); gl.texParameteri(gl.TEXTURE_2D_ARRAY, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR); gl.texParameteri(gl.TEXTURE_2D_ARRAY, gl.TEXTURE_MAG_FILTER, gl.LINEAR); return t; }; return { cor: arr(), nor: arr() }; };
    const mips = P => [P.cor, P.nor].forEach(t => { gl.bindTexture(gl.TEXTURE_2D_ARRAY, t); gl.generateMipmap(gl.TEXTURE_2D_ARRAY); });
    function passaCamada(de, pa, i) { const a = gl.createFramebuffer(), b = gl.createFramebuffer(); gl.disable(gl.SCISSOR_TEST); gl.bindFramebuffer(gl.READ_FRAMEBUFFER, a); gl.framebufferTextureLayer(gl.READ_FRAMEBUFFER, gl.COLOR_ATTACHMENT0, de, 0, i); gl.bindFramebuffer(gl.DRAW_FRAMEBUFFER, b); gl.framebufferTextureLayer(gl.DRAW_FRAMEBUFFER, gl.COLOR_ATTACHMENT0, pa, 0, i); gl.blitFramebuffer(0, 0, TT, TT, 0, 0, TT, TT, gl.COLOR_BUFFER_BIT, gl.NEAREST); gl.deleteFramebuffer(a); gl.deleteFramebuffer(b); }
    function faz({ cor, nor }, l) {
      const tmp = alvo([tex(TT, TT, ext ? gl.RGBA32F : gl.RGBA16F, gl.NEAREST)]), fb = gl.createFramebuffer(); gl.disable(gl.BLEND); gl.disable(gl.SCISSOR_TEST);
      l.forEach(([m, i]) => {
        usa(receita(m.t)); vai(tmp); poe({ uT: [TT, TT], uS: m.s, uC: m.c.flatMap(M.hex), uP: m.p, uB: m.b || 0 }); cheia();
        gl.bindFramebuffer(gl.READ_FRAMEBUFFER, tmp.fb);
        gl.bindFramebuffer(gl.DRAW_FRAMEBUFFER, fb); gl.framebufferTextureLayer(gl.DRAW_FRAMEBUFFER, gl.COLOR_ATTACHMENT0, cor, 0, i); gl.drawBuffers([gl.COLOR_ATTACHMENT0]);
        usa('copia'); poe({ uX: tmp.ts[0] }); gl.viewport(0, 0, TT, TT); cheia();
        gl.framebufferTextureLayer(gl.DRAW_FRAMEBUFFER, gl.COLOR_ATTACHMENT0, nor, 0, i);
        usa('normalTex'); poe({ uX: tmp.ts[0], uF: m.f ? m.f * 1.9 : m.t === 11 ? 9 : m.t === 0 ? 1.3 : m.t === 7 ? 2.1 : 1.9 }); cheia();
      });
      solta(tmp); gl.deleteFramebuffer(fb);
    }
    const pilha = lista => { const P = arrs(lista.length); faz(P, lista.map((m, i) => [m, i])); mips(P); return P; };
    /* para o terreno especial que traz chão próprio (js/cidade-mar.js): a pilha dele, uma camada por vez, sem segurar a tela; e a do cenário, já pronta */
    eu.oficina = { matDe: id => cacheMat[id], async pilha(lista) { const l = lista.map(m => progs[receita(m.t)]); if (kp) while (!l.every(q => q.u || gl.getProgramParameter(q.p, kp.COMPLETION_STATUS_KHR))) await new Promise(r => setTimeout(r, 30)); const P = arrs(lista.length); for (let i = 0; i < lista.length; i++) { faz(P, [[lista[i], i]]); await calma(); } mips(P); return P; } };
    prog('copia', VS_TELA, CAB + 'uniform sampler2D uX; out vec4 o; void main(){ o=texelFetch(uX,ivec2(gl_FragCoord.xy),0); o.a=floor(o.a)/4095.; }');
    // materiais a mais (js/materiais-gl.js): só gastam quando o mapa os usa
    const mat = eu.mat = M.MatMotor(eu, gl, { prog, progs, usa, poe, vai, tex, alvo, solta, faz, arrs, mips, passaCamada, receita, cheia });
    const casas = eu.casas = M.CasasGL(eu, gl, { prog, usa, poe, vai, tex, alvo, solta, cheia }); let jC = null; // casas de js/casas.js, desenhadas da malha em vez da folha
    mat.pele = () => { if (!D) return; const r = { x0: 0, y0: 0, x1: D.lx, y1: D.ay }; if (D.m.pele) eu.mexidos.push(r); if (eu.ouve) eu.ouve(r); }; // a folha guardada do modo leve também refaz
    // miniatura de um material, para os botões de terreno
    eu.amostra = (id, k, n, cl) => { const so = cl && M.CLIMAS[cl].mat[k], m = so ? pilha([{ ...so, s: 900 + k * 17 }]) : materiais(id, D && eu.tema === id ? D.us : null), a = alvo([tex(n, n, gl.RGBA8)]); usa('amostra'); vai(a); gl.disable(gl.BLEND); poe({ uC: m.cor, uN: m.nor, uK: so ? 0 : k, uT: n }); cheia(); if (so) { gl.deleteTexture(m.cor); gl.deleteTexture(m.nor); } const d = new Uint8ClampedArray(n * n * 4); gl.readPixels(0, 0, n, n, gl.RGBA, gl.UNSIGNED_BYTE, d); solta(a); const c = document.createElement('canvas'); c.width = c.height = n; c.getContext('2d').putImageData(new ImageData(d, n, n), 0, 0); return c.toDataURL(); };
    prog('amostra', VS_TELA, CAB + 'uniform sampler2DArray uC,uN; uniform int uK; uniform float uT; out vec4 o; void main(){ vec2 u=gl_FragCoord.xy/uT*.42+.2; vec4 c=texture(uC,vec3(u,uK)),n=texture(uN,vec3(u,uK)); vec2 q=n.xy*2.-1.; float l=.86-dot(q,vec2(.6,.7))*.7; o=vec4(pow(c.rgb,vec3(.86))*l*mix(.7,1.,n.z)*1.12,1.); }');

    // ---------- peças
    const pacotes = {};
    async function abreImg(u) { const i = new Image(); i.src = u; await i.decode(); return i; }
    function texImg(img, mip) { const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL, gl.NONE); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, gl.RGBA, gl.UNSIGNED_BYTE, img); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR); gl.generateMipmap(gl.TEXTURE_2D); return t; }
    // a folha de cor em miniatura, 16 pontos por quadrado: basta para tirar o contorno das casas e viaja leve até o trabalhador (M.molde)
    const miudo = async (c, k) => ({ k, i: await createImageBitmap(c, { resizeWidth: Math.round(c.width * k), resizeHeight: Math.round(c.height * k), resizeQuality: 'medium' }) });
    // folha que chega no meio do voo: aberta fora da página e subida em faixas, com folga no meio. De uma vez só, parava a tela por meio segundo ou mais
    const texAos = async bm => { const l = bm.width, a = bm.height, t = gl.createTexture(), liga = () => { gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, t); }; liga(); gl.texStorage2D(gl.TEXTURE_2D, Math.floor(Math.log2(Math.max(l, a))) + 1, gl.RGBA8, l, a);
      for (let y = 0; y < a; y += 256) { const h = Math.min(256, a - y); liga(); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL, gl.NONE); gl.pixelStorei(gl.UNPACK_SKIP_ROWS, y); gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, y, l, h, gl.RGBA, gl.UNSIGNED_BYTE, bm); gl.pixelStorei(gl.UNPACK_SKIP_ROWS, 0); await umQuadro(); }
      liga(); for (const [k, v] of [[gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR]]) gl.texParameteri(gl.TEXTURE_2D, k, v); gl.generateMipmap(gl.TEXTURE_2D); return t; };
    const umQuadro = () => document.hidden ? M.folga() : new Promise(requestAnimationFrame); const abreFora = async u => createImageBitmap(await (await fetch(u)).blob(), { premultiplyAlpha: 'none', colorSpaceConversion: 'none' });
    eu.carregaPecas = async (id, pac, aos) => {
      if (pacotes[id]) return pacotes[id]; let c, r, b, T = null, bm = null;
      if (aos) try { bm = await Promise.all([pac.cor, pac.relevo, pac.brilho].map(abreFora)); T = []; for (const q of bm) T.push(await texAos(q)); [c, r, b] = [pac.cor, pac.relevo, pac.brilho].map(u => { const i = new Image(); i.src = u; return i; }); } catch (e) { console.warn(e); T = null; }
      if (!T) [c, r, b] = await Promise.all([pac.cor, pac.relevo, pac.brilho].map(abreImg)); const c_ = T ? bm[0] : c, b_ = T ? bm[2] : b;
      const P = { l: pac.larg, a: pac.alt, d: pac.densidade, cor: T ? T[0] : texImg(c), rel: T ? T[1] : texImg(r), bri: T ? T[2] : texImg(b), img: { c, r, b }, fino: pac.leve ? { k: 16 / pac.densidade, i: await createImageBitmap(c) } : await miudo(c_, 16 / pac.densidade), leve: !!pac.leve, por: {}, fam: {}, lista: pac.pecas };
      // cor média do que brilha, para a luz que a peça joga em volta
      const e = 8, cv = document.createElement('canvas'); cv.width = Math.ceil(P.l / e); cv.height = Math.ceil(P.a / e); const x = cv.getContext('2d', { willReadFrequently: true }); x.drawImage(c_, 0, 0, cv.width, cv.height); const dc = x.getImageData(0, 0, cv.width, cv.height).data; x.globalCompositeOperation = 'copy'; x.drawImage(b_, 0, 0, cv.width, cv.height); const db = x.getImageData(0, 0, cv.width, cv.height).data; if (bm) bm.forEach(q => q.close());
      for (const q of pac.pecas) {
        P.por[q.id] = q; (P.fam[q.familia] = P.fam[q.familia] || []).push(q); q.lx = q.w / P.d; q.ly = q.h / P.d;
        if (q.luz) { let R = 0, G = 0, B = 0, S = 0, X = 0, Y = 0; for (let j = q.y / e | 0; j < (q.y + q.h) / e; j++) for (let i = q.x / e | 0; i < (q.x + q.w) / e; i++) { const k = (j * cv.width + i) * 4, w = db[k] / 255 * dc[k + 3] / 255; if (w < .04) continue; R += w * Math.pow(dc[k] / 255, 1.8); G += w * Math.pow(dc[k + 1] / 255, 1.8); B += w * Math.pow(dc[k + 2] / 255, 1.8); S += w; X += w * i; Y += w * j; }
          if (S > 0) { const mx = Math.max(R, G, B) / S || 1; q.emite = { c: [R / S / mx, G / S / mx, B / S / mx], x: (X / S * e - q.x) / P.d - q.lx / 2, y: (Y / S * e - q.y) / P.d - q.ly / 2, f: Math.min(1.6, .55 + S * e * e / P.d / P.d * 1.2) }; } }
      }
      if (eu.nivel) await calma(); return pacotes[id] = P;
    };
    /* Primeira abertura (T-074): pecas/<cenario>.leve.js traz a lista e as folhas em miniatura, e o mapa já nasce igual. Quando a folha de verdade chega, ela entra
       no mesmo pacote, por baixo de quem está desenhando. Uma textura por vez, com folga no meio, para não travar o quadro. */
    eu.afinaPecas = async (id, pac) => {
      const P = pacotes[id]; if (!P || !P.leve) return P; const im = []; for (const u of [pac.cor, pac.relevo, pac.brilho]) im.push(await abreImg(u)); const T = []; for (const i of im) { T.push(texImg(i)); await calma(); }
      const [c, r, b] = im, fino = await miudo(c, 16 / pac.densidade), velhas = [P.cor, P.rel, P.bri]; Object.assign(P, { cor: T[0], rel: T[1], bri: T[2], img: { c, r, b }, fino, leve: false }); for (const q of P.lista) q.minis = null; velhas.forEach(t => gl.deleteTexture(t)); eu.sujaPecas(); return P;
    };
    /* Folhas extras de um cenário (domínios sombrios, terrenos especiais, prédios das cidades grandes), coladas por baixo da primeira: quem desenha continua vendo uma folha só.
       Vira um pacote novo, para o trabalhador recebê-lo inteiro. Se a placa não aguenta a altura, sai o terreno usado há mais tempo; se ainda assim não cabe, ficam as peças comuns.
       ter: o terreno dono da folha (js/terrenos.js); sem ele, é a dos domínios sombrios */
    eu.somaPecas = async (id, pac, ter = '') => {
      const V = pacotes[id], nome = ter || 'sombrios'; if (!V || pac.densidade !== V.d || pac.larg > V.l) return V; const de = V.partes || [{ nome: '', img: V.img, fino: V.fino.i, a: V.a, lista: V.lista }]; if (de.some(p => p.nome === nome)) return V;
      let fica = de; const cabe = () => fica.reduce((s, p) => s + p.a, 0) + pac.alt <= gl.getParameter(gl.MAX_TEXTURE_SIZE); while (!cabe()) { const v = fica.filter(p => p.ter).sort((a, b) => a.uso - b.uso)[0]; if (!v) return V; fica = fica.filter(p => p !== v); }
      await eu.carregaPecas(id + '+', pac, true); await umQuadro(); const S = pacotes[id + '+']; delete pacotes[id + '+']; const partes = [...fica, { nome, ter, img: S.img, fino: S.fino.i, a: S.a, lista: S.lista, uso: performance.now() }]; for (const q of S.lista) { q.img = S.img; q.som = !ter; if (ter) q.ter = ter; q.y0 = 0; }
      const N = await remonta(id, V, S, de, partes); await umQuadro(); return N; // quem espera por ela manda o pacote ao trabalhador, e isso já ocupa um quadro
    };
    // tira as folhas destes terrenos: a placa recebe de volta o que elas ocupavam, e quem ficou só muda de altura
    eu.tiraPecas = async (id, ters) => { const V = pacotes[id]; if (!V || !V.partes) return V; const partes = V.partes.filter(p => !p.ter || !ters.includes(p.ter)); return partes.length === V.partes.length ? V : remonta(id, V, null, V.partes, partes); };
    async function remonta(id, V, S, de, partes) {
      const k = V.fino.k, N = { ...V, a: partes.reduce((s, p) => s + p.a, 0), soma: partes.some(p => p.nome === 'sombrios'), partes, por: {}, fam: {}, lista: partes.flatMap(p => p.lista) };
      const cola = (c, meia) => { const w = meia ? V.l >> 1 : V.l, h = meia ? N.a >> 1 : N.a, t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL, gl.NONE); gl.texStorage2D(gl.TEXTURE_2D, Math.floor(Math.log2(Math.max(w, h))) + 1, gl.RGBA8, w, h); /* o que já está na placa é copiado dentro dela: subir a folha inteira de novo parava o voo por um ou dois segundos */ const qual = { c: 'cor', r: 'rel', b: 'bri' }[c], fb = gl.createFramebuffer(), ondeV = new Map(); { let u = 0; for (const p of de) { ondeV.set(p, u); u += p.a; } } gl.bindFramebuffer(gl.READ_FRAMEBUFFER, fb); let y = 0; for (const p of partes) { const velho = ondeV.has(p), y0 = velho ? ondeV.get(p) : 0; gl.framebufferTexture2D(gl.READ_FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, (velho ? V : S)[qual], 0); if (gl.checkFramebufferStatus(gl.READ_FRAMEBUFFER) === gl.FRAMEBUFFER_COMPLETE) gl.copyTexSubImage2D(gl.TEXTURE_2D, 0, 0, meia ? y >> 1 : y, 0, meia ? y0 >> 1 : y0, velho ? w : meia ? S.l >> 1 : S.l, meia ? p.a >> 1 : p.a); else gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, meia ? y >> 1 : y, gl.RGBA, gl.UNSIGNED_BYTE, p.img[c]); y += p.a; } gl.bindFramebuffer(gl.READ_FRAMEBUFFER, null); gl.deleteFramebuffer(fb); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR); gl.generateMipmap(gl.TEXTURE_2D); return t; };
      N.cor = cola('c'); N.rel = cola('r'); N.bri = cola('b', true); for (const P of S ? [V, S] : [V]) for (const k of ['cor', 'rel', 'bri']) gl.deleteTexture(P[k]);
      const f = new OffscreenCanvas(V.fino.i.width, Math.round(N.a * k)), g = f.getContext('2d'); let y = 0; for (const p of partes) { g.drawImage(p.fino, 0, y * k); if (p.nome) for (const q of p.lista) { q.y += y - q.y0; q.y0 = y; } y += p.a; for (const q of p.lista) { N.por[q.id] = q; (N.fam[q.familia] = N.fam[q.familia] || []).push(q); } } N.fino = { k, i: await createImageBitmap(f) };
      pacotes[id] = N; if (eu.sujaPecas) eu.sujaPecas(); return N;
    }
    // a folha deste terreno está na placa? Conta como uso, para ela não ser a próxima a sair
    eu.temFolha = (id, ter) => { const p = pacotes[id] && pacotes[id].partes && pacotes[id].partes.find(p => p.ter === ter); if (p) p.uso = performance.now(); return !!p; };
    eu.pecas = () => pacotes[eu.tema] || null;

    // ---------- rede
    let R = null;
    (function () {
      if (!M.PESOS_EROSAO) return;
      const bin = atob(M.PESOS_EROSAO.b), u8 = new Uint8Array(bin.length); for (let i = 0; i < bin.length; i++) u8[i] = bin.charCodeAt(i);
      const q = new Int16Array(u8.buffer), P = []; let o = 0; for (const [l, c, e] of M.PESOS_EROSAO.f) { const a = new Float32Array(l * c); for (let i = 0; i < a.length; i++) a[i] = q[o++] * e; P.push({ a, l, c }); }
      const n = (P.length - 2) / 2, ubos = [];
      for (let k = 0; k < n; k++) { // W[v*ci+e][s] vira mat4 por vizinho e grupos de 4
        const W = P[2 * k], b = P[2 * k + 1], ci = k ? 16 : 4, D = new Float32Array(144 * 16 + 16);
        for (let v = 0; v < 9; v++) for (let e = 0; e < ci; e++) for (let s = 0; s < 16; s++) D[(v * 16 + (e >> 2) * 4 + (s >> 2)) * 16 + (e & 3) * 4 + (s & 3)] = W.a[(v * ci + e) * 16 + s];
        D.set(b.a, 144 * 16); const u = gl.createBuffer(); gl.bindBuffer(gl.UNIFORM_BUFFER, u); gl.bufferData(gl.UNIFORM_BUFFER, D, gl.STATIC_DRAW); ubos.push(u);
      }
      R = { ubos, dil: M.PESOS_EROSAO.d, W: P[P.length - 2].a, b: P[P.length - 1].a[0] };
    })();
    eu.temRede = !!R; eu.leSom = () => { const v = new Uint8Array(D.som.l * D.som.a * 4); gl.bindFramebuffer(gl.FRAMEBUFFER, D.som.fb); gl.readPixels(0, 0, D.som.l, D.som.a, gl.RGBA, gl.UNSIGNED_BYTE, v); return v; };
    // para o teste: a entrada e a saída da rede, como saíram da placa
    eu.confereRede = () => [D.ent, D.e].map(q => { const v = new Float32Array(q.l * q.a * 4); gl.bindFramebuffer(gl.FRAMEBUFFER, q.fb); gl.readPixels(0, 0, q.l, q.a, gl.RGBA, gl.FLOAT, v); return Array.from(v); });

    // ---------- dados do mapa
    let D = null; const ESC = 2; terr = () => D && D.m && D.m.terrenos && D.m.terrenos.length ? D.m.terrenos : null;
    // o andar de baixo entra como foto, feita na troca: na placa fica pintado um andar só. eu.deBaixo(m) diz qual é
    let B = null, fundos = 0; const nada = tex(1, 1, gl.RGBA8), vao = () => ({ uVao: D.m.z > 0 ? 1 : 0, uBaixo: B ? B.t : nada, uBx: B ? [B.x - D.m.ox, B.y - D.m.oy, B.l, B.a] : [0, 0, 0, 0] });
    const baixo = m => { const b = m.z > 0 && fundos < 3 && eu.deBaixo && eu.deBaixo(m); let n = null; if (b) { fundos++; try { if (!D || D.m !== b || (D.cru && D.cru.length)) eu.mapa(b, false, true); const f = b.z > 0 && b.cj && b.cj.janela ? 22 : 0, z = Math.min(24, 2048 / (Math.max(b.larg, b.alt) + 2 * f)), l = Math.round((b.larg + 2 * f) * z), a = Math.round((b.alt + 2 * f) * z), al = alvo([tex(l, a, gl.RGBA8)]), fz = eu.fantasma; eu.fantasma = null; eu.sujaPecas(); eu.quadro({ x: -f, y: -f, z, l, a }, { hora: b.luz.hora, nevoa: 0, chuva: 0, grade: 0 }, al); eu.fantasma = fz; gl.deleteFramebuffer(al.fb); n = { t: al.ts[0], x: b.ox - f, y: b.oy - f, l: b.larg + 2 * f, a: b.alt + 2 * f }; } finally { fundos--; } } if (B) gl.deleteTexture(B.t.t); B = n; };
    // para a vista inclinada saber o que mudou: mapa novo, peças mexidas e pedaços de chão repintados
    eu.vez = { mapa: 0, pecas: 0, desliza: false }; eu.mexidos = [];
    // nivel: 0 = placa boa, 1 = placa simples, 2 = sem placa. Muda quanto se faz por quadro, nunca o resultado final
    eu.nivel = 0;
    const CRUS = ['h', 'a', 'b', 'k'], FEITOS = [['e', 1], ['alt', ESC], ['nor', ESC], ['som', ESC]], QD = 16, LM = 1 << 18, larga = c => { CRUS.forEach(k => c[k] && gl.deleteTexture(c[k].t)); FEITOS.forEach(([k]) => solta(c[k])); };
    const feitos = (l, a) => { const c = { e: alvo([tex(l, a, gl.R16F)]), alt: alvo([tex(l * ESC, a * ESC, ALTA, gl.NEAREST)]), nor: alvo([tex(l * ESC, a * ESC, gl.RGBA16F)]), som: alvo([tex(l * ESC, a * ESC, gl.R8)]) };
      // a sombra longa precisa ler a altura com filtro
      gl.bindTexture(gl.TEXTURE_2D, c.alt.ts[0].t); if (gl.getExtension('OES_texture_float_linear') || ALTA === gl.R16F) { gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR); } return c; };
    const crus = (l, a, k) => ({ h: tex(l, a, gl.R32F, gl.NEAREST), a: tex(l, a, gl.RGBA8), b: tex(l, a, gl.RGBA8), k: tex(k ? l : 1, k ? a : 1, gl.RG8) });
    // quanto cada quadra já está pronta, para a bruma
    const pontos = (m, v) => { const nx = Math.ceil(m.larg / QD), ny = Math.ceil(m.alt / QD); return { nx, ny, quer: new Float32Array(nx * ny).fill(v), v: new Float32Array(nx * ny).fill(v), t: tex(nx, ny, gl.R8), muda: true }; };
    let fL = null, fG = null; const copia = (de, pa, x, y, w, h, dx, dy) => { fL = fL || gl.createFramebuffer(); fG = fG || gl.createFramebuffer(); gl.bindFramebuffer(gl.READ_FRAMEBUFFER, fL); gl.framebufferTexture2D(gl.READ_FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, de.t, 0); gl.bindFramebuffer(gl.DRAW_FRAMEBUFFER, fG); gl.framebufferTexture2D(gl.DRAW_FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, pa.t, 0); gl.blitFramebuffer(x + dx, y + dy, x + dx + w, y + dy + h, x, y, x + w, y + h, gl.COLOR_BUFFER_BIT, gl.NEAREST); };
    /* No mundo a área anda de quadra em quadra. O que já estava pronto só muda de lugar; a faixa nova entra na fila e chega por fases:
       primeiro um relevo simples, na hora, e depois a versão final, quadra por quadra, das mais perto do foco para as mais longe. */
    function anda(m) {
      const V = D; if (!V || !ext || !V.m.masc || !m.masc || V.l !== m.l || V.a_ !== m.a) return false; if (V.sujo) relevo(eu.L || eu.luz(M.TEMAS[eu.tema], 12, false)); const Q = M.POR_Q, L = m.larg, A = m.alt, dx = m.ox - V.m.ox - Math.round((m.ox - V.m.ox) / LM) * LM, dy = m.oy - V.m.oy; if (dx % QD || dy % QD || Math.abs(dx) > L - 40 || Math.abs(dy) > A - 40) return false;
      const x0 = Math.max(0, -dx), y0 = Math.max(0, -dy), x1 = Math.min(L, L - dx), y1 = Math.min(A, A - dy), B = 6, f0 = dx < 0 ? x0 + B : 0, g0 = dy < 0 ? y0 + B : 0, f1 = dx > 0 ? x1 - B : L, g1 = dy > 0 ? y1 - B : A;
      const N = V.vago || { ...crus(m.l, m.a, true), ...feitos(m.l, m.a) }; gl.disable(gl.SCISSOR_TEST); for (const k of CRUS) copia(V[k], N[k], x0 * Q, y0 * Q, (x1 - x0) * Q, (y1 - y0) * Q, dx * Q, dy * Q); for (const [k, e] of FEITOS) copia(V[k].ts[0], N[k].ts[0], f0 * Q * e, g0 * Q * e, (f1 - f0) * Q * e, (g1 - g0) * Q * e, dx * Q * e, dy * Q * e);
      const velho = {}; CRUS.forEach(k => { velho[k] = V[k]; }); FEITOS.forEach(([k]) => { velho[k] = V[k]; }); if (eu.leve || eu.nivel) { larga(velho); V.vago = null; } else V.vago = velho; Object.assign(D, N, { m });
      const sobra = (a, b, c, d) => [{ x0: 0, y0: 0, x1: L, y1: b }, { x0: 0, y0: d, x1: L, y1: A }, { x0: 0, y0: b, x1: a, y1: d }, { x0: c, y0: b, x1: L, y1: d }].filter(r => r.x1 > r.x0 && r.y1 > r.y0), am = r => ({ x0: r.x0 * Q, y0: r.y0 * Q, x1: r.x1 * Q, y1: r.y1 * Q });
      sobra(x0, y0, x1, y1).forEach(r => { sobe(am(r)); mascara(am(r)); }); D.falta = sobra(f0, g0, f1, g1);
      const P = D.pr, qx = dx / QD, qy = dy / QD, nv = new Float32Array(P.nx * P.ny), nq = nv.slice(), pend = new Set((D.fila || []).map(c => (c[1] - qy) * P.nx + c[0] - qx)); D.fila = [];
      for (let j = 0; j < P.ny; j++) for (let i = 0; i < P.nx; i++) { const k = j * P.nx + i, a = i + qx, b = j + qy, tem = a >= 0 && b >= 0 && a < P.nx && b < P.ny; if (tem) { nv[k] = P.v[b * P.nx + a]; nq[k] = P.quer[b * P.nx + a]; } const X = i * QD, Y = j * QD; if (!tem || (a >= 0 && b >= 0 && pend.has(k)) || D.falta.some(r => r.x0 < X + QD && r.x1 > X && r.y0 < Y + QD && r.y1 > Y)) { D.fila.push([i, j]); if (!tem) nv[k] = nq[k] = 0; } }
      P.v = nv; P.quer = nq; P.muda = true; D.passo = null; D.c && gl.deleteTexture(D.c.t); D.sb && gl.deleteTexture(D.sb.t); D.c = D.sb = null; D.fase = 0; if (eu.nivel) D.cru = (D.cru || []).map(p => ({ ...p, x0: Math.max(0, p.x0 - dx), x1: Math.min(L, p.x1 - dx), y0: Math.max(0, p.y0 - dy), y1: Math.min(A, p.y1 - dy) })).filter(p => p.x1 > p.x0 && p.y1 > p.y0).concat(pica(D.falta, false)); eu.vez.desliza = !eu.mexidos.length; eu.mexidos = []; eu.vez.mapa++; eu.sujaPecas(); return true;
    }
    const mascara = r => { const k = D.m.masc; gl.bindTexture(gl.TEXTURE_2D, D.k.t); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 1); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); gl.pixelStorei(gl.UNPACK_ROW_LENGTH, D.lx); gl.pixelStorei(gl.UNPACK_SKIP_PIXELS, r.x0); gl.pixelStorei(gl.UNPACK_SKIP_ROWS, r.y0); gl.texSubImage2D(gl.TEXTURE_2D, 0, r.x0, r.y0, r.x1 - r.x0, r.y1 - r.y0, gl.RG, gl.UNSIGNED_BYTE, k); gl.pixelStorei(gl.UNPACK_ROW_LENGTH, 0); gl.pixelStorei(gl.UNPACK_SKIP_PIXELS, 0); gl.pixelStorei(gl.UNPACK_SKIP_ROWS, 0); };
    /* Um passo da fila. foco: em quadrados. Devolve [fase, retângulos] do que ficou diferente, ou nada.
       pronta(l) avisa que quem desenha já mostrou as quadras; só então a bruma sai de cima. */
    /* Computador simples: o rascunho do relevo e a sombra comprida saem em pedaços, para nenhum pedido segurar a tela.
       A área pedida (em quadrados; nada = o mapa todo) vai primeiro. Devolve o pedaço que acabou de fazer, ou nada se já está tudo pronto ali. */
    const pica = (l, A) => l.flatMap(r => { const o = []; for (let y = r.y0; y < r.y1; y += 32) for (let x = r.x0; x < r.x1; x += 32) o.push({ x0: x, y0: y, x1: Math.min(r.x1, x + 32), y1: Math.min(r.y1, y + 32), A, B: false }); return o; });
    eu.prepara = (r, foco) => {
      if (!D || !D.cru || !D.cru.length) return null; const toca = (p, g) => !r || (p.x0 < r.x1 + g && p.x1 > r.x0 - g && p.y0 < r.y1 + g && p.y1 > r.y0 - g), d = p => Math.hypot((p.x0 + p.x1) / 2 - foco.x, (p.y0 + p.y1) / 2 - foco.y), Q = M.POR_Q, am = p => ({ x0: p.x0 * Q, y0: p.y0 * Q, x1: p.x1 * Q, y1: p.y1 * Q }), acha = f => D.cru.filter(f).sort((a, b) => d(a) - d(b))[0]; clima(); eu.L = eu.L || eu.luz(M.TEMAS[eu.tema], 12, false);
      let p = acha(p => !p.A && toca(p, 13)); if (p) { esculpe(am(p), false, [30, 26, 0]); p.A = true; return p; }
      p = acha(p => !p.B && toca(p, 0)); if (p) { longa(am(p), 0); D.cru = D.cru.filter(q => q !== p); return { ...p, B: true }; } return null;
    };
    const quadraDe = ([i, j]) => ({ x0: Math.max(0, i * QD - 1), y0: Math.max(0, j * QD - 1), x1: Math.min(D.m.larg, i * QD + QD + 1), y1: Math.min(D.m.alt, j * QD + QD + 1) }), marca = (l, v) => l.forEach(([i, j]) => { D.pr.quer[j * D.pr.nx + i] = v; });
    // sem placa, a rede roda nos trabalhadores (js/erosao.js): aqui só se pede, espera e cola o que chegou
    const noProc = eu.noProc = () => eu.nivel > 1 && R && eu.rede && M.Erosao && M.Erosao.viva();
    function doProc() {
      const X = M.Erosao, m = D.m, Q = M.POR_Q, sem = m.semNum % 9973, uO = [m.ox * Q, m.oy * Q], nome = c => `${eu.tema}|${sem}|${m.ox + c[0] * QD}|${m.oy + c[1] * QD}`, so = c => ({ x0: c[0] * QD * Q, y0: c[1] * QD * Q, x1: Math.min(D.l, (c[0] + 1) * QD * Q), y1: Math.min(D.a_, (c[1] + 1) * QD * Q) });
      if (D.passo && D.passo.v !== D.mexe) D.passo = null;
      for (const c of D.fila) { if (!X.vaga()) break; const k = nome(c); if (!X.tem(k) && !X.corre(k)) X.pede(k, m, so(c), uO, sem); }
      if (!D.passo) {
        let l = null; for (const c of D.fila) if (X.tem(nome(c))) { const [i, j] = c; l = D.fila.filter(q => q[0] >> 1 === i >> 1 && q[1] >> 1 === j >> 1 && X.tem(nome(q))); break; } if (!l) return [3, [], null];
        l = l.map(c => ({ c, r: so(c), e: X.pega(nome(c), m, so(c)) })).filter(o => o.e); if (!l.length) return [3, [], null];
        D.passo = { l: l.map(o => o.c), v: D.mexe, g: (function* () { gl.disable(gl.BLEND); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, D.e.ts[0].t); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 1); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); for (const { r, e } of l) gl.texSubImage2D(gl.TEXTURE_2D, 0, r.x0, r.y0, r.x1 - r.x0, r.y1 - r.y0, gl.RED, gl.FLOAT, e); const r = M.junta(l.map(o => o.r)); alturas(r, 3, 28); yield; longa(r); })() };
      }
      const P = D.passo, fim = P.g.next().done; if (!fim) return [2, [], null]; D.passo = null; D.fila = D.fila.filter(c => !P.l.some(q => q[0] === c[0] && q[1] === c[1])); return [1, P.l.map(quadraDe), P.l];
    }
    eu.obra = (foco, n, aos) => {
      if (!D || !D.fila.length) return null; clima(); const Q = M.POR_Q, am = r => ({ x0: r.x0 * Q, y0: r.y0 * Q, x1: r.x1 * Q, y1: r.y1 * Q }); eu.L = eu.L || eu.luz(M.TEMAS[eu.tema], 12, false);
      if (!D.fase && eu.nivel) { const p = eu.prepara(null, foco); if (p && !eu.guiado) return [0, [], null]; while (eu.prepara(null, foco)); D.fase = 1; marca(D.fila.filter(([i, j]) => D.pr.quer[j * D.pr.nx + i] < .5), .5); if (eu.guiado) return [0, D.falta]; }
      if (!D.fase) { D.fase = 1; D.falta.forEach(r => esculpe(am(r), false)); longa(M.junta(D.falta.map(am))); marca(D.fila.filter(([i, j]) => D.pr.quer[j * D.pr.nx + i] < .5), .5); return [0, D.falta]; }
      const d = c => Math.hypot(c[0] * QD + 8 - foco.x, c[1] * QD + 8 - foco.y); D.fila.sort((a, b) => d(a) - d(b)); const usaRede = R && eu.rede, alta = c => usaRede && !!ondeSobe(am(quadraDe(c)), 26);
      // as quadras planas já nasceram prontas no rascunho: na vista de cima saem todas de uma vez
      if (!eu.guiado && !D.passo && D.plana !== D.vH + '|' + usaRede) { D.plana = D.vH + '|' + usaRede; const l = D.fila.filter(c => !alta(c)); if (l.length) { D.fila = D.fila.filter(c => !l.includes(c)); return [1, l.map(quadraDe), l]; } }
      if (aos && noProc()) return doProc();
      if (aos) { let P = D.passo; if (!P || P.v !== D.mexe) { const [i0, j0] = P ? P.l[0] : D.fila[0], g = eu.nivel > 1 ? 0 : 1, l = P ? P.l : D.fila.filter(c => c[0] >> g === i0 >> g && c[1] >> g === j0 >> g); /* sem placa, uma quadra por vez: passos mais curtos */ P = D.passo = { l, v: D.mexe, g: (function* () { const r = M.junta(l.map(c => am(quadraDe(c)))); yield* esculpeP(r, true); yield; longa(r); })() }; } if (!P.g.next().done) return [2, [], null]; D.passo = null; D.fila = D.fila.filter(c => !P.l.some(q => q[0] === c[0] && q[1] === c[1])); return [1, P.l.map(quadraDe), P.l]; }
      const l = D.fila.splice(0, n || 1), rs = l.filter(alta).map(c => am(quadraDe(c))); if (rs.length) { rs.forEach(r => esculpe(r, true)); longa(M.junta(rs)); } return [1, l.map(quadraDe), l];
    };
    eu.obras = () => !!D && (D.fila.length > 0 || D.pr.v.some((v, k) => v !== D.pr.quer[k])); eu.brumaMedia = () => D.pr.v.reduce((a, b) => a + b, 0) / D.pr.v.length;
    eu.pendente = (x0, y0, x1, y1) => !!D && D.fila.some(([i, j]) => i * QD < x1 && i * QD + QD > x0 && j * QD < y1 && j * QD + QD > y0);
    eu.cruas = () => !!D && !!D.cru && D.cru.length > 0;
    eu.fila = () => D ? D.fila.length : 0; eu.pronta = l => l ? marca(l, 1) : D.pr.quer.fill(1); eu.termina = () => { if (D) mat.ja(() => { sujaP = sujaP || mat.falta; instancias(); if (D.m.pele && mat.chao(D.m)) mat.pele(); }); let o; while ((o = eu.obra({ x: 0, y: 0 }, 99))) if (o[2]) eu.pronta(o[2]); };
    // a bruma sai aos poucos; devolve verdadeiro enquanto houver o que fazer
    let tb = 0; eu.assenta = calmo => { if (!D) return false; const P = D.pr, t = performance.now(), dt = Math.min(80, t - tb) / 420; tb = t; let vivo = D.fila.length > 0; for (let k = 0; k < P.v.length; k++) if (P.v[k] !== P.quer[k]) { P.v[k] = calmo ? P.quer[k] : P.v[k] < P.quer[k] ? Math.min(P.quer[k], P.v[k] + dt) : P.quer[k]; P.muda = vivo = true; } if (P.muda) { P.muda = false; gl.bindTexture(gl.TEXTURE_2D, P.t.t); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 1); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, 0, P.nx, P.ny, gl.RED, gl.UNSIGNED_BYTE, Uint8Array.from(P.v, v => v * 255)); } return vivo; };
    eu.bruma = op => ({ uMad: D.pr.t, uBru: [D.pr.nx * QD, D.pr.ny * QD, op.mundo && !op.nitido ? 1 : 0, op.beira || 0] });
    // inteiro: quem chama quer o relevo final já no primeiro desenho
    eu.mapa = (m, desliza, inteiro) => {
      if (desliza && anda(m)) return; baixo(m); eu.vez.desliza = false; eu.vez.mapa++;
      if (D) { larga(D); if (D.vago) larga(D.vago); [D.c, D.sb, D.pr.t].filter(Boolean).forEach(t => gl.deleteTexture(t.t)); [D.ent, D.r0, D.r1].forEach(solta); [D.r0, D.r1].forEach(r => r.um.forEach(q => gl.deleteFramebuffer(q.fb))); }
      const l = m.l, a = m.a; D = { m, l, a_: a, lx: l, ay: a, fila: [], falta: [], fase: 1, pr: pontos(m, 1), ...crus(l, a, !!m.masc), ...feitos(l, a) };
      // máscara: vermelho = já aberto, verde = lugar fechado (luz de dentro)
      const k = m.masc; gl.bindTexture(gl.TEXTURE_2D, D.k.t); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 1); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, 0, k ? l : 1, k ? a : 1, gl.RG, gl.UNSIGNED_BYTE, k || new Uint8Array([255, m.tipo === 'dentro' ? 255 : 0]));
      const f = gl.RGBA16F, quatro = () => { const r = alvo([0, 1, 2, 3].map(() => tex(l, a, f, gl.NEAREST))); r.um = r.ts.map(t => alvo([t])); return r; }; // um: a mesma imagem, sozinha no alvo
      D.ent = alvo([tex(l, a, f, gl.NEAREST)]); D.r0 = quatro(); D.r1 = quatro();
      eu.suja(null); eu.sujaPecas(); eu.mexidos = [];
      // computador simples: o mapa novo também chega por fases, primeiro o relevo de rascunho
      if (eu.nivel && !inteiro) { sobe(D.sujo); D.sujo = null; D.falta = [{ x0: 0, y0: 0, x1: m.larg, y1: m.alt }]; D.fase = 0; D.cru = pica(D.falta, false); D.luzSuja = false; gl.disable(gl.SCISSOR_TEST); for (const [t, c] of [[D.nor, [0, 0, 0, 1]], [D.som, [1, 1, 1, 1]], [D.alt, [0, 0, 0, 0]]]) { vai(t); gl.clearColor(...c); gl.clear(gl.COLOR_BUFFER_BIT); } for (let j = 0; j < D.pr.ny; j++) for (let i = 0; i < D.pr.nx; i++) D.fila.push([i, j]); }
    };
    // ambiente do mapa: sobe de novo sempre que o mapa troca a lista
    function clima() {
      const m = D.m; if (D.c && D.deC === m.clima && D.deS === m.sombra) return; if (D.c) gl.deleteTexture(D.c.t); if (D.sb) gl.deleteTexture(D.sb.t); const c = m.clima, l = c ? m.larg * M.POR_C : 1, a = c ? m.alt * M.POR_C : 1; D.c = tex(l, a, gl.RGBA8); D.deC = c; D.us = M.climasUsados(m); const b = D.deS = m.sombra, bl = b ? m.larg * M.POR_C : 1, ba = b ? m.alt * M.POR_C : 1; D.sb = tex(bl, ba, gl.RG8, gl.NEAREST); if (b) D.us = D.us.concat(M.sombrasUsadas(m));
      gl.pixelStorei(gl.UNPACK_ALIGNMENT, 1); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); gl.bindTexture(gl.TEXTURE_2D, D.c.t); gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, 0, l, a, gl.RGBA, gl.UNSIGNED_BYTE, c || new Uint8Array(4)); gl.bindTexture(gl.TEXTURE_2D, D.sb.t); gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, 0, bl, ba, gl.RG, gl.UNSIGNED_BYTE, b || new Uint8Array(2));
    }
    eu.suja = r => { if (!D) return; mat.versao++; const t = { x0: 0, y0: 0, x1: D.lx, y1: D.ay }; r = r || t; r = { x0: Math.max(0, Math.floor(r.x0)), y0: Math.max(0, Math.floor(r.y0)), x1: Math.min(D.lx, Math.ceil(r.x1)), y1: Math.min(D.ay, Math.ceil(r.y1)) }; if (r.x1 <= r.x0 || r.y1 <= r.y0) return; eu.mexidos.push(r); if (eu.ouve) eu.ouve(r); if (eu.mexidos.length > 40) eu.mexidos = [M.junta(eu.mexidos)]; const s = D.sujo; D.sujo = s ? { x0: Math.min(s.x0, r.x0), y0: Math.min(s.y0, r.y0), x1: Math.max(s.x1, r.x1), y1: Math.max(s.y1, r.y1) } : r; };
    eu.sujaLuz = () => { if (D) D.luzSuja = true; };
    function sobe(r) { D.vH = (D.vH || 0) + 1;
      const m = D.m, w = r.x1 - r.x0, h = r.y1 - r.y0, lin = (t, f, ty, dados) => { gl.bindTexture(gl.TEXTURE_2D, t.t); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 1); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); gl.pixelStorei(gl.UNPACK_ROW_LENGTH, D.lx); gl.pixelStorei(gl.UNPACK_SKIP_PIXELS, r.x0); gl.pixelStorei(gl.UNPACK_SKIP_ROWS, r.y0); gl.texSubImage2D(gl.TEXTURE_2D, 0, r.x0, r.y0, w, h, f, ty, dados); gl.pixelStorei(gl.UNPACK_ROW_LENGTH, 0); gl.pixelStorei(gl.UNPACK_SKIP_PIXELS, 0); gl.pixelStorei(gl.UNPACK_SKIP_ROWS, 0); };
      lin(D.h, gl.RED, gl.FLOAT, m.altura); lin(D.a, gl.RGBA, gl.UNSIGNED_BYTE, m.chaoA); lin(D.b, gl.RGBA, gl.UNSIGNED_BYTE, m.chaoB);
    }
    function relevo(L) {
      eu.L = eu.L || L;
      if (D.luzSuja && eu.nivel && !eu.guiado) { D.luzSuja = false; const t = (D.cru || []).filter(p => !p.A); D.cru = t.length ? D.cru.map(p => ({ ...p, B: false })).concat(pica([{ x0: 0, y0: 0, x1: D.m.larg, y1: D.m.alt }], true).filter(p => !t.some(q => q.x0 <= p.x0 && q.y0 <= p.y0 && q.x1 >= p.x1 && q.y1 >= p.y1))) : pica([{ x0: 0, y0: 0, x1: D.m.larg, y1: D.m.alt }], true); }
      const r = D.sujo; if (!r && !D.luzSuja) return; const so = eu.nivel && r && !D.luzSuja ? r : null; if (r) { sobe(r); D.sujo = null; const pressa = eu.nivel && (eu.pressa || noProc()) && so && eu.rede && R; esculpe(r, eu.rede && !pressa); if (pressa) { const Q = M.POR_Q, tem = new Set(D.fila.map(c => c.join())); for (let j = 0; j < D.pr.ny; j++) for (let i = 0; i < D.pr.nx; i++) if (i * QD * Q < r.x1 + 26 && (i + 1) * QD * Q > r.x0 - 26 && j * QD * Q < r.y1 + 26 && (j + 1) * QD * Q > r.y0 - 26 && !tem.has(i + ',' + j)) D.fila.push([i, j]); longa(r, 2); return; } } longa(so);
    }
    // o relevo de um pedaço, em amostras. rede: com a erosão aprendida ou com o rascunho
    const esculpe = (r, rede, mg) => { D.mexe = (D.mexe || 0) + 1; for (const _ of esculpeP(r, rede, mg)); };
    // onde há relevo dentro do retângulo. No plano a rede vale zero por definição, então nem precisa rodar
    function ondeSobe(r, mg) { const H = D.m.altura, l = D.l, x0 = Math.max(0, r.x0 - mg), y0 = Math.max(0, r.y0 - mg), x1 = Math.min(l, r.x1 + mg), y1 = Math.min(D.a_, r.y1 + mg); let a = 1e9, b = 1e9, c = -1, d = -1; for (let y = y0; y < y1; y++) { const o = y * l; let i = x0; while (i < x1 && !(H[o + i] > .02)) i++; if (i >= x1) continue; let j = x1 - 1; while (!(H[o + j] > .02)) j--; if (i < a) a = i; if (j > c) c = j; if (b > y) b = y; d = y; } return c < 0 ? null : { x0: a, y0: b, x1: c + 1, y1: d + 1 }; }
    const corta = (al, r, mg, e) => { vai(al); gl.enable(gl.SCISSOR_TEST); const x0 = Math.max(0, (r.x0 - mg) * e), y0 = Math.max(0, (r.y0 - mg) * e); gl.scissor(x0, y0, Math.min(al.l, (r.x1 + mg) * e) - x0, Math.min(al.a, (r.y1 + mg) * e) - y0); };
    // a altura e a inclinação finais, a partir do relevo e do que a rede (ou o rascunho) esculpiu
    function alturas(r, ma, mn) { const sem = D.m.semNum % 9973, uO = [D.m.ox * M.POR_Q, D.m.oy * M.POR_Q]; usa('altura'); corta(D.alt, r, ma, ESC); poe({ uH: D.h, uE: D.e.ts[0], uB: D.b, uEsc: ESC, uSem: sem, uO }); cheia(); usa('normal'); corta(D.nor, r, mn, ESC); poe({ uA: D.alt.ts[0], uQ: M.POR_Q * ESC }); cheia(); gl.disable(gl.SCISSOR_TEST); }
    function* esculpeP(r, rede, mg_ = [26, 28, 54]) {
      gl.disable(gl.BLEND);
      {
        const sem = D.m.semNum % 9973, uO = [D.m.ox * M.POR_Q, D.m.oy * M.POR_Q];
        const alto = R && rede ? ondeSobe(r, 26) : null, corte = (al, mg, e, r_ = r) => corta(al, r_, mg, e);
        usa('semrede'); corte(D.e, mg_[0], 1); poe({ uH: D.h, uSem: sem, uO }); cheia();
        if (alto) {
          const para = () => { gl.disable(gl.SCISSOR_TEST); };
          usa('entrada'); corte(D.ent, 24, 1, alto); poe({ uH: D.h, uSem: sem, uO }); cheia(); let de = D.ent, pa = D.r0;
          for (const [k, d] of R.dil.entries()) { const p = usa(k ? 'rede' : 'rede0'); if (p.ub === undefined) { p.ub = gl.getUniformBlockIndex(p.p, 'Pesos'); gl.uniformBlockBinding(p.p, p.ub, 0); } gl.bindBufferBase(gl.UNIFORM_BUFFER, 0, R.ubos[k]); const t = de.ts; for (let c = 0; c < 4; c++) { corte(pa.um[c], 24, 1, alto); poe({ uX0: t[0], uX1: t[1] || t[0], uX2: t[2] || t[0], uX3: t[3] || t[0], uXk: t[c] || t[0], uD: d, uK: c }); cheia(); } de = pa; pa = pa === D.r0 ? D.r1 : D.r0; { para(); yield; gl.disable(gl.BLEND); } }
          usa('saida'); corte(D.e, 0, 1, alto); const t = de.ts; poe({ uX0: t[0], uX1: t[1], uX2: t[2], uX3: t[3], uH: D.h, uW: R.W, uB: R.b }); cheia();
        }
        alturas(r, mg_[1], mg_[2]);
      }
    }
    // sombra comprida do relevo; com r, só onde ela pode ter mudado
    function longa(r, dentro = 11) { gl.disable(gl.BLEND); const t = topo(r); usa('longa'); vai(D.som); if (r) { /* a sombra só cai para o lado oposto ao da luz, e nunca mais longe do que o ponto mais alto alcança */ const e = ESC, L = eu.L.dir, c = Math.hypot(L[0], L[1]), q = Math.min(dentro, (t + .9) * c / L[2] + .5) * M.POR_Q, qx = L[0] / c * q, qy = L[1] / c * q, p = Math.min(q, 4), x0 = Math.max(0, Math.floor(r.x0 - p - Math.max(0, qx)) * e), y0 = Math.max(0, Math.floor(r.y0 - p - Math.max(0, qy)) * e); gl.enable(gl.SCISSOR_TEST); gl.scissor(x0, y0, Math.min(D.som.l, Math.ceil(r.x1 + p - Math.min(0, qx)) * e) - x0, Math.min(D.som.a, Math.ceil(r.y1 + p - Math.min(0, qy)) * e) - y0); } if (!r || (r.x0 <= 0 && r.y0 <= 0 && r.x1 >= D.l && r.y1 >= D.a_)) D.luzSuja = false; poe({ uA: D.alt.ts[0], uQ: M.POR_Q * ESC, uL: eu.L.dir, uTeto: t > .02 ? Math.min(8, t + 2.5) : .1 }); cheia(); gl.disable(gl.SCISSOR_TEST); }
    const topo = r => { const H = D.m.altura, l = D.l, g = 24 * M.POR_Q, x0 = r ? Math.max(0, r.x0 - g) : 0, y0 = r ? Math.max(0, r.y0 - g) : 0, x1 = r ? Math.min(l, r.x1 + g) : l, y1 = r ? Math.min(D.a_, r.y1 + g) : D.a_; let t = 0; for (let y = y0; y < y1; y++) for (let i = y * l + x0, f = y * l + x1; i < f; i++) if (H[i] > t) t = H[i]; return t; };

    // ---------- instâncias
    const bufP = gl.createBuffer(), bufS = gl.createBuffer(), bufL = gl.createBuffer(), vaoP = gl.createVertexArray(), vaoS = gl.createVertexArray(), vaoL = gl.createVertexArray();
    const attr = (vao, buf, ns) => { gl.bindVertexArray(vao); gl.bindBuffer(gl.ARRAY_BUFFER, buf); const st = ns.reduce((a, b) => a + b) * 4; let o = 0; ns.forEach((n, i) => { gl.enableVertexAttribArray(i); gl.vertexAttribPointer(i, n, gl.FLOAT, false, st, o); gl.vertexAttribDivisor(i, 1); o += n * 4; }); };
    attr(vaoP, bufP, [4, 4, 4, 4, 1]); attr(vaoS, bufS, [4]); attr(vaoL, bufL, [4, 4]);
    let I = { chato: 0, pe: 0, seg: 0, tapa: 0, mur: 0, luz: 0 }, sujaP = true; eu.sujaPecas = () => { sujaP = true; eu.vez.pecas++; };
    function instancias() {
      if (jC && jC.ger !== casas.ger) sujaP = true; if (!sujaP) return; sujaP = false; const P = pacotes[eu.tema], m = M.semTetos(M.fora ? M.fora.semDentro(D.m) : D.m, P), T = M.TEMAS[eu.tema]; const seg = [], ch = [], pe = [], lu = [], ca = [], cen = m.cenario || eu.tema; casas.folga();
      const poePeca = (q, x, y, g, e, f, tom, fantasma, z = 0, o) => { const pe_ = o && M.CASAS.tempele(cen, q) && !M.CASAS.nova(m, o, q) ? M.CASAS.pele(m, o, q).razao : null, L = o && !pe_ && M.CASAS.nova(m, o, q) ? (ca.push({ o, q }), []) : q.chato ? ch : pe; const r = M.Sorte(((x + m.ox) * 971 + (y + m.oy) * 1373 | 0) + 5), v = q.grupo === 'natureza' ? .07 : .03; const k = .5 * (1 + (r() - .5) * v * 2), kr = k * (1 + (r() - .5) * v), kb = k * (1 + (r() - .5) * v);
        L.push([q.chato ? z : q.altura * e + z + (fantasma ? 99 : 0), x, y, g, e, q.x, q.y, q.w, q.h, q.altura, f ? -1 : 1, q.chato ? 1 : 0, q.grupo !== 'construcoes' && (q.som && !q.ter || q.grupo !== 'rua') ? 0 : q.som && !q.ter ? -1 : 1, ...(pe_ ? pe_.map(v => v * .5) : [kr, k, kb]), fantasma ? .6 : pe_ && M.JEITO_PALHA[q.id] ? 1 + M.JEITO_PALHA[q.id] * 2 : 1, z]);
        if (q.emite) { const c = Math.cos(g), s = Math.sin(g), ex = q.emite.x * e * (f ? -1 : 1), ey = q.emite.y * e, mi = e < .55 ? e : 1; const raio = (2.6 + q.emite.f * 1.8) * Math.sqrt(e) + (Math.max(q.lx, q.ly) > 3.5 ? Math.max(q.lx, q.ly) * .45 * mi : 0); lu.push(x + c * ex - s * ey, y + s * ex + c * ey, raio, Math.max(.9, Math.min(2.4, q.altura * e + .5)) + z, ...q.emite.c.map(z => z * q.emite.f * (mi < 1 ? .5 : 1)), Math.max(q.lx, q.ly) * e * .5); } };
      const tapa = mat.separa(m, seg); for (const w of m.paredes) { const lu1 = M.luzMuro(w, m.ox, m.oy); if (lu1) lu.push(...lu1); if (w.t && !w.v && P) { const f = P.fam[w.t === 1 ? 'porta' : w.t === 2 ? 'janela' : 'porta_aberta']; if (f) { const cx = (w.x1 + w.x2) / 2, cy = (w.y1 + w.y2) / 2, l = Math.hypot(w.x2 - w.x1, w.y2 - w.y1); poePeca(f[0], cx, cy, Math.atan2(w.y2 - w.y1, w.x2 - w.x1), l, false, 0); } } }
      if (P) { for (const o of M.aVista(m, P)) { const q = P.por[o.p]; if (q) poePeca(q, o.x, o.y, o.g, o.e, o.f, o.c, false, o.z || 0, false, o); } if (eu.fantasma) { const o = eu.fantasma, q = P.por[o.p]; if (q) poePeca(q, o.x, o.y, o.g, o.e, o.f, 0, true, o.z || 0, o); } }
      pe.sort((a, b) => a[0] - b[0]); if (ch.some(v => v[0])) ch.sort((a, b) => a[0] - b[0]); let bx = pe.findIndex(v => v[0] > 2.7); if (bx < 0) bx = pe.length; casas.solta(jC); jC = casas.junta(m, ca); const tudo = ch.concat(pe), dad = new Float32Array(tudo.length * 17); tudo.forEach((v, i) => dad.set(v.slice(1), i * 17));
      gl.bindBuffer(gl.ARRAY_BUFFER, bufP); gl.bufferData(gl.ARRAY_BUFFER, dad, gl.DYNAMIC_DRAW); gl.bindBuffer(gl.ARRAY_BUFFER, bufS); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(tapa.length ? seg.concat(tapa) : seg), gl.DYNAMIC_DRAW); gl.bindBuffer(gl.ARRAY_BUFFER, bufL); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(lu), gl.DYNAMIC_DRAW);
      I = { chato: ch.length, pe: pe.length, baixas: bx, casas: ca.length, seg: seg.length / 4, tapa: tapa.length / 4, mur: mat.muros, luz: lu.length / 8 };
    }

    // ---------- luz do dia
    eu.luz = (T, hora, dentro) => {
      const h = ((hora % 24) + 24) % 24, dia = M.sua(5.2, 7.2, h) * (1 - M.sua(17.6, 19.4, h)), t = M.lim((h - 6) / 12.5, 0, 1);
      let az, el; if (dia > .02) { az = M.mis(-3.05, -1.75, t); el = M.mis(.38, 1.0, Math.sin(Math.PI * M.lim(t, .06, .94))); if (h > 15) el = M.mis(el, .5, M.sua(15, 18, h)); } else { az = -2.3; el = .85; }
      const c = Math.cos(el), dir = [Math.cos(az) * c, Math.sin(az) * c, Math.sin(el)]; const P2 = x => M.hex(x).map(v => Math.pow(v, 2.2)); let sol = P2(T.sol[0]).map(v => v * T.sol[1]); const que = Math.pow(1 - Math.sin(Math.PI * M.lim(t, 0, 1)), 2) * dia; sol = [sol[0] * (1 + .12 * que), sol[1] * (1 - .16 * que), sol[2] * (1 - .42 * que)];
      const lua = P2(T.lua[0]).map(v => v * T.lua[1]), ceu = P2(T.ceu[0]).map(v => v * T.ceu[1] * 1.5); const k = dentro ? T.dentro.sol : 1;
      const S = [0, 1, 2].map(i => M.mis(lua[i], sol[i], dia) * k), A = [0, 1, 2].map(i => M.mis(lua[i] * .42 + .012, ceu[i], dia) * (dentro ? (.75 + .25 * k) * M.mis(T.dentro.amb || 1, 1, dia) : 1)); const noite = 1 - dia;
      return { dir, sol: S, ceu: A, noite, lamp: M.mis(.16, 1, Math.max(noite, dentro ? .75 : 0)) * T.lampada[0] * (dentro ? 1.35 : 1), em: M.mis(1.1, 2.5, noite) };
    };

    // ---------- quadro
    let Q = null; const guardaQ = [], soltaQ = q => [q.g, q.seg, q.oc, q.oc2, q.lu, q.hdr, q.c1, q.c2].forEach(solta);
    function alvos(l, a) {
      if (Q && Q.l === l && Q.a === a) return Q; if (Q) { if (eu.nivel) { guardaQ.push(Q); const k = guardaQ.findIndex(q => q.l === l && q.a === a); if (k >= 0) return Q = guardaQ.splice(k, 1)[0]; if (guardaQ.length > 5) soltaQ(guardaQ.shift()); } else { soltaQ(Q); guardaQ.splice(0).forEach(soltaQ); } }
      const g = [tex(l, a, gl.RGBA8), tex(l, a, gl.RGBA16F), tex(l, a, gl.RGBA8)], q4l = Math.ceil(l / 4), q4a = Math.ceil(a / 4), ml = Math.ceil(l / (eu.leve ? 2 : 1)), ma = Math.ceil(a / (eu.leve ? 2 : 1));
      return Q = { l, a, g: alvo(g), seg: alvo([tex(l, a, gl.R16F, gl.NEAREST)]), oc: alvo([tex(ml, ma, gl.RGBA8)]), oc2: alvo([tex(ml, ma, gl.RGBA8)]), lu: alvo([tex(q4l, q4a, gl.RGBA16F)]), hdr: alvo([tex(l, a, gl.RGBA16F)]), c1: alvo([tex(q4l, q4a, gl.RGBA16F)]), c2: alvo([tex(q4l, q4a, gl.RGBA16F)]) };
    }
    const HEX3 = h => M.hex(h), US = M.uniSombra(), corClima = (cls, clT) => ({ uAgC: clT.flatMap(c => c.agua.flatMap(HEX3)), uEsC: clT.flatMap(c => HEX3(c.espuma)), uTopoC: clT.map(c => c.topo), uPoeC: clT.map(c => c.poe), uCob: cls.map(c => c.cobre[0]), uCoC: cls.flatMap(c => HEX3(c.cobre[1])) });
    let CL = null, deQuem; const CLde = () => { const T = M.TEMAS[eu.tema]; if (!CL || deQuem !== T) { deQuem = T; const cls = M.CLIMA_ORD.map(c => M.climaTema(eu.tema, c)); CL = corClima(cls, cls.concat(M.SOMBRA_ORD.map(c => M.CLIMAS[c]))); } return CL; };
    // terreno, tapetes, muros e peças em camadas: cor, relevo e brilho
    function camadas(q, V, z, tempo, soChao) {
      const T = M.TEMAS[eu.tema], mat = materiais(eu.tema, D.us), m = D.m, P = pacotes[eu.tema], MT = [m.larg, m.alt], sem = m.semNum % 9973, S = [q.l, q.a], nor = D.nor.ts[0];
      const com = { uV: V, uZ: z, uM: MT, uT2: S, uSem: sem, uT: tempo, uO: [m.ox, m.oy], uK: D.k, uCli: D.c, uTemC: D.us.some(z => z) ? 1 : 0, uSom: D.sb, uTemS: D.us.length > N4 ? 1 : 0, ...US, ...vao() };
      gl.disable(gl.BLEND); const PL = m.pele && eu.mat.chao(m); usa(PL ? 'terrenoP' : 'terreno'); vai(q.g); poe({ ...com, ...(PL || {}), uR: nor, uA: D.a, uB: D.b, uC: mat.cor, uN: mat.nor, uDobra: T.dobra, uNeve: T.neve, uAg: T.agua.flatMap(HEX3), uEsp: HEX3(T.espuma), uOnda: T.ondas, uBC: mat.base, ...CLde() }); cheia();
      gl.enable(gl.BLEND); gl.blendEquation(gl.FUNC_ADD); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
      const pecas = (ini, n) => { if (!n || !P) return; usa('peca'); vai(q.g); poe({ ...com, uF: [P.l, P.a], uD: P.d, uR: nor, uCor: P.cor, uRel: P.rel, uBri: P.bri, uCob: CLde().uCob, uCoC: CLde().uCoC, uPe: M.tintaPeca(M.TEMAS[eu.tema]) }); gl.bindVertexArray(vaoP); gl.bindBuffer(gl.ARRAY_BUFFER, bufP); [0, 1, 2, 3, 4].forEach(i => gl.vertexAttribPointer(i, i < 4 ? 4 : 1, gl.FLOAT, false, 68, ini * 68 + i * 16)); gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, n); };
      pecas(0, I.chato); if (soChao) { gl.disable(gl.BLEND); return com; }
      if (I.seg || I.mur) {
        vai(q.seg); gl.clearColor(9, 9, 9, 9); gl.clear(gl.COLOR_BUFFER_BIT); usa('seg'); poe({ ...com, uRaio: 1.4 }); gl.blendEquation(gl.MIN); gl.blendFunc(gl.ONE, gl.ONE); gl.bindVertexArray(vaoS); const campo = n => { if (n) gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, n); gl.blendEquation(gl.FUNC_ADD); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); }; campo(I.seg + I.tapa);
        usa('parede'); vai(q.g); const w = T.parede; poe({ ...com, uS: q.seg.ts[0], uR: nor, uC: mat.cor, uN: mat.nor, uEsp: w.esp, uAlt: w.alt, uNeon: w.neon ? 1 : 0, uNe: (w.neon || ['#000000', '#000000']).flatMap(HEX3), uPasso: 0 }); cheia();
        // com material novo, a sombra no chão é de todos, e cada um tem o seu corpo
        if (I.tapa && I.seg) { vai(q.seg); gl.clear(gl.COLOR_BUFFER_BIT); usa('seg'); gl.blendEquation(gl.MIN); gl.blendFunc(gl.ONE, gl.ONE); gl.bindVertexArray(vaoS); campo(I.seg); usa('parede'); vai(q.g); } if (I.seg) { poe({ uPasso: 1 }); cheia(); } if (I.mur) eu.mat.desenha(com, w, nor);
      }
      if (jC) { pecas(I.chato, I.baixas); casas.cima(jC, q, com, { uR: nor, uCob: CLde().uCob, uCoC: CLde().uCoC, uPe: M.tintaPeca(M.TEMAS[eu.tema]), uNoi: eu.noite || 0 }); pecas(I.chato + I.baixas, I.pe - I.baixas); } else pecas(I.chato, I.pe); gl.disable(gl.BLEND); if (M.fora) { doFora()(q, com, m, mat, CLde(), eu.L ? eu.L.noite : 0); }
      return com;
    }
    // só as camadas, sem luz: é o que a vista inclinada veste
    let Qg = null; eu.tintas = (v, soChao) => {
      clima(); relevo(eu.L || eu.luz(M.TEMAS[eu.tema], 12, false)); instancias(); if (!Qg || Qg.l !== v.l || Qg.a !== v.a) { if (Qg) [Qg.g, Qg.seg].forEach(solta); Qg = { l: v.l, a: v.a, g: alvo([tex(v.l, v.a, gl.RGBA8), tex(v.l, v.a, gl.RGBA16F), tex(v.l, v.a, gl.RGBA8)]), seg: alvo([tex(v.l, v.a, gl.R16F, gl.NEAREST)]) }; }
      camadas(Qg, [v.x, v.y], v.z, 0, soChao); return Qg.g.ts;
    };
    eu.atual = () => D && D.m;
    eu.dentro = () => ({ alt: D.alt.ts[0], mat: materiais(eu.tema, D.us), masc: D.k, clima: D.c, usa: D.us, cobre: { uCob: CLde().uCob, uCoC: CLde().uCoC, uPe: M.tintaPeca(M.TEMAS[eu.tema]), uSom: D.sb, uTemS: D.us.length > N4 ? 1 : 0, ...US }, liso: ALTA === gl.R16F || !!gl.getExtension('OES_texture_float_linear') });
    /* v: {x,y} canto alto-esquerdo em quadrados, z: px por quadrado, l,a: px; destino null = tela */
    eu.quadro = (v, op, destino) => {
      clima(); const T = M.TEMAS[eu.tema], A = T.arte, m = D.m; const L = eu.luz(T, op.hora, false), Ld = eu.luz(T, op.hora, true); const kL = L.dir.join(); if (!eu.L || eu.kL !== kL) { eu.kL = kL; D.luzSuja = true; } eu.L = L; eu.noite = L.noite;
      relevo(L); if (!destino && !eu.guiado) { const o = eu.obra({ x: v.x + v.l / v.z / 2, y: v.y + v.a / v.z / 2 }, eu.nivel ? 1 : 2); if (o && o[2]) eu.pronta(o[2]); } instancias();
      const mg = Math.ceil(Math.min(2.2 * v.z, op.janela ? 330 : 180)), l = v.l + 2 * mg, a = v.a + 2 * mg, q = alvos(l, a), V = [v.x - mg / v.z, v.y - mg / v.z], com = camadas(q, V, v.z, op.tempo || 0, false);
      const [g0, g1, g2] = q.g.ts;
      usa('oclusao'); vai(q.oc); poe({ ...com, uG1: g1, uSL: D.som.ts[0], uL: L.dir, uAlM: Math.max(7, M.fora ? M.fora.alto(m, true) : 0), uAlc: l / q.oc.l, uSs: op.sombra === undefined ? 1 : op.sombra }); cheia();
      usa('borra'); vai(q.oc2); poe({ uX: q.oc.ts[0] }); cheia();
      usa('luz'); vai(q.lu); gl.clearColor(0, 0, 0, 1); gl.clear(gl.COLOR_BUFFER_BIT); if (I.luz) { gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE); poe({ ...com, uG1: g1 }); gl.bindVertexArray(vaoL); gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, I.luz); gl.disable(gl.BLEND); }
      usa('clarao'); vai(q.c1); poe({ uG0: g0, uG2: g2, uEm: L.em }); cheia();
      const br = M.lim(v.z * .016, .35, 2.2); for (let k = 0; k < 2; k++) { const e = br * (k ? 2.6 : 1); usa('gauss'); vai(q.c2); poe({ uX: q.c1.ts[0], uD: [e, 0] }); cheia(); vai(q.c1); poe({ uX: q.c2.ts[0], uD: [0, e] }); cheia(); }
      usa('ilumina'); vai(q.hdr); poe({ ...com, uG0: g0, uG1: g1, uG2: g2, uOc: q.oc2.ts[0], uLa: q.lu.ts[0], uCl: q.c1.ts[0], uL: L.dir, uSF: L.sol, uCF: L.ceu, uSD: Ld.sol, uCD: Ld.ceu, uLp: [L.lamp, Ld.lamp], uEm: L.em, uMol: A.molhado, uRef: 2.4 * v.z / q.a }); cheia();
      usa('final'); vai(destino || null); if (!destino) gl.viewport(0, 0, v.l, v.a);
      const pn = op.pincel; poe({ ...com, uX: q.hdr.ts[0], uG0: g0, uG1: g1, uG2: g2, uCl: q.c1.ts[0], uMarg: [mg, mg], uTela: [v.l, v.a], uJan: op.janela || [0, 0, v.a], uVira: destino ? 0 : 1, uTin: HEX3(A.tinta), uSo: HEX3(A.sombra), uBr: HEX3(A.brilho), uNc: HEX3(T.nevoaCor), uNev: op.nevoa || 0, uChuva: op.chuva || 0, uNoite: L.noite, uArS: destino && !op.janela ? 0 : 1, uAr: [A.traco, A.hachura, 0, 0], uAs: [A.sat, A.contraste, A.grao, op.mundo ? 0 : A.vinheta], uGr: [op.grade || 0, op.gradeForca || .3, 0, 0], uGc: HEX3(A.tinta), uPin: pn ? [pn.x, pn.y, pn.r, pn.ativo ? 1 : 0] : [0, 0, 0, 0], uPc: pn ? HEX3(pn.cor || '#ffffff') : [1, 1, 1], uL: L.dir, uFundo: HEX3(op.fundo || '#14120f'), uMk: m.masc ? 1 : 0, ...eu.bruma(op), uPap: op.papel || 0, uLin: HEX3(op.linha || '#6a5c44') }); cheia();
    };

    // ---------- retrato: desenha fora da tela e devolve os pontos, para o mundo colar como ladrilho
    let rt = null; const retrata = (v, op) => { if (!op.rapido) eu.termina(); if (!rt || rt.l !== v.l || rt.a !== v.a) { if (rt) solta(rt.d); rt = { l: v.l, a: v.a, d: alvo([tex(v.l, v.a, gl.RGBA8)]), b: new Uint8Array(v.l * v.a * 4) }; } const fz = eu.fantasma; eu.fantasma = null; eu.sujaPecas(); eu.quadro(v, { ...op, pincel: null, papel: 0, nitido: 1 }, rt.d); eu.fantasma = fz; eu.sujaPecas(); vai(rt.d); return rt; };
    eu.retrato = (v, op) => { retrata(v, op); gl.readPixels(0, 0, v.l, v.a, gl.RGBA, gl.UNSIGNED_BYTE, rt.b); return rt; };
    /* O mesmo retrato sem esperar pela placa (T-075): ela copia os pontos para um buffer dela e uma cerca avisa quando acabou. veio() diz se já dá para pegar;
       pega() devolve { l, a, b }, que vale até o próximo; larga() desiste. */
    eu.retratoDepois = (v, op) => {
      retrata(v, op); const l = v.l, a = v.a, n = l * a * 4, p = gl.createBuffer(); gl.bindBuffer(gl.PIXEL_PACK_BUFFER, p); gl.bufferData(gl.PIXEL_PACK_BUFFER, n, gl.STREAM_READ); gl.readPixels(0, 0, l, a, gl.RGBA, gl.UNSIGNED_BYTE, 0); gl.bindBuffer(gl.PIXEL_PACK_BUFFER, null);
      let s = gl.fenceSync(gl.SYNC_GPU_COMMANDS_COMPLETE, 0); gl.flush(); const larga = () => { if (!s) return; gl.deleteSync(s); gl.deleteBuffer(p); s = null; };
      return { veio: () => { if (!s) return true; return gl.getSyncParameter(s, gl.SYNC_STATUS) === gl.SIGNALED; }, larga, pega() { if (!s) return null; if (!lido || lido.length !== n) lido = new Uint8Array(n); gl.bindBuffer(gl.PIXEL_PACK_BUFFER, p); gl.getBufferSubData(gl.PIXEL_PACK_BUFFER, 0, lido); gl.bindBuffer(gl.PIXEL_PACK_BUFFER, null); larga(); return { l, a, b: lido }; } };
    }; let lido = null;

    // ---------- exportação em ladrilhos. re: só um retângulo do mapa, em quadrados
    eu.exporta = async (px, op, passo, re) => {
      eu.termina();
      const m = D.m, R = re || { x: 0, y: 0, l: m.larg, a: m.alt }, L = R.l * px, A = R.a * px, cv = document.createElement('canvas'); cv.width = L; cv.height = A; const x = cv.getContext('2d'); if (!x) throw new Error('memoria'); const N = 1024, d = alvo([tex(N, N, gl.RGBA8)]), buf = new Uint8ClampedArray(N * N * 4); let k = 0; const tot = Math.ceil(L / N) * Math.ceil(A / N); const fz = eu.fantasma; eu.fantasma = null; sujaP = true;
      for (let y = 0; y < A; y += N) for (let c = 0; c < L; c += N) { eu.quadro({ x: R.x + c / px, y: R.y + y / px, z: px, l: N, a: N }, { ...op, pincel: null, papel: 0, nitido: 1 }, d); vai(d); gl.readPixels(0, 0, N, N, gl.RGBA, gl.UNSIGNED_BYTE, buf); x.putImageData(new ImageData(buf, N, N), c, y); if (passo) passo(++k / tot); await new Promise(r => setTimeout(r)); }
      solta(d); eu.fantasma = fz; sujaP = true; return cv;
    };
    eu.ladoMax = Math.floor(gl.getParameter(gl.MAX_TEXTURE_SIZE) / M.POR_Q / ESC);
    eu.info = () => ({ ...I, l: D && D.lx, a: D && D.ay });
    return eu;
  };
})(window.M);
