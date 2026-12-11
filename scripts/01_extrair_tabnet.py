"""Extrai do TabNet/DATASUS os óbitos (SIM, CID-10 W78, W79, W80, 0 a 9 anos, 1996-2025) e a população por idade simples (2000-2025).
Uso: python scripts/01_extrair_tabnet.py   (requer acesso a http://tabnet.datasus.gov.br)"""
import sys,os,csv;sys.path.insert(0,os.path.dirname(__file__));import tabnet as tab,pandas as pd
os.makedirs('data/brutos',exist_ok=True)
D='sim/cnv/ext10uf.def';files=['extuf%02d.dbf'%(y%100) for y in range(1996,2026)]
P=lambda r:list(csv.reader([l for l in r.strip().split('\n') if l.startswith('"')],delimiter=';'))
out=[]
for c,cn in {'169':'W78','170':'W79','171':'W80'}.items():
  for a,an in {'1':'<1','2':'1-4','3':'5-9'}.items():
    rows=P(tab.query(D,'Ano_do_Óbito','Região','Óbitos_p/Residênc',files,{'SCategoria_CID10':[c],'SFaixa_Etária':[a]}));h=rows[0]
    for row in rows[1:]:
      if row[0]=='Total':continue
      for k,v in zip(h[1:],row[1:]):
        if k!='Total': out.append(dict(cid=cn,idade=an,ano=int(row[0]),regiao=k,obitos=int(v) if v.strip() not in('-','') else 0))
pd.DataFrame(out).to_csv('data/brutos/sim_obitos_W78_W80_0a9_regiao_ano.csv',index=False)
outs=[]
for col in ['Sexo','Local_ocorrência','Cor/raça','Faixa_Etária','Região','Unidade_da_Federação']:
  for c,cn in {'170':'W79','171':'W80'}.items():
    rows=P(tab.query(D,'Ano_do_Óbito',col,'Óbitos_p/Residênc',files[4:],{'SCategoria_CID10':[c],'SFaixa_Etária':['2','3']}))
    df=pd.DataFrame(rows[1:],columns=rows[0]);df=df[df.iloc[:,0]!='Total'].drop(columns='Total').melt(id_vars=df.columns[0],var_name='cat',value_name='n')
    df.columns=['ano','cat','n'];df['n']=pd.to_numeric(df.n.replace('-','0'));df['var']=col;df['cid']=cn;outs.append(df)
t=pd.concat(outs);t['ano']=t.ano.astype(int);t.to_csv('data/brutos/sim_1a9_W79W80_descritivas.csv',index=False)
DP='ibge/cnv/popsvs2024br.def';o=tab.opts(DP,'SIdade_simples');pf=['pop%02d.dbf'%(y%100) for y in range(2000,2026)]
grp={'<1':[o[1][0]],'1-4':[x[0] for x in o[2:6]],'5-9':[x[0] for x in o[6:11]]};out=[]
for an,vs in grp.items():
  rows=P(tab.query(DP,'Ano','Região','População_residente',pf,{'SIdade_simples':vs}));h=rows[0]
  for row in rows[1:]:
    if row[0]=='Total':continue
    for k,v in zip(h[1:],row[1:]):
      if k!='Total': out.append(dict(idade=an,ano=int(row[0]),regiao=k,pop=int(v)))
pd.DataFrame(out).to_csv('data/brutos/pop_0a9_regiao_ano_2000_2025.csv',index=False)
rows=P(tab.query(DP,'Unidade_da_Federação','Ano','População_residente',['pop%02d.dbf'%y for y in range(21,26)],{'SIdade_simples':[x[0] for x in o[2:11]]}))
pd.DataFrame(rows[1:],columns=rows[0]).to_csv('data/brutos/pop_1a9_UF_2021_2025.csv',index=False)
print('ok')
