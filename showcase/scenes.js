// Scenes shared by the web page and the PDF. Each returns SVG markup for one moment in time.
const LAND=2.0,LANDX=(()=>{const r=poseAt(2.1);return hipX(2.1)+footOff(r,'a')[0]})(),STRIDE=hipX(.68)-hipX(0);
const RUN=.68,STEPS=[['Run-up',.34],['Gather',1.62],['Landing',2.04],['Release',2.24],['Finish',2.6]];
const bigBall=(x,y,r)=>{let s=`<circle cx="${x}" cy="${y}" r="${r}" fill="#a9152c"/><path d="M${x-r*.2},${y-r*.98}Q${x+r*.34},${y} ${x-r*.2},${y+r*.98}" fill="none" stroke="#c9364a" stroke-width="${r*.02}"/>`;
 for(let i=1;i<24;i++){const u=i/24,q=(a,b,c)=>(1-u)**2*a+2*u*(1-u)*b+u*u*c,X=q(x-r*.2,x+r*.34,x-r*.2),Y=q(y-r*.98,y,y+r*.98);for(const d of[-1,1])s+=`<path d="M${f1(X+d*r*.035)},${f1(Y)}l${f1(d*r*.07)},${f1(-r*.03)}" stroke="#e58a95" stroke-width="${r*.014}" stroke-linecap="round"/>`}return s};
const ground=(W,y,H)=>`<rect x="0" y="${y}" width="${W}" height="${H-y}" fill="#e3c28c"/><rect x="0" y="${y+16}" width="${W}" height="${H-y-16}" fill="#d3ac70"/>`;
const stumps=(x,y)=>[0,9,18].map(d=>`<rect x="${x+d}" y="${y-67}" width="4" height="67" rx="1.5" fill="#f3dcae"/>`).join('')+`<path d="M${x},${y-68}h10M${x+12},${y-68}h10" stroke="#fff" stroke-width="2.6" stroke-linecap="round"/>`;
// Hero: t is action time; negative t repeats the running stride.
function hero(W,H,t,cx=.5){const g=H-40,X=W*cx,n=t<0?Math.ceil(-t/RUN):0,tt=t+n*RUN,r=poseAt(Math.min(tt,3.35)),x=X-LANDX+hipX(tt)-n*STRIDE;
 let s=bigBall(X+30,g-104,140)+ground(W,g,H)+stumps(X-124,g+1)+`<path d="M${X+9},${g+2}l-26,34" stroke="#fff" stroke-width="5"/>`;
 const k=(t-LAND)/.3;if(k>0&&k<1)for(const d of[0,.25,.5]){const q=k-d;if(q>0)s+=`<ellipse cx="${X}" cy="${g+7}" rx="${f1(14+q*90)}" ry="${f1(3+q*13)}" fill="none" stroke="#8e1022" stroke-width="${f1(3.2*(1-q))}" opacity="${f1(1-q)}"/>`}
 const lift=Math.max(0,r[10]);s+=`<ellipse cx="${f1(x+4)}" cy="${g+6}" rx="${f1(46-lift*.6)}" ry="4" fill="#a9824a" opacity=".55"/>`;
 const REL=2.24,held=t<REL;s+=`<g transform="translate(0,${g+4})">${man(r,x,{ball:held})}</g>`;
 if(!held){const j=joints(poseAt(REL),X-LANDX+hipX(REL)).W[2],q=t-REL;if(q<1)s+=ballAt(j[0]+q*1500,g+4+j[1]-3+q*110+q*q*260,4.8,q*2400)}
 if(t>1.99&&t<2.24){const o=Math.min(1,(t-1.99)/.03,(2.24-t)/.03);s+=`<g opacity="${f1(o)}" fill="#fff" style="font:800 15px Archivo,sans-serif" transform="translate(${X+Math.min(96,W*(1-cx)-92)},${g-44})"><text style="font-size:27px">6.7×</text><text y="17" style="font-size:12.5px;font-weight:600">body weight</text></g>`}
 return s}
// 26 balls a row, so the 234 level is exactly nine full rows.
const DAYS=[['26 Dec',135],['27 Dec',40],['28 Dec',48],['29 Dec',104]],TOTAL=327;
function dots(W,n){const c=W/26,R=13,H=R*c;let s='';for(let i=0;i<TOTAL;i++){const x=(i%26+.5)*c,y=H-(Math.floor(i/26)+.5)*c,on=i<n;s+=`<circle cx="${f1(x)}" cy="${f1(y)}" r="${f1(c*.38)}" fill="${on?(i<234?'var(--dot)':'var(--over)'):'var(--off)'}"/>`}
 const y=H-9*c;return{H,s:s+`<path d="M0,${f1(y)}H${W}" stroke="var(--ink)" stroke-width="2"/>`}}
