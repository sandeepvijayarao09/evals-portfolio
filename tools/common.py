"""Shared helpers: parse study files and read public GitHub repos through the REST API."""
import base64, glob, json, os, re, urllib.request

OWNER = os.environ.get("EVALS_OWNER", "sandeepvijayarao09")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATUSES = ("full", "partial", "planned")


def _request(path):
    req = urllib.request.Request("https://api.github.com/" + path.lstrip("/"),
                                 headers={"Accept": "application/vnd.github+json",
                                          "User-Agent": "evals-portfolio"})
    tok = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if tok:
        req.add_header("Authorization", "Bearer " + tok)
    return req


def api(path):
    with urllib.request.urlopen(_request(path), timeout=60) as r:
        return json.load(r)


def api_bytes(path):
    with urllib.request.urlopen(_request(path), timeout=300) as r:
        return r.read()


def studies():
    out = []
    for f in sorted(glob.glob(os.path.join(ROOT, "studies", "*.md"))):
        text = open(f, encoding="utf8").read()
        m = re.match(r"---\n(.*?)\n---\n", text, re.S)
        if not m:
            raise SystemExit(f"{f}: missing front matter")
        meta = dict(re.findall(r"^(\w+):\s*(.*)$", m.group(1), re.M))
        for key in ("title", "repo", "area", "status", "question", "headline"):
            if not meta.get(key):
                raise SystemExit(f"{f}: front matter needs '{key}'")
        if meta["status"] not in STATUSES:
            raise SystemExit(f"{f}: status must be one of {STATUSES}")
        repos = {meta["repo"].rstrip("/").split("/")[-1]}
        repos |= set(re.findall(rf"github\.com/{OWNER}/([A-Za-z0-9_.-]+)", text))
        repos.discard("evals-portfolio")
        meta.update(path=os.path.relpath(f, ROOT), body=text[m.end():], repos=sorted(repos))
        out.append(meta)
    return out


def private_source():
    """Repos whose code lives in a private <name>-src repo (tools/private-source.txt)."""
    path = os.path.join(ROOT, "tools", "private-source.txt")
    return {l.strip() for l in open(path) if l.strip() and not l.startswith("#")}


def owned_repos():
    """Public, non-fork, non-archived repos of OWNER."""
    repos, page = [], 1
    while True:
        batch = api(f"users/{OWNER}/repos?per_page=100&type=owner&page={page}")
        repos += [r for r in batch if not r["fork"] and not r["archived"]]
        if len(batch) < 100:
            return repos
        page += 1


def not_systems():
    path = os.path.join(ROOT, "tools", "not-systems.txt")
    names = set()
    for line in open(path, encoding="utf8"):
        line = line.split("#")[0].strip()
        if line:
            names.add(line)
    return names
