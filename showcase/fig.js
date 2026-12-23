// A jointed bowler drawn from the side. Angles in degrees: 0 hangs down, positive swings towards the batter.
// hip = {lean, head}, legs a (front) and b (back) = [thigh, shin], arms w (bowling) and g (front) = [upper, fore]
const POSES=[
 // t(s) lean  a:front leg   b:back leg   w:bowling arm  g:front arm  air  lock
 [0.00, 13, 52,-22, -30,-78,  -48,28,   42,118, 6,''],
 [0.17, 14, 12,-6,  4,-88,   -8,68,   -4,84, 0,'a'],
 [0.34, 13,-30,-78, 52,-22,   42,118, -48,28, 6,''],
 [0.51, 14, 4,-88,  12,-6,  -4,84,   -8,68, 0,'b'],
 [0.68, 13, 52,-22, -30,-78,  -48,28,   42,118, 6,''],
 [0.85, 14, 12,-6,  4,-88,   -8,68,   -4,84, 0,'a'],
 [1.02, 13,-30,-78, 52,-22,   42,118, -48,28, 6,''],
 [1.19, 14, 4,-88,  12,-6,  -4,84,   -8,68, 0,'b'],
 [1.40,  2, 66,-24, -22,-62,  52,138,  88,158, 20,''],
 [1.62, -9, 60,-4,   4,-34,  34,120,  152,168, 16,''],
 [1.80,-14, 40,10,   6,-20,  -4,16,   158,166, 0,'b'],
 [1.98, -9, 46,34,  -22,-46, -70,-66,  112,122, 0,'b'],
 [2.10,  0, 36,31,  -34,-66, -118,-116, 62,70, 0,'a'],
 [2.24, 17, 24,20,  -44,-84, -186,-186, 4,40, 0,'a'],
 [2.38, 42, 12,8,   -36,-104,-262,-256,-48,-14, 0,'a'],
 [2.56, 54,  2,-14,  14,-84, -334,-318,-66,-42, 0,'a'],
 [2.76, 36,-20,-52,  50,-6, -350,-318,-30,10, 0,'a'],
 [2.96, 20,-34,-80,  34,14, -340,-292,  4,60, 0,'b'],
 [3.16, 12,  8,-70,  2,-6,  -368,-318, 28,74, 0,'b'],
 [3.36,  6,  8,2,   -8,-16, -364,-350,  8,20, 0,'b']];
const LEN={torso:52,neck:9,head:12,thigh:44,shin:44,up:30,fore:30,foot:15};
const STAND=[0,3,9,5,-9,-7,-14,24,16,34],HANDS=[0,22,14,6,-8,-14,24,40,30,44];
const D=Math.PI/180,pt=(p,a,l)=>[p[0]+Math.sin(a*D)*l,p[1]+Math.cos(a*D)*l];
const cr=(a,b,c,d,u)=>.5*(2*b+(c-a)*u+(2*a-5*b+4*c-d)*u*u+(3*b-a-3*c+d)*u**3);
function poseAt(t){let i=0;while(i<POSES.length-2&&POSES[i+1][0]<=t)i++;
 const q=k=>POSES[Math.max(0,Math.min(POSES.length-1,k))],A=q(i-1),B=q(i),C=q(i+1),E=q(i+2),u=Math.max(0,Math.min(1,(t-B[0])/(C[0]-B[0])));
 const r=[t];for(let j=1;j<11;j++)r[j]=cr(A[j],B[j],C[j],E[j],u);r[10]=Math.max(0,r[10]);return r}
const footOff=(r,k)=>{const j=k=='a'?2:4,n=pt([0,0],r[j],LEN.thigh);return pt(n,r[j+1],LEN.shin)};
// Walk through the action once so that a planted foot never slides.
const PATH=[0];{const dt=.004;let x=0;for(let t=0;t<3.36;t+=dt){const r=poseAt(t),s=poseAt(t+dt),a=footOff(r,'a'),b=footOff(r,'b'),k=a[1]>b[1]?'a':'b';
 let v=(footOff(r,k)[0]-footOff(s,k)[0])/dt;if(r[10]>1.5||v<0)v=t<1.7?Math.max(v,240):Math.max(0,v);x+=Math.min(v,330)*dt;PATH.push(x)}}
