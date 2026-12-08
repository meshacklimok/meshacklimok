import json, os, re, urllib.request

TOKEN = os.environ["STATS_TOKEN"]
IGNORE = set()  # e.g. {"Jupyter Notebook", "CSS"}

def get(url):
    req = urllib.request.Request(url, headers={"Authorization": f"Bearer {TOKEN}"})
    with urllib.request.urlopen(req) as r:
        return json.load(r)

totals, page = {}, 1
while True:
    repos = get(f"https://api.github.com/user/repos?affiliation=owner&per_page=100&page={page}")
    if not repos:
        break
    for repo in repos:
        if repo["fork"]:
            continue
        for lang, size in get(repo["languages_url"]).items():
            if lang not in IGNORE:
                totals[lang] = totals.get(lang, 0) + size
    page += 1

total = sum(totals.values())
if not total:
    raise SystemExit("No language data found; check the token.")

lines = []
for lang, size in sorted(totals.items(), key=lambda x: -x[1])[:8]:
    pct = size * 100 / total
    filled = round(pct / 4)
    lines.append(f"{lang:<18} {'█' * filled}{'░' * (25 - filled)} {pct:5.1f}%")

block = "<!--LANGS:START-->\n```text\n" + "\n".join(lines) + "\n```\n<!--LANGS:END-->"
with open("README.md", encoding="utf-8") as f:
    readme = f.read()
new, n = re.subn(r"<!--LANGS:START-->.*?<!--LANGS:END-->", lambda m: block, readme, flags=re.S)
if not n:
    raise SystemExit("LANGS markers not found in README.md")
with open("README.md", "w", encoding="utf-8") as f:
    f.write(new)
