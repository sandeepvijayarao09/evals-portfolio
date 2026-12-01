"""Fail if a number in a study's results is not found in the study's source repos.

Every number outside the "Eval plan" section must appear verbatim (ignoring thousands
separators and minus-sign style) in a text or source file (up to 3 MB) of a repo the study links to.
"""
import io, re, sys, tarfile
from common import OWNER, api_bytes, studies

TEXT_EXT = (".md", ".json", ".csv", ".txt", ".cff", ".tsv", ".yml", ".yaml",
            ".py", ".js", ".ts", ".tsx", ".swift", ".kt", ".java", ".rs", ".go", ".ipynb")
_cache = {}


def norm(s):
    return s.replace("−", "-").replace("–", "-").replace("‑", "-").replace(",", "")


def source_text(repo):
    """All text and source files of the repo's default branch, from one tarball download."""
    if repo not in _cache:
        try:
            raw = api_bytes(f"repos/{OWNER}/{repo}/tarball")
        except Exception as e:  # renamed, private or empty
            print(f"  warning: cannot read {repo}: {e}")
            _cache[repo] = ""
            return ""
        text = []
        with tarfile.open(fileobj=io.BytesIO(raw), mode="r:gz") as tar:
            for m in tar:
                if m.isfile() and m.name.lower().endswith(TEXT_EXT) and m.size < 3_000_000:
                    text.append(tar.extractfile(m).read().decode("utf8", "replace"))
        _cache[repo] = norm("\n".join(text))
    return _cache[repo]


def checked_part(study):
    body = re.split(r"^## Eval plan\b.*$", study["body"], flags=re.M)[0]
    tail = re.split(r"^## Eval plan\b.*$", study["body"], flags=re.M)
    if len(tail) > 1:  # keep sections after the plan (e.g. Limits)
        rest = re.split(r"^## ", tail[1], maxsplit=1, flags=re.M)
        body += ("\n## " + rest[1]) if len(rest) > 1 else ""
    text = study["headline"] + "\n" + body
    return re.sub(r"https?://\S+|\]\([^)]*\)", "", norm(text))


def main():
    total = 0
    for s in studies():
        src = "\n".join(source_text(r) for r in s["repos"])
        nums = set(re.findall(r"(?<![\w.])[-+]?\d+(?:\.\d+)?", checked_part(s)))
        missing = sorted(n for n in nums
                         if len(n.lstrip("+-").replace(".", "")) > 1 and n.lstrip("+-") not in src)
        total += len(missing)
        print(f"{s['path']}: {len(nums)} numbers checked against {', '.join(s['repos'])}; "
              f"missing: {', '.join(missing) if missing else 'none'}")
    if total:
        sys.exit(f"{total} number(s) not found in source repos")
    print("All numbers found in their source repos.")


if __name__ == "__main__":
    main()
