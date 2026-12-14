import json, os, re, urllib.request
from datetime import datetime

OWNER = "baladante94"
REPOS = ["othigai", "pulsewave", "deskeasy", "dante_tv"]
NAMES = {"othigai": "Othigai", "pulsewave": "Pulsewave", "deskeasy": "DeskEasy", "dante_tv": "Dante TV"}
SHOW = 5


def get(url):
    req = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json"})
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.load(r)


releases = []
for repo in REPOS:
    for rel in get(f"https://api.github.com/repos/{OWNER}/{repo}/releases?per_page=3"):
        if rel["draft"] or rel["prerelease"]:
            continue
        releases.append((rel["published_at"], repo, rel))
        break

releases.sort(key=lambda r: r[0], reverse=True)
lines = []
for published, repo, rel in releases[:SHOW]:
    day = datetime.strptime(published[:10], "%Y-%m-%d").strftime("%-d %b %Y")
    version = rel["tag_name"].lstrip("v")
    lines.append(f"- **[{NAMES[repo]} {version}]({rel['html_url']})** · {day}")

block = "<!-- RELEASES:START -->\n" + "\n".join(lines) + "\n<!-- RELEASES:END -->"
readme = open("README.md").read()
updated = re.sub(r"<!-- RELEASES:START -->.*?<!-- RELEASES:END -->", block, readme, flags=re.S)
if updated != readme:
    open("README.md", "w").write(updated)
    print("README updated")
else:
    print("No new releases")
