#!/usr/bin/env python3
"""Rebuild plugins.json from upstream CloudStream repos, keeping only the winners.

Each entry keeps the upstream url / fileHash / fileSize / version untouched, so the
app's hash check passes. Nothing is rebuilt and nothing is re-hosted.
"""
import json, os, sys, urllib.request
from urllib.parse import quote

SOURCES = {
    "re-3arabi":  "https://raw.githubusercontent.com/Abodabodd/re-3arabi/refs/heads/builds/plugins.json",
    "cs-ar":      "https://raw.githubusercontent.com/mo7AmMeD64/cs-ar/main/repo/plugins.json",
    "med1245":    "https://raw.githubusercontent.com/med1245/cartoonyrepo/builds/plugins.json",
    "TestPlugins": "https://raw.githubusercontent.com/elhaoy8474-png/TestPlugins/builds/plugins-v4.json",
    "mehdi":      "https://raw.githubusercontent.com/mehdigm4life/mehdigm-stream/main/plugins.json",
    "sagemoon":   "https://raw.githubusercontent.com/sagemoon1996/cloudstream-repo/builds/plugins.json",
    "megarepo":   "https://raw.githubusercontent.com/self-similarity/MegaRepo/builds/plugins.json",
    "ayu":        "https://raw.githubusercontent.com/errorcode26/Ayu-CloudStream-Games/builds/plugins.json",
    "flummox":    "https://raw.githubusercontent.com/FlummoxGamer/FLUMMOX-Repo/builds/plugins.json",
    "vietnamese": "https://gitlab.com/tearrs/cloudstream-vietnamese/-/raw/main/plugins.json",
    "cnc":        "https://raw.githubusercontent.com/NivinCNC/CNCVerse-Cloud-Stream-Extension/builds/plugins.json",
    "phisher":    "https://raw.githubusercontent.com/phisher98/cloudstream-extensions-phisher/refs/heads/builds/plugins.json",
    "csx":        "https://raw.githubusercontent.com/SaurabhKaperwan/CSX/builds/plugins.json",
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

    # one source being down must not blank the whole repo: fetch what we can
    lists, dead = {}, []
    for key, url in SOURCES.items():
        try:
            lists[key] = fetch(url)
        except Exception as exc:
            lists[key] = []
            dead.append(f"{key} ({exc})")

    out, missing = [], []
    seen = set()
    for w in winners:
        repo, name = w["repo"], w["internalName"]
        if name.lower() in seen:
            continue
        src = next((p for p in lists.get(repo, []) if p.get("internalName") == name), None)
        if src is None:
            missing.append(f"{repo}/{name}")
            continue
        e = {k: src[k] for k in FIELDS if src.get(k) is not None}
        if " " in e.get("url", ""):
            e["url"] = quote(e["url"], safe=":/?#&=+,;@!$()*~%")
        e["status"] = w.get("status", 1)
        out.append(e)
        seen.add(name.lower())

    # keep winners.json order: his existing entries first, new ones appended in the
    # order they were added (by source repo, site-responding first within each repo)
    json.dump(out, open(os.path.join(here, "plugins.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)

    print(f"wrote {len(out)} plugins")
    if dead:
        print("source unreachable, kept its plugins out this run: " + ", ".join(dead))
    if missing:
        print("missing upstream (removed or renamed): " + ", ".join(missing))
        # do not fail the build: the repo still works, he just sees the list


if __name__ == "__main__":
    main()
