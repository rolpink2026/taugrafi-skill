"""1.400 garis jalan: bunyi garisnya cukup satu per 0,45 detik, yang lain dibuang (sfx3d.json)"""
import json
S = sorted(json.load(open('sfx3d.json')), key=lambda s: s['t']); G = []; T = -9
for s in S:
    if s['j'] == 'garis':
        if s['t'] - T < .45: continue
        T = s['t']; s['v'] = .45
    G.append(s)
json.dump(G, open('sfx3d.json', 'w')); print('efek', len(S), '->', len(G))
