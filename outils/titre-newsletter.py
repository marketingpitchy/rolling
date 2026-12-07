import sys
def hx(c): return tuple(int(c[i:i+2],16) for i in (1,3,5))
def mix(stops,t):
    for (p0,c0),(p1,c1) in zip(stops,stops[1:]):
        if t<=p1:
            u=(t-p0)/(p1-p0); a,b=hx(c0),hx(c1)
            return '#%02X%02X%02X'%tuple(round(a[k]+(b[k]-a[k])*u) for k in range(3))
    return stops[-1][1]
CLAIR=[(0,'#5B3BEA'),(.42,'#6F3FD6'),(1,'#C94A1E')]
SOMBRE=[(0,'#C9BBFF'),(.45,'#EBB0F2'),(1,'#FFA27A')]
txt="avec une longueur d’avance ?"
# groupes : chaque lettre, l'espace reste avec la lettre précédente
groupes=[]
for ch in txt:
    if ch in '  ' and groupes: groupes[-1]+=ch
    else: groupes.append(ch)
n=len(groupes)
spans=[];css=[];ogsc=[]
for i,g in enumerate(groupes):
    t=i/(n-1)
    c,d=mix(CLAIR,t),mix(SOMBRE,t)
    spans.append(f'<span class="rlt-{i+1}" style="color:{c};">{g}</span>')
    css.append(f'.rlt-{i+1}{{color:{d}!important}}')
    ogsc.append(f'[data-ogsc] .rlt-{i+1}{{color:{d}!important}}')
police="'Bricolage Grotesque', Arial, Helvetica, sans-serif"
html=f'''<style>
@import url('https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,700&display=swap');
@media screen and (max-width:480px){{.rlt-titre{{font-size:26px!important;}}}}
@media (prefers-color-scheme:dark){{.rlt-noir{{color:#FAF9F7!important}}{''.join(css)}}}
[data-ogsc] .rlt-noir{{color:#FAF9F7!important}}{''.join(ogsc)}
</style>
<h1 class="rlt-titre" style="margin:0;padding:0;text-align:center;font-family:{police};font-size:36px;font-weight:700;line-height:1.15;letter-spacing:-0.04em;mso-line-height-rule:exactly;">
<span class="rlt-noir" style="color:#0F0F12;">Et si vous commenciez 2027</span><br>
{''.join(spans)}
</h1>'''
open(sys.argv[1] if len(sys.argv) > 1 else 'titre-hubspot.html','w').write(html)
print(html)