// Share of men's Test spells by length, 36,354 spells.
const SPELL=[5.46,11.91,18.15,20.47,17.37,11.53,6.88,3.73,1.87,1.17,1.46];
function spells(W,H,o){const L=2,b=(W-L*2)/11,B=H-24,y=v=>B-(B-54)*v/20.47;let s='';
 SPELL.forEach((v,i)=>{const x=L+i*b,c=i>1&&i<6?'var(--dot)':i>5?'var(--over)':'var(--off2)';s+=`<rect x="${f1(x+b*.1)}" y="${f1(y(v))}" width="${f1(b*.8)}" height="${f1(B-y(v))}" rx="3" fill="${c}"/><text x="${f1(x+b/2)}" y="${H-6}" text-anchor="middle">${i<10?i+1:'11+'}</text>`});
 const i=Math.min(10,Math.floor(o)),u=Math.min(1,(o-i)*1.25),a=y(SPELL[i])-9,z=y(SPELL[Math.min(10,i+1)])-9,bx=L+(i+.5+(i<10?u:0))*b,by=a+(z-a)*u-Math.sin(Math.PI*u)*20;
 s+=`<text x="${f1(L+4*b)}" y="14" text-anchor="middle">Plan for these</text><text x="${f1(L+11*b)}" y="${f1(y(6.88)-38)}" text-anchor="end">Check from the 7th</text>`;
 return s+ballAt(bx,i<10?by:a,9,o*200)}
// Recovery: one loop is bowl, wait, bowl.
function recover(W,H,p){const g=H-26,k=Math.min(H/190,W/440),c=[W/6,W/2,W*5/6],a=p<1/3?0:p<2/3?1:2,u=(p*3)%1;
 let s=`<rect width="${W}" height="${H}" fill="#8e1022"/><circle cx="${c[1]}" cy="${g-90*k}" r="${84*k}" fill="#a9152c"/>`+ground(W,g,H);
 const fig=(x,t,ball)=>`<g transform="translate(${f1(x)},${g+4}) scale(${f1(k*.86*100)/100})">${man(poseAt(t),0,{ball})}</g>`;
 const act=q=>1.35+q*1.25;
 s+=`<g opacity="${a==0?1:.45}">${fig(c[0]-8,a==0?act(u):1.98,a==0?act(u)<2.24:true)}</g>`;
 const m=a==0?0:a==1?u:1,R=30*k,cx=c[1]+34*k,cy=g-118*k,an=m*300*D,ex=cx+Math.sin(an)*R,ey=cy-Math.cos(an)*R;
 s+=`<g opacity="${a==1?1:.6}"><g transform="translate(${f1(c[1]-34*k)},${g+4}) scale(${(k*.86).toFixed(3)})">${man(REST,0,{ball:false})}<g transform="translate(35,-99)"><rect x="-4" y="-12" width="8" height="17" rx="2" fill="#dfeff5"/><rect x="-2.5" y="-16" width="5" height="4" fill="#d11f36"/></g></g>
 <circle cx="${f1(cx)}" cy="${f1(cy)}" r="${f1(R+5*k)}" fill="#fff"/><path d="M${f1(cx)},${f1(cy)}V${f1(cy-R)}A${f1(R)},${f1(R)} 0 ${an>Math.PI?1:0} 1 ${f1(ex)},${f1(ey)}Z" fill="#e3c28c"/>${[...Array(12)].map((_,i)=>`<path d="M${f1(cx+Math.sin(i*30*D)*R*.86)},${f1(cy-Math.cos(i*30*D)*R*.86)}L${f1(cx+Math.sin(i*30*D)*R)},${f1(cy-Math.cos(i*30*D)*R)}" stroke="#1c1214" stroke-width="${1.6*k}"/>`).join('')}<path d="M${f1(cx)},${f1(cy)}L${f1(cx+(ex-cx)*.8)},${f1(cy+(ey-cy)*.8)}" stroke="#d11f36" stroke-width="${3*k}" stroke-linecap="round"/><circle cx="${f1(cx)}" cy="${f1(cy)}" r="${3*k}" fill="#1c1214"/></g>`;
 return s+`<g opacity="${a==2?1:.45}">${fig(c[2]-8,a==2?act(u):1.98,a==2?act(u)<2.24:true)}</g>`}
const REST=[0,2,4,2,-4,-5,34,128,-6,6,0];
// Overs in one bowling innings, men's Tests: [low, middle, high] by how long the opposition bats.
const PLAN={1:[[6,13,19],[12,21,27],[18,27,34]],2:[[3,10,17],[9,17,24],[13,25,34]]},BATS=['Up to 80','80 to 120','Over 120'];
const AGES=[['Under 23',69],['23 to 24',71],['25 to 29',74],['30 and over',79]];
const WEEKS=['Build and check the data tables','Calculate the measures in SQL','Answer the main questions','Build the dashboard','Add the pre-match planner','Add the spell and recovery guides','Write the coach report and prepare the code'];
