"""sx-profile-readmes collect. Usage: collect.py YYYY-Qn
Users: GitHub search `type:user followers:A..B`, sorted by followers. Search returns at most 1,000 results a query and no
follower counts, so the follower axis is cut into ranges from the top down, each range halved until it holds 1,000 or
fewer users, and walked until 10,000 users are listed; each user keeps the range it came from (the tier).
READMEs: raw.githubusercontent.com/<login>/<login>/HEAD/README.md (then readme.md). Cached in snap/<Q>/."""
import fcntl, gzip, json, os, sys, time, urllib.error, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor


UA = 'ScriptXeno-research/1.0 (+https://scriptxeno.github.io/about/)'
LOCK = '.gh-search.lock'
TARGET, TOP = 10000, 10 ** 7


def get(url, search=False):
    back = 60
    for _ in range(8):
        lk = open(LOCK, 'w') if search else None
        try:
            if lk: fcntl.flock(lk, fcntl.LOCK_EX); time.sleep(7)
            r = urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': UA}), timeout=60)
            return r.status, r.read()
        except urllib.error.HTTPError as e:
            if e.code in (404, 410, 422): return e.code, b''
            print(time.strftime('%H:%M'), 'http', e.code, url[:110], flush=True)
        except Exception as e:
            print(time.strftime('%H:%M'), 'err', e, url[:110], flush=True)
        finally:
            if lk: lk.close()
        time.sleep(back); back = min(back * 2, 1800)
    raise SystemExit(f'giving up on {url[:110]} (next run resumes)')


def search(lo, hi, page, d):
    f = f'{d}/s-{lo}-{hi}-{page}.json'
    if os.path.exists(f): return json.load(open(f))
    q = urllib.parse.urlencode({'q': f'type:user followers:{lo}..{hi}', 'sort': 'followers', 'order': 'desc', 'per_page': 100, 'page': page})
    st, b = get('https://api.github.com/search/users?' + q, search=True)
    res = json.loads(b) if st == 200 else {'total_count': 0, 'items': []}
    json.dump({'total_count': res['total_count'], 'items': [i['login'] for i in res['items']]}, open(f, 'w'))
    return json.load(open(f))


def users(d):
    f = f'{d}/users.json'
    if os.path.exists(f): return json.load(open(f))
    out, hi, step = {}, TOP, 50000  # first range: >= 50,000 followers
    while len(out) < TARGET and hi > 50:
        lo = max(hi - step + 1, 1) if hi < TOP else 50000
        while search(lo, hi, 1, d)['total_count'] > 1000 and hi - lo > 0: lo = (lo + hi + 1) // 2  # halve from below
        for page in range(1, 11):
            r = search(lo, hi, page, d)
            for login in r['items']: out.setdefault(login, f'{lo}..{hi}')
            if len(r['items']) < 100: break
        print(time.strftime('%F %H:%M'), f'followers {lo}..{hi}: {len(out)} users', flush=True)
        step = max(hi - lo + 1, 1) * 2; hi = lo - 1
    json.dump(out, open(f, 'w'))
    return out


def readme(login, d):
    f = f'{d}/r/{login}.md.gz'
    if os.path.exists(f) or os.path.exists(f + '.none'): return
    for name in ('README.md', 'readme.md'):
        st, b = get(f'https://raw.githubusercontent.com/{login}/{login}/HEAD/{name}')
        if st == 200:
            with gzip.open(f, 'wb') as fh: fh.write(b)
            return
        time.sleep(0.3)
    open(f + '.none', 'w').close()


if __name__ == '__main__':
    q = sys.argv[1]; d = f'snap/{q}'; os.makedirs(d + '/r', exist_ok=True)
    U = users(d)
    print(time.strftime('%F %H:%M'), len(U), 'users listed', flush=True)
    names = list(U)
    for i in range(0, len(names), 500):
        with ThreadPoolExecutor(3) as ex: list(ex.map(lambda u: readme(u, d), names[i:i + 500]))
        print(time.strftime('%F %H:%M'), 'readmes', min(i + 500, len(names)), 'of', len(names), flush=True)
