/* Texturas do chão: receitas em GLSL gravadas uma vez, na placa de vídeo, quando o cenário abre.
   Todas são ladrilhos sem emenda de 512 px que cobrem 5 quadrados. */
(function (M) {
  'use strict';
  M.LADRILHO = 5;
  M.GLSL_RUIDO = `
uint hu(uvec2 q){ q=q*uvec2(1597334677u,3812015801u); uint n=(q.x^q.y)*1597334677u; return n^(n>>15); }
float h1(ivec2 p,int s){ return float(hu(uvec2(p+ivec2(s*131,s*719)+40000))&0xffffffu)/16777215.; }
vec2 h2(ivec2 p,int s){ return vec2(h1(p,s),h1(p,s+57)); }
ivec2 pm(ivec2 p,int m){ return ivec2(((p.x%m)+m)%m,((p.y%m)+m)%m); }
float vn(vec2 x,int per,int s){ vec2 f=fract(x); ivec2 i=ivec2(floor(x)); f=f*f*f*(f*(f*6.-15.)+10.);
  return mix(mix(h1(pm(i,per),s),h1(pm(i+ivec2(1,0),per),s),f.x),mix(h1(pm(i+ivec2(0,1),per),s),h1(pm(i+ivec2(1,1),per),s),f.x),f.y); }
float fb(vec2 u,int per,int o,int s){ float a=.5,r=0.,t=0.; for(int k=0;k<o;k++){ r+=a*vn(u*float(per),per,s+k); t+=a; a*=.5; per*=2; } return r/t; }
float gn(vec2 x,int s){ vec2 f=fract(x); ivec2 i=ivec2(floor(x)); vec2 u=f*f*f*(f*(f*6.-15.)+10.); vec4 a=vec4(h1(i,s),h1(i+ivec2(1,0),s),h1(i+ivec2(0,1),s),h1(i+ivec2(1),s))*6.28318,c=cos(a),n=sin(a),r=c*vec4(f.x,f.x-1.,f.x,f.x-1.)+n*vec4(f.y,f.y,f.y-1.,f.y-1.); return 1.41*mix(mix(r.x,r.y,u.x),mix(r.z,r.w,u.x),u.y); }
float fbg(vec2 x,int o,float g,int s){ float a=1.,r=0.,t=0.; for(int k=0;k<o;k++){ r+=a*gn(x,s+k); t+=a; a*=g; x*=2.; } return r/t; }`;

  const RECEITA = t => `#version 300 es
#define TIPO ${t}
precision highp float; precision highp int;
out vec4 o; uniform vec2 uT; uniform int uS; uniform vec3 uC[4]; uniform vec4 uP; uniform float uB; // uB: brilho de polido dos materiais novos
${M.GLSL_RUIDO}
// voronoi periódico: x=F1 y=F2-F1(borda) z=sorteio da célula
vec4 vor(vec2 u,int per,float jit,int s){ vec2 x=u*float(per); ivec2 i=ivec2(floor(x)); vec2 f=fract(x); float a=9.; vec2 mr=vec2(0),mo=vec2(0); float id=0.;
  for(int y=-1;y<=1;y++)for(int k=-1;k<=1;k++){ vec2 g=vec2(k,y); vec2 r=g+.5+(h2(pm(i+ivec2(k,y),per),s)-.5)*jit-f; float d=dot(r,r); if(d<a){a=d;mr=r;mo=g;id=h1(pm(i+ivec2(k,y),per),s+9);} }
  float b=9.; for(int y=-2;y<=2;y++)for(int k=-2;k<=2;k++){ vec2 g=mo+vec2(k,y); vec2 r=g+.5+(h2(pm(i+ivec2(g),per),s)-.5)*jit-f; if(dot(mr-r,mr-r)>1e-4) b=min(b,dot(.5*(mr+r),normalize(r-mr))); }
  return vec4(sqrt(a),b,id,mr.x+mr.y); }
vec3 rampa(float t){ t=clamp(t,0.,1.); return t<.5?mix(uC[0],uC[1],smoothstep(0.,1.,t*2.)):mix(uC[1],uC[2],smoothstep(0.,1.,t*2.-1.)); }
${t > 19 ? M.AUX_MAIS : ''}void main(){ vec2 u=gl_FragCoord.xy/uT; vec3 c=uC[1]; float h=.5,g=0.,gk=1.;
 float m=fb(u,3,4,uS), m2=fb(u+.37,7,4,uS+20), gr=fb(u,64,2,uS+40);
#if TIPO==0
// relva em pinceladas: x=tamanho y=caos z=quanto da cor de destaque w=chão à mostra
  c=mix(uC[0]*.8,uC[1]*.8,m2); h=.15*m2; float topo=0.;
  for(int L=0;L<9;L++){ int per=14+L*3; vec2 x=u*float(per); ivec2 i=ivec2(floor(x)); 
   for(int y=-1;y<=1;y++)for(int k=-1;k<=1;k++){ ivec2 q=pm(i+ivec2(k,y),per); vec2 r=h2(q,uS+L*7); vec2 d=x-(vec2(i+ivec2(k,y))+r);
    float an=(h1(q,uS+L*7+3)-.5)*uP.y*6.28+fb((vec2(q)+.5)/float(per),3,2,uS+90)*7.; vec2 e=vec2(cos(an),sin(an)); float l=dot(d,e)/uP.x, w=dot(d,vec2(-e.y,e.x))+l*l*.12*(r.x-.5);
    float lar=.115*(1.-l*l)*(.6+.8*r.y); float s=(1.-smoothstep(lar*.45,lar,abs(w)))*step(abs(l),1.);
    if(s>0.){ float to=.28+.5*float(L)/9.+(r.y-.5)*.5+(m-.5)*.5+l*.14-w*1.2; vec3 cc=rampa(to); float fl=step(1.-uP.z,h1(q,uS+L+300)); cc=mix(cc,uC[3],fl*.85); c=mix(c,cc,s*.85); h=mix(h,.25+.08*float(L)+l*.08,s); } } }
  c=mix(c,uC[0]*.75,uP.w*smoothstep(.5,.75,m2)*.6); h=clamp(h,0.,1.);
#elif TIPO==1
// terra: x=pedrinhas y=rachaduras z=ondulação
  float d=fb(u,9,5,uS+3); c=rampa(.2+.6*m*.6+.5*(d-.2)); h=.35+.3*d+.1*gr; 
  for(int L=0;L<3;L++){ vec4 v=vor(u,16+L*13,.9,uS+L*5); float t=step(1.-uP.x*.4,v.z); float r=.12+.2*fract(v.z*37.); float s=t*(1.-smoothstep(r*.8,r,v.x)); c=mix(c,mix(uC[3],uC[2],fract(v.z*91.))*(1.08-v.x*.9),s); h=mix(h,.62+.3*(1.-v.x/r),s); }
  vec4 v=vor(u+.02*vec2(m2,d),8,.95,uS+31); float rx=uP.y*(1.-smoothstep(.0,.045,v.y))*smoothstep(.5,.66,m); c*=1.-.34*rx; h-=.2*rx;
  c*=.9+.2*gr;
#elif TIPO==2
// areia
  float on=sin((u.y*14.+fb(u,4,3,uS+5)*2.2)*6.2832)*.5+.5; c=rampa(.35+.3*m+.22*on*uP.z+.2*(gr-.5)); h=.4+.2*on*uP.z+.15*gr+.2*m2; vec4 v=vor(u,34,.95,uS+2); float s=step(1.-uP.x,v.z)*(1.-smoothstep(.16,.2,v.x)); c=mix(c,uC[3],s); h=mix(h,.8,s);
#elif TIPO==3
// pedras irregulares: x=por ladrilho y=junta z=arredondado
  int per=int(uP.x); vec2 w=u+(vec2(fb(u,12,3,uS+4),fb(u,12,3,uS+8))-.5)*.02; vec4 v=vor(w,per,.72,uS); float b=smoothstep(uP.y,uP.y+uP.z,v.y); float to=v.z;
  vec3 p=rampa(.12+.62*to+.35*(m2-.5)+.16*(gr-.5)); p*=.88+.18*smoothstep(uP.y,.4,v.y); vec3 j=uC[3]*(.75+.5*m2); c=mix(j,p,smoothstep(uP.y*.6,uP.y*1.3,v.y)); h=b*(.55+.3*to)+.12*fb(u,30,3,uS+6)+.05;
#elif TIPO==4
// placas: x=colunas y=linhas z=junta w: 0 liso, 1 tabuleiro, 2 metal com rebites, 3 deslocado
  vec2 q=u*vec2(uP.x,uP.y); float lin=floor(q.y); if(uP.w>2.5) q.x+=.5*mod(lin,2.); ivec2 id=ivec2(floor(q)); id=ivec2(((id.x%int(uP.x))+int(uP.x))%int(uP.x),id.y); vec2 f=fract(q); vec2 e=min(f,1.-f)*vec2(uT.x/uP.x,uT.y/uP.y)/uT.x*5.; float b=min(e.x,e.y); float r=h1(id,uS+2);
  float to=.3+.4*r+.35*(m2-.5)+.1*(gr-.5); if(uP.w>.5&&uP.w<1.5) to=mod(float(id.x+id.y),2.)>.5?.9+.1*(m2-.5):.06+.12*m2;
  c=rampa(to); float s=smoothstep(uP.z*.5,uP.z*1.4,b+.02*(fb(u,40,2,uS+7)-.5)); c*=.9+.12*smoothstep(uP.z,.4,b); c=mix(uC[3],c,s); h=s*(.55+.18*r)+.06*gr;
  if(uP.w>1.5&&uP.w<2.5){ vec2 a=abs(f-.5)-vec2(.42); float rb=1.-smoothstep(.02,.035,length(a*vec2(1.,uP.x/uP.y))); c=mix(c,uC[2]*1.1,rb*.7); h+=rb*.25; float ar=smoothstep(.62,.7,fb(u*vec2(1,1),40,1,uS+77)*.5+.5*fb(u,8,3,uS+3)); c=mix(c,uC[3]*1.6,ar*.4); g=.5; }
  else { float cr=fb(u,5,5,uS+61); float ra=(1.-smoothstep(.0,.012,abs(cr-.5)))*step(.55,m)*step(.6,r); c*=1.-.45*ra; h-=.25*ra; }
#elif TIPO==5
// tábuas: x=tábuas por ladrilho y=comprimento z=desgaste
  float n=uP.x; float x=u.y*n; int id=int(floor(x)); float f=fract(x); float des=h1(ivec2(id,5),uS); float y=u.x*uP.y+des*uP.y; int seg=int(floor(y)); seg=((seg%int(uP.y))+int(uP.y))%int(uP.y); float fy=fract(y); float r=h1(ivec2(id,seg),uS+3);
  float fi=fb(vec2(u.x+r*.37,u.y*1.),6,1,uS+4); float ve=vn(vec2((u.x+r)*24.+r*50.,(u.y*n*6.+sin(u.x*12.566+r*9.)*.8)),4096,uS+int(r*50.)); float v2=vn(vec2((u.x+r)*60.,u.y*n*14.),4096,uS+7);
  c=rampa(.18+.55*r+.32*(ve-.5)+.18*(v2-.5)+.25*(m-.5)); float e=min(min(f,1.-f)/n,min(fy,1.-fy)/uP.y)*5.; float s=smoothstep(.008,.03,e); c=mix(uC[3],c,s); h=s*(.6+.12*r)+.1*ve+.05*v2; float pr=length(vec2((min(fy,1.-fy)/uP.y-.012)*5.,(abs(f-.5)-.27)/n*5.)); c=mix(c,uC[3]*.8,(1.-smoothstep(.018,.03,pr))); c=mix(c,uC[2],uP.z*smoothstep(.55,.8,m2)*.5*s); g=.12;
#elif TIPO==6
// asfalto: x=remendo y=rachadura z=poça
  vec4 v=vor(u,90,.95,uS+1); c=rampa(.3+.35*v.z*.6+.4*(m-.5)+.25*(m2-.5)); h=.4+.22*(1.-v.x)+.2*m2; vec2 q=u*3.; ivec2 id=ivec2(floor(q)); float re=step(1.-uP.x,h1(pm(id,3),uS+8)); vec2 f=abs(fract(q)-.5); float bx=max(f.x-.1-.3*h1(id,uS+6),f.y-.12-.26*h1(id,uS+7)); float rm=re*(1.-smoothstep(-.004,.004,bx)); c=mix(c,uC[0]*.92+.05*v.z,rm*.8); c*=1.-.35*re*(1.-smoothstep(.0,.012,abs(bx)));
  float cr=abs(fb(u,4,5,uS+61)-.5); float ra=uP.y*(1.-smoothstep(.0,.007,cr))*smoothstep(.45,.6,m2); c*=1.-.55*ra; h-=.3*ra; float po=uP.z*smoothstep(.655,.70,fb(u,4,5,uS+88)); c=mix(c,uC[3],po*.6); g=po; h=mix(h,.42,po);
#elif TIPO==7
// rocha viva
  vec2 w=u+(vec2(fb(u,5,4,uS+4),fb(u,5,4,uS+8))-.5)*.16; vec4 a=vor(w,6,.95,uS), b=vor(w+.31,15,.95,uS+5); float f1=smoothstep(0.,.10,a.y),f2=smoothstep(0.,.14,b.y); float d=fb(u,11,5,uS+3); c=rampa(.05+.38*a.z+.24*b.z+.5*(d-.3)); c*=.76+.24*f1; c*=.9+.1*f2; h=.15+.4*a.z*f1+.2*b.z*f2+.3*d+.18*f1; c=mix(c,uC[3],smoothstep(.58,.74,fb(u,6,4,uS+50))*uP.x); g=uP.y;
#elif TIPO==8
// neve ou cinza
  float d=fb(u,5,4,uS+3); c=rampa(.45+.7*(d-.4)+.12*(gr-.5)); h=.3+.5*d+.05*gr; c=mix(c,uC[3],step(.93,h1(ivec2(gl_FragCoord.xy/3.),uS))*.35*uP.x);
#elif TIPO==9
// cascalho e entulho: x=por ladrilho
  int per=int(uP.x); vec4 a=vor(u,per,.95,uS), b=vor(u+.13,per*2,.95,uS+5); float fa=smoothstep(.03,.16,a.y), fb_=smoothstep(.03,.2,b.y); c=mix(uC[3],rampa(.1+.8*b.z)*(.7+.4*fb_),fb_); h=.35*fb_*b.z; float big=step(1.-uP.y,a.z); c=mix(c,rampa(.2+.75*fract(a.z*31.))*(.75+.35*fa),fa*big); h=mix(h,.5+.45*fract(a.z*31.)*fa,fa*big); c*=.86+.3*m2;
#elif TIPO==10
// colmeia de laboratório
  vec2 q=u*vec2(uP.x,uP.x); float col=floor(q.x); q.y+=.5*mod(col,2.); ivec2 id=ivec2(int(col),((int(floor(q.y))%int(uP.x))+int(uP.x))%int(uP.x)); vec2 f=fract(q)-.5; float b=.5-max(abs(f.y),abs(f.x)*.9+abs(f.y)*.3); float r=h1(id,uS); c=rampa(.45+.3*r+.2*(m2-.5)); float t=smoothstep(.02,.06,b); c=mix(uC[3],c,t); h=t*.7; g=.55;
#elif TIPO==11
// onda da água
  float a=fb(u+(vec2(fb(u,5,3,uS+4),fb(u,5,3,uS+8))-.5)*.12,8,3,uS); float b=1.-abs(fb(u.yx,11,3,uS+9)*2.-1.); h=a*.5+b*.5; c=vec3(h);
#elif TIPO==12
// crosta rachada dos domínios sombrios: x=placas por ladrilho y=largura da fresta z=quanto das frestas acende w=força
  vec2 w=u+(vec2(fb(u,6,4,uS+4),fb(u,6,4,uS+8))-.5)*.13; vec4 a=vor(w,int(uP.x),.95,uS), b=vor(w+.21,int(uP.x)*3,.95,uS+5); float d=fb(u,12,5,uS+3), lar=uP.y*(.45+1.1*m2); float f1=smoothstep(lar*.35,lar*1.5,a.y), f2=smoothstep(0.,.10,b.y);
  c=rampa(.10+.34*a.z+.20*b.z+.55*(d-.3)); c*=.80+.20*f2; c*=.9+.18*smoothstep(lar,lar+.22,a.y); h=.18+.42*f1*(.7+.3*a.z)+.16*b.z*f2+.22*d; float tem=step(.001,uP.z), ac=smoothstep(.62-uP.z*.42,.74-uP.z*.42,fb(u,4,4,uS+71))*tem; vec3 fogo=mix(uC[3],mix(uC[0]*.35,uC[3],ac),tem); c=mix(fogo,c,f1); g=(1.-f1)*ac*uP.w; c=mix(c,mix(c,uC[3],.35),(1.-smoothstep(lar,lar+.09,a.y))*f1*ac*uP.w);
#elif TIPO==13
// bolhas e chapéus: x=por ladrilho y=quantos z=quantos acendem w=força
  float d=fb(u,9,5,uS+3); c=rampa(.05+.55*d); h=.15+.3*d; float fi=1.-smoothstep(.0,.05,abs(fb(u,7,5,uS+61)-.5)); c=mix(c,uC[2],fi*.35); h+=.1*fi;
  for(int L=0;L<3;L++){ int per=int(uP.x)+L*7; vec4 v=vor(u+.17*float(L),per,.9,uS+L*9); float r=.16+.26*fract(v.z*53.), tem=step(1.-uP.y*(1.-.2*float(L)),fract(v.z*7.3+.1)), s=tem*(1.-smoothstep(r*.86,r,v.x)), cu=max(1.-v.x/r,0.); vec3 q=rampa(.35+.65*fract(v.z*91.))*(.62+.55*sqrt(cu)); float lu=step(1.-uP.z,fract(v.z*17.7)); q=mix(q,uC[3],lu*smoothstep(.1,.7,cu)); c=mix(c*(1.-.35*tem*smoothstep(r*1.5,r,v.x)),q,s); h=mix(h,.45+.5*sqrt(cu),s); g=mix(g,lu*smoothstep(.0,.6,cu)*uP.w,s); }
#elif TIPO==14
// ossada: lascas e ossos compridos. x=por ladrilho y=quantos
  float d=fb(u,9,5,uS+3); c=mix(uC[3],uC[0],.35+.65*d); h=.12+.25*d;
  for(int L=0;L<4;L++){ int per=int(uP.x)+L*4; vec2 x=u*float(per); ivec2 i=ivec2(floor(x)); for(int y=-1;y<=1;y++)for(int k=-1;k<=1;k++){ ivec2 q=pm(i+ivec2(k,y),per); if(h1(q,uS+L*7+9)>uP.y) continue; vec2 r=h2(q,uS+L*7),e=x-(vec2(i+ivec2(k,y))+r); float an=h1(q,uS+L*7+3)*6.28; vec2 n=vec2(cos(an),sin(an)); float l=dot(e,n),w=dot(e,vec2(-n.y,n.x)),cp=.30+.42*r.x; w+=l*l*.25*(r.y-.5); float to=smoothstep(cp*.55,cp,abs(l)),la=(.045+.05*r.y)*(1.+1.1*to*to),s=(1.-smoothstep(la*.75,la,abs(w)))*step(abs(l),cp); if(s>0.){ float cu=sqrt(max(0.,1.-w*w/la/la)); c=mix(c,rampa(.35+.5*r.y+.05*float(L))*(.55+.5*cu),s); h=mix(h,.35+.12*float(L)+.2*cu,s); } } }
#elif TIPO==15
// paralelepípedo em fiadas, gasto no meio e com terra ou musgo na junta: x=pedras por ladrilho y=fiadas z=musgo w=desalinho
  vec2 q=u*vec2(uP.x,uP.y); q.y+=(fb(u,4,3,uS+4)-.5)*uP.w; int nx=int(uP.x),ny=int(uP.y); float li=floor(q.y); int l=((int(li)%ny)+ny)%ny; q.x+=.5*mod(float(l),2.)+(h1(ivec2(l,3),uS)-.5)*.5+(fb(u.yx,5,3,uS+6)-.5)*uP.w*.6; float co=floor(q.x); float a0=0.,a1=1.; int c0=((int(co)%nx)+nx)%nx; float x=fract(q.x),ja=(h1(ivec2(c0,l),uS+1)-.5)*.42,jb=(h1(ivec2((c0+1)%nx,l),uS+1)-.5)*.42; int id=c0; if(x<ja){ id=(c0+nx-1)%nx; a0=(h1(ivec2(id,l),uS+1)-.5)*.42-1.; a1=ja; } else if(x>1.+jb){ id=(c0+1)%nx; a0=1.+jb; a1=2.+(h1(ivec2((c0+2)%nx,l),uS+1)-.5)*.42; } else { a0=ja; a1=1.+jb; }
  float r=h1(ivec2(id,l),uS+2),r2=h1(ivec2(id,l),uS+9); vec2 e=vec2(min(x-a0,a1-x)/uP.x,min(fract(q.y),1.-fract(q.y))/uP.y)*5.; e+=(fb(u,40,3,uS+12)-.5)*.045; float ra=.085,b=ra-length(max(vec2(ra)-e,0.)); b=min(b,min(e.x,e.y)); float s=smoothstep(.022,.045,b),cu=smoothstep(.02,.15,b); float d=fb(u,26,4,uS+7); c=rampa(.10+.46*r+.30*(m2-.5)+.42*(d-.5)); c=mix(c,c*vec3(1.10,.96,.84),step(.72,r2)*.8); c*=.74+.30*cu; vec3 j=mix(uC[3]*(.7+.6*gr),vec3(.27,.31,.13)*(.6+.8*gr),smoothstep(.45,.6,m2)*uP.z); c=mix(j,c,s); h=.12+.10*gr+s*(.22+.34*cu+.20*r)+.10*(d-.5); g=.10*s*cu;
#elif TIPO==16
// calçamento em leque: x=leques por ladrilho y=anéis z=brilho de pedra molhada
  vec2 q=u*vec2(uP.x,uP.x*4.); float D=9.,li=0.; vec2 P=vec2(0.); ivec2 cel=ivec2(0); int nx=int(uP.x); for(int k=0;k<=2;k++){ float ro=floor(q.y)-float(k); float de=.5*mod(ro+64.,2.); float co=floor(q.x-de+.5); vec2 ce=vec2(co+de,ro); vec2 v=vec2(q.x-ce.x,(q.y-ce.y)*.25); if(length(v)<=.5){ D=length(v); P=v; cel=ivec2(((int(co)%nx)+nx)%nx,((int(ro)%(nx*4))+nx*4)%(nx*4)); } }
  if(D>1.){ D=.5; P=vec2(.5,0.); } float an=uP.y,ri=D/.5*an,i=floor(min(ri,an-.01)); float n=max(1.,floor((i+.5)*2.2+1.)),t=atan(P.y,P.x)/3.14159*n+.5*mod(i,2.); float st=floor(t); vec2 f=vec2(fract(t),fract(min(ri,an-.01))); ivec2 id=cel*17+ivec2(int(i)*5,int(st)); float r=h1(id,uS+2); vec2 e=min(f,1.-f)*vec2((i+.5)/an*.5*3.14159/n,.5/an)/uP.x*5.; e+=(fb(u,44,3,uS+12)-.5)*.03; float b=min(e.x,e.y),s=smoothstep(.014,.034,b),cu=smoothstep(.01,.10,b); float d=fb(u,26,4,uS+7); c=rampa(.14+.46*r+.3*(m2-.5)+.4*(d-.5)); c*=.76+.28*cu; c=mix(uC[3]*(.7+.6*gr),c,s); h=.14+s*(.22+.30*cu+.18*r)+.10*(d-.5); g=uP.z*s*(.35+.65*smoothstep(.45,.62,m));
#elif TIPO==17
// pedra portuguesa: lascas brancas com onda preta. x=lascas por ladrilho y=ondas z=junta w=sujeira
  vec2 w=u+(vec2(fb(u,14,2,uS+4),fb(u,14,2,uS+8))-.5)*.008; vec4 v=vor(w,int(uP.x),.62,uS); vec2 o2=u; float on=fract(o2.y*uP.y+.30*sin(o2.x*6.2832*3.)); float pr=step(abs(on-.5),.13+.08*(v.z-.5)); float s=smoothstep(uP.z*.6,uP.z*2.2,v.y); vec3 cl=rampa(.35+.55*v.z+.2*(m2-.5)),es=uC[3]*(.80+.42*v.z); c=mix(cl,es,pr*.60); c*=.90+.12*smoothstep(uP.z,.3,v.y); c=mix(mix(uC[3],uC[0],.3)*.8,c,s); c*=1.-uP.w*smoothstep(.5,.75,m2); h=.2+s*(.45+.25*v.z)+.06*gr; g=.10*s;
#elif TIPO==18
// estrada batida: terra socada, lajota solta afundada, palha e barro. x=lajotas y=palha z=barro
  float d=fb(u,8,5,uS+3); c=rampa(.22+.55*m*.7+.55*(d-.35)); h=.30+.26*d+.10*gr; float ba=uP.z*smoothstep(.50,.66,fb(u,3,4,uS+44)); c=mix(c,uC[0]*.82,ba*.75); h-=.08*ba; g=ba*.28;
  for(int L=0;L<2;L++){ vec4 v=vor(u+.02*vec2(m2,d),9+L*12,.9,uS+L*5); float t=step(1.-uP.x*(L==0?.34:.5),v.z),bo=smoothstep(.05,.13,v.y),s=t*bo; float to=fract(v.z*37.); c=mix(c,c*.72,t*(1.-bo)*smoothstep(.0,.05,v.y)); c=mix(c,mix(uC[3],uC[2],to*.55)*(.70+.24*bo+.28*(fb(u,30,3,uS+9)-.5)),s*(L==0?.92:.85)); h=mix(h,.50+.16*to+.12*smoothstep(.1,.35,v.y),s); }
  for(int L=0;L<2;L++){ int per=26+L*9; vec2 x=u*float(per); ivec2 i=ivec2(floor(x)); for(int y=-1;y<=1;y++)for(int k=-1;k<=1;k++){ ivec2 q=pm(i+ivec2(k,y),per); if(h1(q,uS+L*7+9)>uP.y*smoothstep(.35,.65,m2)) continue; vec2 e=x-(vec2(i+ivec2(k,y))+h2(q,uS+L*7)); float an=h1(q,uS+L*7+3)*6.28; vec2 n=vec2(cos(an),sin(an)); float s=(1.-smoothstep(.025,.06,abs(dot(e,vec2(-n.y,n.x)))))*step(abs(dot(e,n)),.62); c=mix(c,uC[2]*1.16,s*.75); h=mix(h,h+.10,s); } }
  c*=.90+.20*gr;
#endif
${t > 19 ? M.RECEITAS_MAIS[t] : ''}
 g=max(g,uB*gk);
 // altura e brilho vão juntos no alfa: com uma saída só, a placa não compila duas vezes
 o=vec4(clamp(c,0.,1.),floor(clamp(h,0.,1.)*4095.+.5)+clamp(g,0.,1.)*.98);
}`;
  const NORMAL = `#version 300 es
precision highp float; out vec4 o; uniform sampler2D uX; uniform float uF;
float H(ivec2 p){ ivec2 s=textureSize(uX,0); return floor(texelFetch(uX,ivec2((p.x+s.x)%s.x,(p.y+s.y)%s.y),0).a)/4095.; }
void main(){ ivec2 p=ivec2(gl_FragCoord.xy); float h=H(p); float gx=(H(p+ivec2(1,0))-H(p-ivec2(1,0)))*uF, gy=(H(p+ivec2(0,1))-H(p-ivec2(0,1)))*uF;
 float oc=0.; for(int k=0;k<12;k++){ float a=float(k)*.5236; oc+=max(0.,H(p+ivec2(vec2(cos(a),sin(a))*(k%2==0?5.:11.)))-h); } oc=clamp(1.-oc/12.*2.2,0.,1.);
 vec3 n=normalize(vec3(-gx,-gy,1.)); o=vec4(n.xy*.5+.5,oc,fract(texelFetch(uX,p,0).a)); }`;
  M.RECEITA = RECEITA; M.NORMAL_TEX = NORMAL;
})(window.M);
