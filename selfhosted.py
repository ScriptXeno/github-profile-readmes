"""One image per personal widget deployment (vercel, heroku, glitch, netlify, render, railway...), plus share of READMEs with a dead widget."""
import collections,csv,re,sys,time,urllib.parse
from concurrent.futures import ThreadPoolExecutor
import importlib.util
sys.argv=['x','25']; sp=importlib.util.spec_from_file_location('w','widgets.py'); w=importlib.util.module_from_spec(sp); sp.loader.exec_module(w)
import urllib.robotparser
P=re.compile(r'\.(vercel\.app|now\.sh|herokuapp\.com|glitch\.me|netlify\.app|onrender\.com|railway\.app|deno\.dev|workers\.dev|repl\.co|fly\.dev|cyclic\.app)$')
users=collections.defaultdict(set); one={}; allu=set()
for l in open('images.tsv',encoding='utf-8'):
    u,t,h,x=l.rstrip('\n').split('\t',3); allu.add(u); users[h].add(u)
    if P.search(h) and h not in w.HOSTS: one.setdefault(h,x)
def chk(h):
    st,ty,b,_=w.fetch(f'https://{h}/robots.txt',15); rp=urllib.robotparser.RobotFileParser(); rp.parse(b.decode('utf-8','replace').splitlines() if st==200 and 'html' not in ty else [])
    if not rp.can_fetch(w.UA,one[h]): return h,'robots','',''
    time.sleep(2); st,ty,b,_=w.fetch(one[h],25); m=w.ERR.search(b)
    return h,('fail' if st==0 or st>=400 else 'error card' if m else 'ok' if 'image' in ty or b'<svg' in b[:3000] else 'not an image'),st,b[:70].decode('utf-8','replace').replace('\n',' ')
with ThreadPoolExecutor(12) as ex: R=list(ex.map(chk,sorted(one)))
with open('deployments.csv','w',newline='',encoding='utf-8') as f: c=csv.writer(f); c.writerow(['host','verdict','status','note','profiles']); [c.writerow([*r,len(users[r[0]])]) for r in R]
print(len(one),'personal deployments',collections.Counter(r[1] for r in R)); print(collections.Counter((r[2],r[3][:35]) for r in R if r[1]=='fail').most_common(8))
dead6={'github-profile-trophy.vercel.app','github-readme-activity-graph.vercel.app','visitcount.itsvg.in','profile-counter.glitch.me','github-contributor-stats.vercel.app','techstack-generator.vercel.app'}
wid=set(w.HOSTS)-{'img.shields.io'}|set(one)
A=set().union(*(users[h] for h in dead6)); D=A|set().union(*(users[r[0]] for r in R if r[1]=='fail')); W=set().union(*(users[h] for h in wid))
print('READMEs with a visible web image',len(allu),'with a live widget service',len(W),'with one of the six dead services',len(A),'with any dead deployment',len(D),'share of widget users',round(100*len(A)/len(W),1),round(100*len(D)/len(W),1))
for r in sorted(R,key=lambda r:-len(users[r[0]]))[:12]: print(len(users[r[0]]),r)
