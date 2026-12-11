import pandas as pd,numpy as np,itertools,statsmodels.api as sm
from scipy.stats import t as T
d=pd.read_csv('data/brutos/sim_obitos_W78_W80_0a9_regiao_ano.csv');p=pd.read_csv('data/brutos/pop_0a9_regiao_ano_2000_2025.csv')
d=d[d.ano.between(2000,2025)];p=p[p.ano<=2025]
def jp(y,x,maxk=3,minseg=3):
    ly=np.log(y);n=len(x);best=None
    for k in range(maxk+1):
        for cps in itertools.combinations(tuple(x[minseg-1:n-minseg]),k):
            if any(b-a<minseg for a,b in zip((x[0]-1,)+cps,cps+(x[-1]+1,))):continue
            X=np.column_stack([np.ones(n),x]+[np.clip(x-c,0,None) for c in cps])
            f=sm.OLS(ly,X).fit();bic=n*np.log(f.ssr/n)+(2*k+2)*np.log(n)
            if best is None or bic<best[0]:best=(bic,cps,f)
    bic,cps,f=best;cov=np.asarray(f.cov_params())[1:,1:];q=T.ppf(.975,f.df_resid);k=len(cps)
    L=np.tril(np.ones((k+1,k+1)));sl=L@f.params[1:];V=L@cov@L.T
    edges=(x[0],)+cps+(x[-1],);segs=[]
    for i in range(k+1):
        se=np.sqrt(V[i,i]);segs.append((edges[i],edges[i+1],100*(np.exp(sl[i])-1),100*(np.exp(sl[i]-q*se)-1),100*(np.exp(sl[i]+q*se)-1),2*(1-T.cdf(abs(sl[i]/se),f.df_resid))))
    w=np.array([edges[i+1]-edges[i] for i in range(k+1)],float);w/=w.sum()
    b=w@sl;se=np.sqrt(w@V@w)
    aapc=(100*(np.exp(b)-1),100*(np.exp(b-q*se)-1),100*(np.exp(b+q*se)-1))
    return segs,aapc
def serie(cids,ids,reg=None):
    a=d[d.cid.isin(cids)&d.idade.isin(ids)];b=p[p.idade.isin(ids)]
    if reg:a=a[a.regiao==reg];b=b[b.regiao==reg]
    o=a.groupby('ano').obitos.sum().reindex(range(2000,2026),fill_value=0);q=b.groupby('ano')['pop'].sum()
    return o,o/q*1e5
f=lambda v:f'{v:.1f}'.replace('.',',').replace('-','−')
rows=[];sens=[]
specs=[('Brasil, 1–9 anos (W79+W80)',['W79','W80'],['1-4','5-9'],None),('W79 – alimento',['W79'],['1-4','5-9'],None),('W80 – outros objetos',['W80'],['1-4','5-9'],None),
('1–4 anos',['W79','W80'],['1-4'],None),('5–9 anos',['W79','W80'],['5-9'],None)]
for r in sorted(d.regiao.unique()): specs.append((r[2:],['W79','W80'],['1-4','5-9'],r))
specs+= [('Sensibilidade: menores de 1 ano (W79+W80)',['W79','W80'],['<1'],None),('Sensibilidade: 1–9 anos com W78',['W78','W79','W80'],['1-4','5-9'],None)]
for nome,c,i,r in specs:
    o,tx=serie(c,i,r);y=tx.values.copy();y[y<=0]=tx[tx>0].min()/2
    segs,a=jp(y,np.arange(2000,2026),maxk=1 if r else 3)
    segtxt='; '.join(f'{s0}–{s1}: {f(apc)} ({f(lo)} a {f(hi)}){"*" if pv<.05 else ""}' for s0,s1,apc,lo,hi,pv in segs)
    rows.append(dict(Serie=nome,Obitos=int(o.sum()),Taxa_2000=f'{tx.iloc[0]:.2f}'.replace('.',','),Taxa_2025=f'{tx.iloc[-1]:.2f}'.replace('.',','),Segmentos_APC=segtxt,AAPC=f'{f(a[0])} ({f(a[1])} a {f(a[2])})'))
t=pd.DataFrame(rows);t.to_csv('resultados/tabelas/Tabela2_joinpoint.csv',index=False);pd.set_option('display.width',250);print(t.to_string())
