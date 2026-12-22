"""Visible-content recount of the profile README study + image list. Run after collect.py."""
import collections,csv,gzip,html,json,os,re,sys,urllib.parse
sys.path.insert(0,'.')
import importlib.util
sp=importlib.util.spec_from_file_location('an','analyze.py'); an=importlib.util.module_from_spec(sp); sp.loader.exec_module(an)
d='snap/2026-Q4'; U=json.load(open(d+'/users.json'))
COM=re.compile(r'<!--.*?(-->|\Z)',re.S)
IMG=[re.compile(r'!\[[^\]]*\]\(\s*<?([^)\s>]+)'),re.compile(r'<img\b[^>]*?\bsrc\s*=\s*["\']?([^"\'\s>]+)',re.I),re.compile(r'!\[[^\]]*\]\[([^\]]+)\]')]
def visible(t): return COM.sub('',t)
def imgs(t):
    refs={k.lower():v for k,v in re.findall(r'^\s*\[([^\]]+)\]:\s*<?(\S+?)>?(?:\s|$)',t,re.M)}
    out=set(IMG[0].findall(t))|set(IMG[1].findall(t))|{refs[k.lower()] for k in IMG[2].findall(t) if k.lower() in refs}
    return {html.unescape(u).strip() for u in out}
assert visible('a<!-- 👋 -->b')=='ab'
assert imgs('![x](https://a/b.png "t") <img width=1 src="https://c/d?x=1&amp;y=2"> ![z][k]\n\n[k]: https://e/f')=={'https://a/b.png','https://c/d?x=1&y=2','https://e/f'}
if __name__=='__main__':
    raw=collections.Counter(); vis=collections.Counter(); n=0; empty=0; host=collections.Counter(); hostu=collections.defaultdict(set); out=open('images.tsv','w'); nimg=[]
    tiers=collections.Counter(); hidden=0
    for u in U:
        f=f'{d}/r/{u}.md.gz'
        if not os.path.exists(f): continue
        t=gzip.open(f).read().decode('utf-8','replace'); v=visible(t); n+=1
        if not v.strip(): empty+=1
        if 'is a ✨ _special_ ✨ repository' in t: hidden+=1
        for k,p in an.PAT.items():
            raw[k]+=bool(p.search(t)); vis[k]+=bool(p.search(v))
        I=imgs(v); nimg.append(len(I))
        for x in I:
            if not x.startswith(('http://','https://')): host['(relative)']+=1; continue
            h=urllib.parse.urlsplit(x).netloc.lower(); hostu[h].add(u); out.write(f'{u}\t{an.tier(U[u])}\t{h}\t{x}\n')
    print(n,'readmes; blank when comments are removed',empty,'; still carry the starter comment',hidden)
    for k,_ in raw.most_common(): print(f'{k:36} raw {100*raw[k]/n:5.1f}  visible {100*vis[k]/n:5.1f}')
    print('images per readme: none',sum(x==0 for x in nimg),'median',sorted(nimg)[n//2],'max',max(nimg))
    for h,us in sorted(hostu.items(),key=lambda x:-len(x[1]))[:45]: print(len(us),h)
