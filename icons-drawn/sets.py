# sets.py: writes enamel/set.json and paper/set.json, one picture for each job, the same by day and at night
import json,hashlib,os
for f,name in (('enamel','Enamel'),('paper','Cut paper')):
    F={};D={}
    for w in sorted(os.listdir(f)):
        if w.endswith('.webp'):
            b=open(f'{f}/{w}','rb').read();F[w]={'path':f'icons/{f}/{w}','bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()};D[w[:-5]]=w
    assert len(D)==60; json.dump({'id':f,'name':name,'files':F,'day':{'drawn':D},'night':{'drawn':D}},open(f'{f}/set.json','w'),indent=1)
    print(f,len(D),sum(x['bytes'] for x in F.values()))
