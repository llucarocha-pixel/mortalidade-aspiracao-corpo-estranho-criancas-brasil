import pandas as pd,numpy as np,json,matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
from matplotlib.patches import Polygon;from matplotlib.collections import PatchCollection
from scipy.stats import chi2_contingency
t=pd.read_csv('data/brutos/sim_1a9_W79W80_descritivas.csv');t=t[t.ano.between(2000,2025)]
t['per']=np.where(t.ano<=2020,'2000–2020','2021–2025')
rec={'Sexo':{'Masc':'Masculino','Fem':'Feminino'},'Faixa_Etária':{'1 a 4 anos':'1–4 anos','5 a 9 anos':'5–9 anos'},
 'Local_ocorrência':{'Hospital':'Hospital','Outro estabelecimento de saúde':'Outro estabelecimento de saúde','Domicílio':'Domicílio','Via pública':'Via pública/outros','Outros':'Via pública/outros','Ignorado':'Ignorado'},
 'Cor/raça':{'Branca':'Branca','Parda':'Parda/preta','Preta':'Parda/preta','Indígena':'Indígena/amarela','Amarela':'Indígena/amarela','Ignorado':'Ignorado'},
 'Região':{r:r[2:] for r in t[t['var']=='Região'].cat.unique()}}
nomes={'Sexo':'Sexo','Faixa_Etária':'Faixa etária','Local_ocorrência':'Local do óbito','Cor/raça':'Raça/cor','Região':'Região de residência'}
rows=[];rows_cid=[]
for v,m in rec.items():
  s=t[t['var']==v].copy();s['c']=s.cat.map(m);s=s.dropna(subset=['c'])
  # tabela por período, W79+W80
  ct=s.groupby(['c','per']).n.sum().unstack().fillna(0)
  ct['Total']=ct.sum(1);order=list(dict.fromkeys(m.values()))
  ct=ct.reindex([o for o in order if o in ct.index])
  test=ct.drop(index=[i for i in ct.index if i=='Ignorado'])[['2000–2020','2021–2025']]
  p=chi2_contingency(test.values)[1]
  rows.append([nomes[v],'','','',f'{p:.3f}' if p>=0.001 else '<0,001'])
  for c,r in ct.iterrows():
    rows.append(['  '+c]+[f'{int(r[k])} ({100*r[k]/ct[k].sum():.1f})'.replace('.',',') for k in ['2000–2020','2021–2025','Total']]+[''])
tot=t[t['var']=='Sexo'].groupby('per').n.sum()
cid=t[t['var']=='Sexo'].groupby(['cid','per']).n.sum().unstack()
hdr=['Característica',f'2000–2020 (n={tot["2000–2020"]})',f'2021–2025 (n={tot["2021–2025"]})',f'Total (n={tot.sum()})','p*']
ct=cid.copy();ct['Total']=ct.sum(1);p=chi2_contingency(cid.values)[1]
cidrows=[['Causa (CID-10)','','','',f'{p:.3f}' if p>=0.001 else '<0,001']]+[['  '+{'W79':'W79 – alimento','W80':'W80 – outros objetos'}[c]]+[f'{int(r[k])} ({100*r[k]/ct[k].sum():.1f})'.replace('.',',') for k in ['2000–2020','2021–2025','Total']]+[''] for c,r in ct.iterrows()]
T=pd.DataFrame(cidrows+rows,columns=hdr);T.to_csv('resultados/tabelas/Tabela1.csv',index=False);print(T.to_string(index=False))
# mapa UF 2021-2025
pop=pd.read_csv('data/brutos/pop_1a9_UF_2021_2025.csv');pop['cod']=pop.iloc[:,0].str[:2];pop['pop']=pop[['2021','2022','2023','2024','2025']].sum(1)
u=t[(t['var']=='Unidade_da_Federação')&(t.ano>=2021)].groupby('cat').n.sum()
g=json.load(open('data/geo/br_uf.geojson'));sig={f['properties']['codigo_ibg']:f['properties']['sigla'] for f in g['features']}
pop['sigla']=pop.cod.map(sig);pop=pop.dropna(subset=['sigla']).set_index('sigla')
pop['obitos']=u.reindex(pop.index).fillna(0);pop['taxa']=pop.obitos/pop['pop']*1e5
pop[['obitos','pop','taxa']].sort_values('taxa',ascending=False).round(3).to_csv('resultados/tabelas/TabelaS1_UF_2021_2025.csv');print(pop[['obitos','taxa']].sort_values('taxa',ascending=False).round(2).to_string())
fig,ax=plt.subplots(figsize=(7,7));cm=plt.cm.Blues;vmax=np.ceil(pop.taxa.max()*10)/10;norm=plt.Normalize(0,vmax)
for f in g['features']:
  s=f['properties']['sigla'];geo=f['geometry'];polys=geo['coordinates'] if geo['type']=='MultiPolygon' else [geo['coordinates']]
  for poly in polys: ax.add_patch(Polygon(poly[0],closed=True,fc=cm(norm(pop.taxa[s])),ec='white',lw=.6))
  xs=np.array([pt for poly in polys for pt in poly[0]]);ax.text(xs[:,0].mean(),xs[:,1].mean(),s,ha='center',va='center',fontsize=7,color='black' if pop.taxa[s]<vmax*.6 else 'white')
ax.autoscale();ax.set_aspect('equal');ax.axis('off')
sm=plt.cm.ScalarMappable(norm=norm,cmap=cm);cb=plt.colorbar(sm,ax=ax,shrink=.5,pad=.01);cb.set_label('Óbitos por 100 mil crianças de 1–9 anos')


plt.savefig('resultados/figuras/Figura2.png',dpi=300,bbox_inches='tight');plt.savefig('resultados/figuras/Figura2.pdf',bbox_inches='tight')