const hipX=t=>PATH[Math.max(0,Math.min(PATH.length-1,Math.round(t/.004)))];
// Returns every joint for a pose with the hip at x and the ground at y=0.
function joints(r,x){const a=footOff(r,'a'),b=footOff(r,'b'),hy=-Math.max(a[1],b[1])-r[10]-4,H=[x,hy];
 const S=pt(H,180-r[1],LEN.torso),N=pt(S,180-r[1]*.55,LEN.neck+LEN.head-2),L=(s,p,q,l,m)=>{const e=pt(s,p,l);return[s,e,pt(e,q,m)]};
 const A=L([x+2,hy],r[2],r[3],LEN.thigh,LEN.shin),B=L([x-2,hy],r[4],r[5],LEN.thigh,LEN.shin),W=L(S,r[6],r[7],LEN.up,LEN.fore),G=L(S,r[8],r[9],LEN.up,LEN.fore);
 return{H,S,N,A,B,W,G,sa:r[3],sb:r[5],lean:r[1]}}
const f1=v=>v.toFixed(1),limb=(a,b,wa,wb,c)=>{const d=Math.atan2(b[1]-a[1],b[0]-a[0]),n=d+Math.PI/2,o=(p,w,s)=>f1(p[0]+Math.cos(n)*w*s)+','+f1(p[1]+Math.sin(n)*w*s);
 return`<path d="M${o(a,wa,1)}L${o(b,wb,1)}A${wb},${wb} 0 0 0 ${o(b,wb,-1)}L${o(a,wa,-1)}A${wa},${wa} 0 0 0 ${o(a,wa,1)}Z" fill="${c}"/>`};
const PAL={kit:'#fff',shade:'#dccfcb',far:'#c5b3b0',skin:'#8a5136',skin2:'#6f3f2a',hair:'#1c1214',shoe:'#fff',sole:'#1c1214',ball:'#d11f36'};
function man(r,x,o={}){const c={...PAL,...o.pal},j=joints(r,x),edge=q=>`<g stroke="${c.shade}" stroke-width="1.3">${q}</g>`;let s='';
 const shoe=(p,sh,col)=>{const lift=Math.max(-70,Math.min(25,sh*.75));return`<g transform="translate(${f1(p[0])},${f1(p[1])}) rotate(${f1(-lift)})"><path d="M-6,-6H3Q6,-2 14,0Q16,4 13,5H-6Q-8,0 -6,-6Z" fill="${col}"/><path d="M-7,3.4H14.4V5.6H-7Z" fill="${c.sole}"/></g>`};
 const leg=(l,sh,k)=>limb(l[0],l[1],10.5,7.6,k)+limb(l[1],l[2],7.8,5.6,k)+shoe(l[2],sh,k);
 const arm=(l,k,sk)=>limb(l[1],l[2],4.6,3.4,sk)+limb(l[0],l[1],7,6,k)+`<circle cx="${f1(l[2][0])}" cy="${f1(l[2][1])}" r="4.2" fill="${sk}"/>`;
 // The right-arm bowler faces the viewer's right: the bowling side is nearest the viewer.
 s+=arm(j.G,c.far,c.skin2)+leg(j.A,j.sa,c.shade);
 s+=edge(leg(j.B,j.sb,c.kit));
 s+=limb(j.H,j.S,11,13.5,c.kit)+limb([j.H[0]-1,j.H[1]-2],[j.H[0]+1,j.H[1]-2],10.8,10.8,c.kit);
 const T=pt(j.H,180-j.lean,LEN.torso*.5);
 s+=limb(j.S,j.N,5.5,5.5,c.skin2);
 const hr=f1(j.lean*.45);
 s+=`<g transform="translate(${f1(j.N[0])},${f1(j.N[1])}) rotate(${hr})"><path d="M-9,-6Q-9,-12 0,-12.5Q9,-12 10,-4L12.6,1.5L10,3Q10,10 4,11.5Q-4,11 -8,5Z" fill="${c.skin}"/><path d="M-10.5,3Q-14,-13 0,-15Q10,-15 10.5,-6Q3,-9 -2,-5Q-3,1 -5,2Q-6,7 -10.5,3Z" fill="${c.hair}"/></g>`;
 s+=limb(j.W[1],j.W[2],4.6,3.4,c.skin)+edge(limb(j.W[0],j.W[1],7,6,c.kit))+`<circle cx="${f1(j.W[2][0])}" cy="${f1(j.W[2][1])}" r="4.2" fill="${c.skin}"/>`;
 if(o.ball!==false){const h=j.W[2],b=pt(h,Math.atan2(h[0]-j.W[1][0],h[1]-j.W[1][1])/D,5);s+=ballAt(b[0],b[1],4.6,0,c.ball)}
 return s}
const ballAt=(x,y,r,a=0,c='#d11f36')=>`<g transform="translate(${f1(x)},${f1(y)}) rotate(${f1(a)})"><circle r="${r}" fill="${c}"/><path d="M${-r*.35},${-r*.92}Q${r*.35},0 ${-r*.35},${r*.92}" fill="none" stroke="#fff" stroke-width="${r*.2}"/></g>`;
