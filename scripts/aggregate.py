#!/usr/bin/env python3
"""Rebuild plugins.json from upstream CloudStream repos, keeping only the winners.

Each entry keeps the upstream url / fileHash / fileSize / version untouched, so the
app's hash check passes. Nothing is rebuilt and nothing is re-hosted.
"""
import json, os, sys, urllib.request

SOURCES = {
    "re-3arabi":  "https://raw.githubusercontent.com/Abodabodd/re-3arabi/refs/heads/builds/plugins.json",
    "cs-ar":      "https://raw.githubusercontent.com/mo7AmMeD64/cs-ar/main/repo/plugins.json",
    "med1245":    "https://raw.githubusercontent.com/med1245/cartoonyrepo/builds/plugins.json",
    "TestPlugins": "https://raw.githubusercontent.com/elhaoy8474-png/TestPlugins/acf022c3fb66430ae9c27458e0a837dd213c5a60/plugins-v4.json",
}
FIELDS = ["internalName", "name", "version", "url", "fileHash", "fileSize",
          "apiVersion", "authors", "language", "tvTypes", "iconUrl",
          "description", "repositoryUrl"]


def fetch(url):
    req = urllib.request.Request(url, headers={"Cache-Control": "no-cache",
                                               "User-Agent": "cs-aggregate"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode("utf-8"))


def main():
    here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    winners = json.load(open(os.path.join(here, "winners.json"), encoding="utf-8"))
    lists = {k: fetch(v) for k, v in SOURCES.items()}

    out, missing = [], []
    for w in winners:
        repo, name = w["repo"], w["internalName"]
        src = next((p for p in lists.get(repo, []) if p.get("internalName") == name), None)
        if src is None:
            missing.append(f"{repo}/{name}")
            continue
        e = {k: src[k] for k in FIELDS if src.get(k) is not None}
        e["status"] = w.get("status", 1)
        out.append(e)

    out.sort(key=lambda x: x["internalName"].lower())
    json.dump(out, open(os.path.join(here, "plugins.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)

    print(f"wrote {len(out)} plugins")
    if missing:
        print("missing upstream (removed or renamed): " + ", ".join(missing))
        # do not fail the build: the repo still works, he just sees the list


if __name__ == "__main__":
    main()
