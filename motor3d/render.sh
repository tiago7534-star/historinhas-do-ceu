# bash render.sh pt,en   -> renderiza tudo em blocos (duas filas). Pode ser chamado de novo: pula o que já ficou pronto.
L=${1:-pt,en}; bash servidor.sh; python3 - <<'P'
import json
T=next(iter(json.load(open('tl.json')).values()));N=round(T['total']*24);c=[round(x['ini']*24) for x in T['cenas']]+[N];n=len(c)-1;B=[f"{c[i]} {c[min(n,i+4)]}" for i in range(0,n,4)]
open('fila.txt','w').write("\n".join(B)+"\n")
P
fila(){ while read a z; do mkdir "tr_$a" 2>/dev/null || continue; for te in 1 2 3; do node filma.mjs bloco $a $z $L </dev/null > lb_$a.txt 2>&1; grep -q FIM lb_$a.txt && echo ok > ok_$a && break; done; done < fila.txt; }
fila & fila & wait; echo TERMINOU > render_fim.txt
