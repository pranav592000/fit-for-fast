"""Rebuild fast-bowler spells in men's Tests from Cricsheet files.
Run: python spells.py tests_json.zip ../data/bowler_matches.csv
Same spell = the bowler's next over starts within 3 overs of the last (allows a change of end)."""
import json,zipfile,pandas as pd,numpy as np,sys
R=[];W={}
b=pd.read_csv(sys.argv[2],dtype={'match_id':str});keep=set(zip(b.match_id,b.bowler_id))
z=zipfile.ZipFile(sys.argv[1])
for n in z.namelist():
  if not n.endswith('.json'):continue
  mid=n.split('/')[-1][:-5];m=json.loads(z.read(n));i=m['info'];g=i['gender'];W.setdefault(g,[]).append(i['dates'][0])
  if g!='male':continue
  reg=i['registry']['people']
  for q,inn in enumerate(m['innings']):
    st={};wk=0;faced={}
    for x,o in enumerate(inn.get('overs',[])):
      ds=o['deliveries'];p=reg.get(ds[0]['bowler']);r=w=leg=0;f=[]
      one=len({d['bowler'] for d in ds})==1
      f0=min(faced.get(ds[0]['batter'],0),faced.get(ds[0]['non_striker'],0))
      for d in ds:
        e=d.get('extras',{});r+=d['runs']['batter']+e.get('wides',0)+e.get('noballs',0);leg+=not('wides'in e or 'noballs'in e)
        faced[d['batter']]=faced.get(d['batter'],0)+1
        w+=sum(k['kind'] not in('run out','retired hurt','retired not out','retired out','obstructing the field','timed out') for k in d.get('wickets',[]))
      w0=wk;wk+=sum(len(d.get('wickets',[])) for d in ds)
      if (mid,p) not in keep or not one: continue
      s=st.get(p)
      if s and x-s[0]<=3: s=[x,s[1],s[2]+1]
      else: s=[x,(s[1]+1 if s else 1),1]
      st[p]=s;R.append((mid,q,p,s[1],s[2],x,w0,f0,r,w,leg))
d=pd.DataFrame(R,columns='match inn bowler spell k over wk0 set0 runs wkts legal'.split())
print({g:(len(v),min(v),max(v)) for g,v in W.items()})
S=d.groupby(['match','inn','bowler','spell']).agg(n=('k','max')).reset_index()
print('overs',len(d),'spells',len(S));print(S.n.quantile([0,.1,.25,.5,.75,.9,.95,.99,1]).to_dict())
print('by spell no',S.groupby(S.spell.clip(upper=4)).n.describe(percentiles=[.1,.5,.9]).round(1).to_string());print('share>6 %.3f >8 %.3f >10 %.3f'%tuple((S.n>t).mean() for t in(6,8,10)))
d['kk']=d.k.clip(upper=11)
t=d.groupby('kk').agg(n=('runs','size'),rpo=('runs','mean'),w=('wkts','mean'));t['balls_per_wkt']=6/t.w
# adjust: bowler-innings fixed effects + ball age, wickets down, batter set, spell no
d['g']=d.match+'|'+d.inn.astype(str)+'|'+d.bowler
X=pd.concat([pd.get_dummies(d.kk,prefix='k').drop(columns='k_4'),pd.get_dummies(pd.cut(d.over%80,[-1,5,10,15,20,30,40,60,80]),prefix='a').iloc[:,1:],pd.get_dummies((d.over>=80),prefix='n').iloc[:,1:],pd.get_dummies(d.wk0,prefix='w').iloc[:,1:],pd.get_dummies(pd.cut(d.set0,[-1,5,15,30,60,9999]),prefix='s').iloc[:,1:],pd.get_dummies(d.spell.clip(upper=4),prefix='p').iloc[:,1:]],axis=1).astype(float)
Xd=(X-X.groupby(d.g).transform('mean')).values
mt=pd.factorize(d.match)[0]
XtX=np.linalg.pinv(Xd.T@Xd)
for y in('runs','wkts'):
  yd=(d[y]-d.groupby('g')[y].transform('mean')).values;B=XtX@Xd.T@yd;u=Xd*(yd-Xd@B)[:,None]
  C=np.zeros((mt.max()+1,X.shape[1]));np.add.at(C,mt,u);se=np.sqrt(np.diag(XtX@(C.T@C)@XtX))
  for j,c in enumerate(X.columns):
    if c.startswith('k_'):t.loc[int(c[2:]),['adj_'+y,'lo_'+y,'hi_'+y]]=[B[j],B[j]-1.96*se[j],B[j]+1.96*se[j]]
print(t.round(3).to_string())
for gap in(2,4):
  dd=d.sort_values(['g','over']);br=(dd.groupby('g').over.diff()>gap)|(dd.g!=dd.g.shift());n=dd.groupby(br.cumsum()).size();print('gap',gap,n.quantile([.1,.5,.9,.95]).tolist(),'>8',round((n>8).mean(),3))
