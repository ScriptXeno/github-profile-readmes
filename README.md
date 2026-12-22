# github-profile-readmes

What GitHub's most-followed users put in their profile README, and which README widget services still work.

Post: https://scriptxeno.github.io/posts/github-readme-stats-not-working/

| File | What it holds |
|---|---|
| `features.csv` | Share of READMEs with each feature, for all users and by follower tier. Hidden HTML comments are left out. |
| `services.csv` | 23 shared widget services: profiles using each, images tested, images that loaded, usual HTTP status |
| `personal-deployments.csv` | Result of one image from each of 258 other addresses on free hosts |

- READMEs read on 14 December 2026: 10,540 users with 874 or more followers, 4,675 of them with visible content.
- Widgets tested on 23 December 2026: up to 25 images a service, one every three seconds, robots.txt followed. The post also quotes a second run of 100 images for github-readme-stats.
- 1,983 profiles load an image from a widget service or a personal deployment. 447 (22.5%) use at least one of the six services where every test failed.
- No usernames or image addresses are published here.

Scripts, in the order they run: `collect.py 2026-Q4`, `analyze.py 2026-Q4`, `vis.py`, `widgets.py 25`, `selfhosted.py`, `export.py`. They need Python 3 and nothing else.

Code: MIT. Data: CC BY 4.0, credit ScriptXeno with a link to the post.
