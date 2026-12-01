# Assemble video.html : modele.html + chemins du logo (logo-chemins.json, tirés de rolling-logo-couleur.svg).
import json, os
D = os.path.dirname(os.path.abspath(__file__))
j = json.load(open(os.path.join(D, 'logo-chemins.json')))
s = open(os.path.join(D, 'modele.html')).read()
for k, v in (('__C1__', j['c1']), ('__C2__', j['c2']), ('__MOT__', j['mot']), ('__T1__', j['t1']), ('__T2__', j['t2'])):
    s = s.replace(k, v)
open(os.path.join(D, 'video.html'), 'w').write(s)
