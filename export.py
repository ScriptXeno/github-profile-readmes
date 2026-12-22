"""Aggregate tables for the public repo: no usernames, no image addresses."""
import collections,csv,gzip,json,os,re,statistics,sys
sys.path.insert(0,'.'); import vis
d='snap/2026-Q4'; U=json.load(open(d+'/users.json')); an=vis.an
T=['all','10,000+ followers','5,000-9,999','2,000-4,999','under 2,000']
WID=['stats card (github-readme-stats)','streak stats','trophies','activity graph','top languages card','typing banner (readme-typing-svg)','skill icons (skillicons.dev)','visitor counter','contribution snake','WakaTime','Spotify now playing','lowlighter metrics']
tot=collections.Counter(); has=collections.Counter(); F=collections.defaultdict(collections.Counter); words=collections.defaultdict(list); im=collections.defaultdict(list); ok=set()
for u,r in U.items():
    ts=('all',an.tier(r)); 
    for t in ts: tot[t]+=1
    f=f'{d}/r/{u}.md.gz'
    if not os.path.exists(f): continue
    v=vis.visible(gzip.open(f).read().decode('utf-8','replace'))
    if not v.strip(): continue
    ok.add(u); fl=[k for k,p in an.PAT.items() if p.search(v)]; w=len(re.sub(r'<[^>]+>|\]\([^)]*\)|https?://\S+',' ',v).split()); n=len(vis.imgs(v))
    for t in ts: has[t]+=1; F[t].update(fl); F[t]['any live widget']+=any(k in WID for k in fl); words[t].append(w); im[t].append(n)
def out(n,h,rows):
    with open('out-public/'+n,'w',newline='',encoding='utf-8') as f: w=csv.writer(f,lineterminator='\n'); w.writerow(h); w.writerows(rows)
os.makedirs('out-public',exist_ok=True)
out('features.csv',['feature']+T,[['users checked']+[tot[t] for t in T],['profile README with visible content']+[has[t] for t in T],['median words']+[statistics.median(words[t]) for t in T],['median images']+[statistics.median(im[t]) for t in T],['no image %']+[round(100*sum(x==0 for x in im[t])/has[t],1) for t in T]]+[[k+' %']+[round(100*F[t][k]/has[t],1) for t in T] for k,_ in F['all'].most_common() if k!='blog post workflow'])
users=collections.defaultdict(set)
for l in open('images.tsv',encoding='utf-8'): u,t,h,x=l.rstrip('\n').split('\t',3); users[h].add(u)
res=collections.defaultdict(collections.Counter); st=collections.defaultdict(collections.Counter)
for r in csv.DictReader(open('widgets.csv',encoding='utf-8')): res[r['host']][r['verdict']]+=1; st[r['host']][r['status']]+=1
rows=[[h,len(users[h]),sum(c.values()),c['ok'],int(c['ok']>0),st[h].most_common(1)[0][0]] for h,c in res.items()]
out('services.csv','service profiles images_tested images_ok working common_status'.split(),sorted(rows,key=lambda r:-r[1]))
D=list(csv.DictReader(open('deployments.csv',encoding='utf-8'))); c=collections.Counter(r['verdict'] for r in D); out('personal-deployments.csv',['result','deployments'],c.most_common())
dead={r[0] for r in rows if not r[4]}; W=set().union(*(users[h] for h in res if h!='img.shields.io'),*(users[r['host']] for r in D)); A=set().union(*(users[h] for h in dead)); B=A|set().union(*(users[r['host']] for r in D if r['verdict']=='fail'))
sh=set().union(*(users[h] for h in res if h!='img.shields.io'))
assert W<=ok and A<=W, (len(W-ok),len(A-W))
print(sorted(dead)); print('widget users',len(W),'shared only',len(sh),'dead shared',len(A),round(100*len(A)/len(W),1),'any dead',len(B),round(100*len(B)/len(W),1))
old=users['github-readme-stats.vercel.app']; print('old stats',len(old),'extended',len(users['github-stats-extended.vercel.app']),'old activity-graph hosts',len(users['activity-graph.herokuapp.com']),len(users['github-readme-activity-graph.cyclic.app']), 'moved graph', sum(len(v) for h,v in users.items() if 'ashutosh' in h))
