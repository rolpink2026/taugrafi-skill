"""bunyi pin beruntun di pembuka dikecilkan supaya kalimat pertama tetap jelas: pin pertama penuh, sisanya 0,5; kalau rapat (<0,2 dtk) dikurangi, yang jatuh sendiri tidak disentuh"""
import json
S=sorted(json.load(open('sfx3d.json')),key=lambda s:s['t']); D=sorted(s['t'] for s in S if s['j']=='dug' and s['t']<5); n=0
for s in S:
    if s['j'] in ('dug','jatuh') and s['t']<5:
        m=s['t'] if s['j']=='dug' else s['t']+.45
        if any(0<m-x<.2 for x in D): s['v']=round(.5 if s['j']=='dug' else .3,2); n+=1
json.dump(S,open('sfx3d.json','w')); print('dikecilkan',n)
