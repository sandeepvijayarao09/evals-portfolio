"""Fail if a number in a study's results is not found in the study's source repos.

Every number outside the "Eval plan" section must appear verbatim (ignoring thousands
separators and minus-sign style) in a text or source file (up to 3 MB) of a repo the study links to.

Repos listed in tools/private-source.txt keep their code in a private <name>-src repo. When the
token can read it, it is checked too. When it can't (e.g. CI's default token), a number found in
neither is reported as unverifiable here rather than failing the run; run locally with a token
that can read the private repos for the full check.
"""
import io, re, sys, tarfile
from common import OWNER, api_bytes, private_source, studies

TEXT_EXT = (".md", ".json", ".csv", ".txt", ".cff", ".tsv", ".yml", ".yaml",
            ".py", ".js", ".ts", ".tsx", ".swift", ".kt", ".java", ".rs", ".go", ".ipynb")
_cache = {}


def norm(s):
    return s.replace("−", "-").replace("–", "-").replace("‑", "-").replace(",", "")


def source_text(repo, quiet=False):
    """All text and source files of the repo's default branch, from one tarball download.
    Returns None if the repo can't be read."""
    if repo not in _cache:
        try:
            raw = api_bytes(f"repos/{OWNER}/{repo}/tarball")
        except Exception as e:  # renamed, private or empty
            if not quiet:
                print(f"  warning: cannot read {repo}: {e}")
            _cache[repo] = None
            return None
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
    total, unverified = 0, 0
    private = private_source()
    for s in studies():
        texts, hidden = [], []
        for r in s["repos"]:
            texts.append(source_text(r) or "")
            if r in private:
                code = source_text(r + "-src", quiet=True)
                if code is None:
                    hidden.append(r)
                else:
                    texts.append(code)
        src = "\n".join(texts)
        nums = set(re.findall(r"(?<![\w.])[-+]?\d+(?:\.\d+)?", checked_part(s)))
        missing = sorted(n for n in nums
                         if len(n.lstrip("+-").replace(".", "")) > 1 and n.lstrip("+-") not in src)
        note = ""
        if missing and hidden:
            unverified += len(missing)
            note = f" (unverifiable here: source of {', '.join(hidden)} is private)"
        else:
            total += len(missing)
        print(f"{s['path']}: {len(nums)} numbers checked against {', '.join(s['repos'])}; "
              f"missing: {', '.join(missing) if missing else 'none'}{note}")
    if unverified:
        print(f"{unverified} number(s) could not be checked because their source is private.")
    if total:
        sys.exit(f"{total} number(s) not found in source repos")
    print("All numbers found in their source repos.")


if __name__ == "__main__":
    main()
