"""sx-profile-readmes analysis. Usage: analyze.py YYYY-Qn. Writes out/<Q>/summary.txt, features.csv (share of each feature
by follower tier) and handcheck-<Q>.csv (30 seeded READMEs with the features we flagged; open each profile and mark `ok`
1 when every flag is right; pass mark 27 of 30, a fresh draw with seed + 1 after any pattern change)."""
import collections, csv, gzip, json, os, random, re, statistics, sys

FEATURES = {
    'stats card (github-readme-stats)': r'github-readme-stats', 'streak stats': r'streak-stats', 'trophies': r'github-profile-trophy',
    'activity graph': r'github-readme-activity-graph', 'top languages card': r'top-langs', 'typing banner (readme-typing-svg)': r'readme-typing-svg',
    'skill icons (skillicons.dev)': r'skillicons\.dev', 'shields.io badges': r'img\.shields\.io', 'visitor counter': r'komarev\.com|visitor-badge|profile-counter|hits\.seeyoufarm|visitcount',
    'contribution snake': r'platane/snk|snk/|github-contribution-grid-snake|snake\.svg', 'WakaTime': r'wakatime', 'Spotify now playing': r'spotify',
    'lowlighter metrics': r'lowlighter/metrics|metrics\.lecoq', 'blog post workflow': r'BLOG-POST-LIST', 'GIF': r'\.gif\b',
    'wave or hi greeting': r'👋|\bhi there\b|\bhello\b|\bhey\b', 'currently working on / learning': r'currently (working|learning)|i.?m (currently )?learning|working on',
    'open to work / hire me': r'open to work|hire me|available for (hire|work|freelance)|looking for (a )?(job|role|opportunit)',
    'pronouns': r'\b(he/him|she/her|they/them)\b', 'sponsor link': r'github\.com/sponsors|buymeacoffee|ko-fi\.com|patreon\.com',
    'LinkedIn link': r'linkedin\.com/in/', 'X or Twitter link': r'(twitter|x)\.com/\w', 'YouTube link': r'youtube\.com|youtu\.be',
    'email link': r'mailto:', 'Discord link': r'discord\.(gg|com)', 'Mastodon or Bluesky link': r'bsky\.app|mastodon|@[\w.]+@[\w.]+\.\w+',
}
PAT = {k: re.compile(v, re.I) for k, v in FEATURES.items()}


def tier(rng):
    lo = int(rng.split('..')[0])
    return '10,000+ followers' if lo >= 10000 else '5,000-9,999' if lo >= 5000 else '2,000-4,999' if lo >= 2000 else 'under 2,000'


def main(q):
    d = f'snap/{q}'; U = json.load(open(f'{d}/users.json')); os.makedirs(f'out/{q}', exist_ok=True)
    has, flags, lens = {}, {}, collections.defaultdict(list)
    for u, rng in U.items():
        f = f'{d}/r/{u}.md.gz'
        if not os.path.exists(f):
            if os.path.exists(f + '.none'): has[u] = False
            continue
        t = gzip.open(f).read().decode('utf-8', 'replace'); has[u] = True
        flags[u] = {k for k, p in PAT.items() if p.search(t)}; lens[tier(rng)].append(len(t))
    tiers = ['10,000+ followers', '5,000-9,999', '2,000-4,999', 'under 2,000']
    by = {t: [u for u in has if tier(U[u]) == t] for t in tiers}
    with open(f'out/{q}/features.csv', 'w', newline='') as fh:
        w = csv.writer(fh); w.writerow(['feature', 'all'] + tiers)
        w.writerow(['has a profile README', f'{sum(has.values()) / len(has):.3f}'] + [f'{sum(has[u] for u in by[t]) / len(by[t]):.3f}' if by[t] else '' for t in tiers])
        for k in FEATURES:
            row = [k]
            for us in [[u for u in flags]] + [[u for u in by[t] if u in flags] for t in tiers]:
                row.append(f'{sum(k in flags[u] for u in us) / len(us):.3f}' if len(us) >= 30 else '')
            w.writerow(row)
    allf = collections.Counter(k for s in flags.values() for k in s)
    L = [f'sx-profile-readmes {q}: {len(U)} most-followed GitHub users; README checked for {len(has)}, found for {sum(has.values())} '
         f'({100 * sum(has.values()) / max(len(has), 1):.1f}%)',
         'median README length (characters) by tier: ' + ', '.join(f'{t} {statistics.median(lens[t]):.0f}' for t in tiers if lens[t]),
         'no widgets or badges at all: ' + f'{100 * sum(1 for s in flags.values() if not s & set(list(FEATURES)[:15])) / max(len(flags), 1):.1f}% of READMEs',
         'most common features: ' + ', '.join(f'{k} {100 * v / max(len(flags), 1):.1f}%' for k, v in allf.most_common(12))]
    open(f'out/{q}/summary.txt', 'w').write('\n'.join(L) + '\n')
    hc = f'handcheck-{q}.csv'
    if not os.path.exists(hc):
        rnd = random.Random(int(q.replace('-Q', '')))
        with open(hc, 'w', newline='') as fh:
            w = csv.writer(fh); w.writerow(['profile', 'flags', 'ok'])
            for u in rnd.sample(sorted(flags), min(30, len(flags))): w.writerow([f'https://github.com/{u}', '; '.join(sorted(flags[u])), ''])
    print('\n'.join(L))


if __name__ == '__main__':
    assert tier('12000..49999') == '10,000+ followers' and tier('1500..1999') == 'under 2,000'
    assert PAT['skill icons (skillicons.dev)'].search('![](https://skillicons.dev/icons?i=js)')
    assert not PAT['pronouns'].search('the hymn')
    main(sys.argv[1])
