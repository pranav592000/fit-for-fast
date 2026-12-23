# Gaps between spells and results on return. Run: python returns.py tests_json.zip ../data/bowler_matches.csv
import re,sys,json,zipfile,pandas as pd,numpy as np
src=open(__import__('os').path.join(__import__('os').path.dirname(__file__),'spells.py')).read().split("print({g:")[0]
exec(src)
z=zipfile.ZipFile(sys.argv[1]);ks=set();dk=set()
for n in [x for x in z.namelist() if x.endswith('.json')][-60:]:
  m=json.loads(z.read(n));ks|=set(m['info'])|set(m['meta']);dk|={k for i in m['innings'] for o in i.get('overs',[]) for q in o['deliveries'] for k in q}|{k for i in m['innings'] for o in i.get('overs',[]) for k in o}
print('info keys',sorted(ks),'\ndelivery',sorted(dk))
d=d.sort_values(['match','inn','bowler','over']);d['g']=d.match+'|'+d.inn.astype(str)+'|'+d.bowler
S=d.groupby(['g','spell']).agg(s=('over','min'),e=('over','max'),n=('k','max'),fb=('over','size')).reset_index()
S['gap']=S.s-S.groupby('g').e.shift()-1;S['prev']=S.groupby('g').n.shift()
G=S.dropna(subset=['gap']);print('returns',len(G),G.gap.quantile([.1,.25,.5,.75,.9]).to_dict())
b1=[2,7,11,16,24,40,999];lab=['3-7','8-11','12-16','17-24','25-40','41+']
G=G.assign(gb=pd.cut(G.gap,b1,labels=lab),pb=pd.cut(G.prev,[0,2,4,6,99],labels=['1-2','3-4','5-6','7+']))
print(G.groupby('gb').n.agg(['size','median',lambda s:s.quantile(.25),lambda s:s.quantile(.75)]).to_string())
print(G.groupby('pb').agg(size=('n','size'),gapmed=('gap','median'),nextmed=('n','median')).to_string())
d=d.merge(G[['g','spell','gb','pb','gap']],on=['g','spell'],how='left')
# outcome in first 4 overs of a returning spell, by gap, vs same bowler-innings, adjusted
x=d[(d.k<=4)&d.gb.notna()].copy()
print(x.groupby('gb').agg(n=('runs','size'),rpo=('runs','mean'),w=('wkts','mean')).round(3).to_string())
D=lambda s,p:pd.get_dummies(s,prefix=p).iloc[:,1:]
def fit(x,main,base):
  M=pd.get_dummies(x[main].astype(str),prefix='M').drop(columns='M_'+base)
  X=pd.concat([M,D(pd.cut(x.over%80,[-1,5,10,15,20,30,40,60,80]),'a'),D(x.over>=80,'n'),D(x.wk0,'w'),D(pd.cut(x.set0,[-1,5,15,30,60,9999]),'s'),D(x.k,'k') if x.k.nunique()>1 else M.iloc[:,:0],D(x.over//20,'t')],axis=1).astype(float)
  Xd=(X-X.groupby(x.g).transform('mean')).values;P=np.linalg.pinv(Xd.T@Xd);mt=pd.factorize(x.match)[0]
  for y in('runs','wkts'):
    yd=(x[y]-x.groupby('g')[y].transform('mean')).values;B=P@Xd.T@yd;u=Xd*(yd-Xd@B)[:,None];C=np.zeros((mt.max()+1,X.shape[1]));np.add.at(C,mt,u);se=np.sqrt(np.diag(P@(C.T@C)@P))
    print(main,y,{c:(round(B[i],3),round(B[i]-1.96*se[i],3),round(B[i]+1.96*se[i],3)) for i,c in enumerate(X.columns) if c.startswith('M_')})
fit(x,'gb','12-16'); fit(x,'pb','3-4')
# over-by-over inside returning spells
r=d[d.gb.notna()].copy();r['kk']=r.k.clip(upper=8).astype(str);r['k0']=r.k;r['k']=1;fit(r,'kk','4')
# short gap after long previous spell
q=x[x['pb'].isin(['5-6','7+'])];print('after 5+ overs, n',len(q));fit(q,'gb','12-16')
