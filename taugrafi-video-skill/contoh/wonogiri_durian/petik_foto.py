import sys,re,io,json,html,urllib.request,urllib.parse,concurrent.futures as cf
from PIL import Image
UA={'User-Agent':'VideoMapTool/0.2'}
def buka(u): return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=20).read()
def cari(p):
    try: t=buka(p).decode('utf-8','ignore')
    except Exception as e: return p,str(e)[:60],[]
    c=set()
    for m in re.findall(r'(?:src|data-src|href|content|data-large_image|srcset|data-srcset)=["\']([^"\']+)["\']',t):
        for x in html.unescape(m).split(','):
            x=x.strip().split(' ')[0]
            if re.search(r'\.(jpe?g|png|webp)|googleusercontent|awsimages',x,re.I): c.add(urllib.parse.urljoin(p,x))
    b=set()
    for x in c:
        b.add(re.sub(r'-\d{3,4}x\d{3,4}(?=\.\w+$)','',x)); b.add(x.split('?')[0]) if 'wordpress.com' in x else None; b.add(re.sub(r'/(s|w)\d+(-[a-z0-9-]+)?/','/s1600/',x) if 'googleusercontent' in x else x)
    return p,'ok',sorted(b)
n=int(sys.argv[1]); P=sys.argv[2:]; S=set(); T=[]
with cf.ThreadPoolExecutor(6) as ex:
    for p,s,L in ex.map(cari,P): print(s,len(L),p[:100]); T+=[(p,u) for u in L if not re.search(r'logo|icon|avatar|banner|iklan|ads',u,re.I)]
def g(q):
    try: b=buka(q[1]); im=Image.open(io.BytesIO(b)).convert('RGB'); return q,im
    except Exception: return q,None
H=[]
with cf.ThreadPoolExecutor(8) as ex:
    for (p,u),im in ex.map(g,T[:160]):
        if im is None or min(im.size)<480: continue
        k=tuple(im.resize((8,8)).convert('L').getdata()); 
        if any(sum(abs(a-b) for a,b in zip(k,z))<260 for z in S): continue
        S.add(k); im.save(f'g{n:03d}.jpg',quality=95); print(f'g{n:03d}',im.size,u[:120],'<-',urllib.parse.urlparse(p).netloc); H.append((f'g{n:03d}',u,p)); n+=1
json.dump(H,open(f'petik_{sys.argv[1]}.json','w'))
