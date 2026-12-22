"""Do the README widgets still draw? Up to N image URLs a host (one per profile, seeded), one request every 3 s per host,
hosts in parallel, robots.txt obeyed. Writes widgets.csv: host, user, status, type, bytes, verdict, note, url."""
import collections,csv,random,re,sys,time,urllib.error,urllib.parse,urllib.request,urllib.robotparser
from concurrent.futures import ThreadPoolExecutor
UA='ScriptXeno-research/1.0 (+https://scriptxeno.github.io/about/)'; N=int(sys.argv[1]) if len(sys.argv)>1 else 25
HOSTS='''github-readme-stats.vercel.app komarev.com github-readme-streak-stats.herokuapp.com streak-stats.demolab.com skillicons.dev github-profile-trophy.vercel.app
readme-typing-svg.demolab.com readme-typing-svg.herokuapp.com capsule-render.vercel.app github-profile-summary-cards.vercel.app github-readme-activity-graph.vercel.app
quotes-github-readme.vercel.app github-stats-extended.vercel.app visitcount.itsvg.in visitor-badge.laobi.icu profile-counter.glitch.me github-contributor-stats.vercel.app
techstack-generator.vercel.app count.getloli.com github-trophies.vercel.app spotify-github-profile.kittinanx.com user-badge.committers.top img.shields.io'''.split()
ERR=re.compile(rb'something went wrong|rate limit|maximum retries|could not (resolve|fetch)|error!|service (is )?(unavailable|suspended)|deployment (is )?(paused|disabled)|no longer (available|maintained)|failed to (load|fetch|retrieve)|user not found|not found',re.I)
by=collections.defaultdict(dict)
for l in open('images.tsv',encoding='utf-8'):
    u,t,h,x=l.rstrip('\n').split('\t',3)
    if h in HOSTS: by[h].setdefault(u,x)
def fetch(x,timeout=40):
    x=urllib.parse.quote(x,safe="%/:=&?~#+!$,;'@()*[]")
    try:
        r=urllib.request.urlopen(urllib.request.Request(x,headers={'User-Agent':UA,'Accept':'image/*,*/*'}),timeout=timeout); return r.status,r.headers.get('Content-Type',''),r.read(400000),r.geturl()
    except urllib.error.HTTPError as e: return e.code,e.headers.get('Content-Type',''),e.read(4000),x
    except Exception as e: return 0,'',str(e).encode()[:120],x
def host(h):
    out=[]; rp=urllib.robotparser.RobotFileParser(); st,ty,b,_=fetch(f'https://{h}/robots.txt')
    rp.parse(b.decode('utf-8','replace').splitlines() if st==200 and 'html' not in ty and b'<svg' not in b[:200] else [])
    us=sorted(by[h]); random.Random(202612).shuffle(us)
    for u in us[:N]:
        x=by[h][u]
        if not rp.can_fetch(UA,x): out.append((h,u,'','','','robots','',x)); continue
        time.sleep(3); st,ty,b,f=fetch(x); m=ERR.search(b)
        v='fail' if st==0 or st>=400 else 'error card' if m else 'ok' if 'image' in ty or b'<svg' in b[:3000] else 'not an image'
        out.append((h,u,st,ty,len(b),v,(m.group(0).decode() if m else b[:80].decode('utf-8','replace') if v!='ok' else '').replace('\n',' '),x))
    return out
if __name__=='__main__':
    with ThreadPoolExecutor(len(HOSTS)) as ex: res=list(ex.map(host,HOSTS))
    with open('widgets.csv','w',newline='',encoding='utf-8') as f:
        w=csv.writer(f); w.writerow('host user status type bytes verdict note url'.split()); [w.writerow(r) for rs in res for r in rs]
    for h,rs in zip(HOSTS,res):
        c=collections.Counter(r[5] for r in rs); print(f'{len(by[h]):5} {h:44}',dict(c),collections.Counter((r[2],r[6][:50]) for r in rs if r[5] not in('ok','robots')).most_common(2))
