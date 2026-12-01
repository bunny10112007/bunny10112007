"""Build a public-repository stats card with GitHub's REST API; no extra packages."""
import collections
import html
import json
import os
from pathlib import Path
from urllib.request import Request, urlopen

user = os.environ['PROFILE_USER']
token = os.environ.get('GH_TOKEN')
headers = {'Accept': 'application/vnd.github+json', 'User-Agent': 'profile-stats', 'X-GitHub-Api-Version': '2022-11-28'}
if token:
    headers['Authorization'] = f'Bearer {token}'
repos = []
page = 1
while True:
    url = f'https://api.github.com/users/{user}/repos?type=owner&per_page=100&page={page}'
    with urlopen(Request(url, headers=headers), timeout=30) as response:
        batch = json.load(response)
    repos.extend(r for r in batch if not r['private'] and r['name'].lower() != user.lower())
    if len(batch) < 100:
        break
    page += 1
stars = sum(r['stargazers_count'] for r in repos)
forks = sum(r['forks_count'] for r in repos)
langs = collections.Counter(r['language'] for r in repos if r['language'] and not r['fork'])
esc = html.escape
parts = ['''<svg xmlns="http://www.w3.org/2000/svg" width="920" height="218" viewBox="0 0 920 218" role="img">
<title>Public repository statistics</title>
<rect x="1" y="1" width="918" height="216" rx="12" fill="#0d1117" stroke="#303d38" stroke-width="2"/>
<path d="M1 39 H919" stroke="#303d38"/>
<g font-family="monospace"><text x="25" y="26" fill="#39ff88" font-size="14">$ git status --dashboard</text>
<text x="895" y="26" text-anchor="end" fill="#8b949e" font-size="12">PUBLIC / OWNED REPOS</text>''']
for x, label, val in [(26,'REPOSITORIES',len(repos)),(333,'STARS RECEIVED',stars),(640,'FORKS RECEIVED',forks)]:
    parts.append(f'<text x="{x}" y="73" fill="#8b949e" font-size="13">{label}</text><text x="{x}" y="117" fill="#39ff88" font-size="38" font-weight="bold">{val}</text>')
parts.append('<path d="M25 139 H895" stroke="#303d38"/><text x="25" y="164" fill="#8b949e" font-size="12">PRIMARY LANGUAGES BY NON-FORK REPOSITORY COUNT</text>')
summary = '  /  '.join(f'{k}: {v}' for k,v in langs.most_common(4)) or 'No language data yet'
parts.append(f'<text x="25" y="192" fill="#d0d7de" font-size="14">{esc(summary)}</text></g></svg>')
Path('dist').mkdir(exist_ok=True)
Path('dist/github-stats.svg').write_text(''.join(parts), encoding='utf-8')
