import pandas as pd,matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
d=pd.read_csv('data/brutos/sim_obitos_W78_W80_0a9_regiao_ano.csv');p=pd.read_csv('data/brutos/pop_0a9_regiao_ano_2000_2025.csv')
d=d[d.ano.between(2000,2025)]
fig,ax=plt.subplots(1,2,figsize=(11,4.2))
for ids,lab,c,m in [(['1-4','5-9'],'1–9 anos','black','o'),(['1-4'],'1–4 anos','#1f5fa8','s'),(['5-9'],'5–9 anos','#d1762a','^')]:
  o=d[d.cid.isin(['W79','W80'])&d.idade.isin(ids)].groupby('ano').obitos.sum().reindex(range(2000,2026),fill_value=0);q=p[p.idade.isin(ids)].groupby('ano')['pop'].sum()
  ax[0].plot(o.index,o/q*1e5,marker=m,ms=3.5,label=lab,color=c,lw=1.4)
ax[0].set_title('A) Taxa de mortalidade (W79+W80)',loc='left',fontsize=11);ax[0].set_ylabel('Óbitos por 100 mil crianças');ax[0].legend(frameon=False)
for cid,c,m,l in [('W79','#1f5fa8','o','W79 – alimento'),('W80','#d1762a','^','W80 – outros objetos')]:
  o=d[(d.cid==cid)&d.idade.isin(['1-4','5-9'])].groupby('ano').obitos.sum().reindex(range(2000,2026),fill_value=0);q=p[p.idade.isin(['1-4','5-9'])].groupby('ano')['pop'].sum()
  ax[1].plot(o.index,o/q*1e5,marker=m,ms=3.5,label=l,color=c,lw=1.4)
ax[1].set_title('B) Taxa por causa, 1–9 anos',loc='left',fontsize=11);ax[1].set_ylabel('Óbitos por 100 mil crianças');ax[1].legend(frameon=False)
for a in ax:a.spines[['top','right']].set_visible(False);a.set_xlabel('Ano');a.axvspan(2024.5,2025.5,color='0.92',zorder=0);a.set_xticks(range(2000,2026,5));a.set_ylim(bottom=0)
plt.tight_layout();plt.savefig('resultados/figuras/Figura1.pdf');plt.savefig('resultados/figuras/Figura1.png',dpi=300)
