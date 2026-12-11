import re,sys,urllib.request,urllib.parse,html
def opts(defp,name):
    h=urllib.request.urlopen("http://tabnet.datasus.gov.br/cgi/deftohtm.exe?"+defp).read().decode('latin1')
    m=re.search(r'<SELECT[^>]*NAME="'+re.escape(name)+r'"[^>]*>(.*?)</SELECT>',h,re.S|re.I)
    return [(v,html.unescape(t).strip()) for v,t in re.findall(r'<OPTION[^>]*VALUE="([^"]*)"[^>]*>([^<\n]*)',m.group(1),re.I)]
def query(defp,linha,coluna,incr,arquivos,sel):
    data=[('Linha',linha),('Coluna',coluna),('Incremento',incr)]
    data+=[('Arquivos',a) for a in arquivos]
    for k,vs in sel.items():
        for v in vs: data.append((k,v))
    data+=[('formato','prn'),('mostre','Mostra')]
    body='&'.join(urllib.parse.quote(k,safe='/',encoding='latin1')+'='+urllib.parse.quote(v,safe='/',encoding='latin1') for k,v in data).encode()
    r=urllib.request.urlopen(urllib.request.Request("http://tabnet.datasus.gov.br/cgi/tabcgi.exe?"+defp,data=body),timeout=120).read().decode('latin1')
    m=re.search(r'<PRE>(.*?)</PRE>',r,re.S|re.I)
    return html.unescape(m.group(1)) if m else r
