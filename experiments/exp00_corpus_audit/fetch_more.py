"""Fetch remaining primary corpora:
1. All data files from Frostbyrne/khitan-graphemes (master branch)
2. BabelStone KSS_Record.html (Langjun 1134 CE bilingual), KSS_Mirror.html, Calendar/KhitanSmall.html
3. Multilingual Wikisource (mul.wikisource.org) Khitan Small Script texts (to see if any extra epitaphs exist!)
4. Secret History of the Mongols (Middle Mongolian) via mongoliancorpus.org API/JS or GitHub mirrors
5. ILCAA Dagur/Mongolic comparative vocabulary + Wiktionary/CLDF Mongolic Swadesh + Basque negative control."""
from __future__ import annotations

import json
import pathlib
import re
import requests

ROOT = pathlib.Path(__file__).resolve().parents[2]
EXT = ROOT / "data" / "external"
HEADERS = {"User-Agent": "KhitanDeciphermentLab/1.0 (academic non-commercial research)"}


def fetch(url: str, dest: pathlib.Path) -> tuple[bool, int]:
    try:
        r = requests.get(url, headers=HEADERS, timeout=30)
        if r.status_code == 200 and len(r.content) > 50:
            dest.write_bytes(r.content)
            return True, len(r.content)
        print(f"  [HTTP {r.status_code}] {url} ({len(r.content)} B)")
        return False, len(r.content)
    except Exception as e:
        print(f"  [ERR] {url}: {e}")
        return False, 0


def main():
    # 1. Frostbyrne/khitan-graphemes (master)
    print("1. Fetching Frostbyrne/khitan-graphemes (master)...")
    r_tree = requests.get(
        "https://api.github.com/repos/Frostbyrne/khitan-graphemes/git/trees/master?recursive=1",
        headers=HEADERS,
        timeout=20,
    )
    if r_tree.status_code == 200:
        tree = r_tree.json().get("tree", [])
        wanted = [
            x["path"]
            for x in tree
            if x["type"] == "blob"
            and (x["path"].startswith("data/") or x["path"].endswith((".json", ".csv", ".tsv", ".md")))
        ]
        print(f"   Found {len(wanted)} files: {wanted}")
        for rel in wanted:
            raw_url = f"https://raw.githubusercontent.com/Frostbyrne/khitan-graphemes/master/{rel}"
            safe = "frostbyrne_" + rel.replace("/", "_")
            ok, n = fetch(raw_url, EXT / "khitan" / safe)
            print(f"   {'OK' if ok else 'FAIL'} {safe} ({n:,d} B)")

    # 2. BabelStone KSS Unicode texts
    print("\n2. Fetching BabelStone Unicode KSS texts & Calendar...")
    for fn, url in [
        ("babelstone_KSS_Record.html", "https://www.babelstone.co.uk/Fonts/KSS_Record.html"),
        ("babelstone_KSS_Mirror.html", "https://www.babelstone.co.uk/Fonts/KSS_Mirror.html"),
        ("babelstone_KhitanSmall_Calendar.html", "https://www.babelstone.co.uk/Calendar/KhitanSmall.html"),
        ("babelstone_KhitanSmall_Calendar.js", "https://www.babelstone.co.uk/Calendar/KhitanSmall.js"),
    ]:
        ok, n = fetch(url, EXT / "khitan" / fn)
        print(f"   {'OK' if ok else 'FAIL'} {fn} ({n:,d} B)")

    # 3. Multilingual Wikisource (mul.wikisource.org) - check ALL pages in Khitan small script category!
    print("\n3. Checking mul.wikisource.org for ALL Khitan Small Script texts...")
    mul_api = "https://mul.wikisource.org/w/api.php"
    for cat in ["Category:Khitan_small_script", "Category:Khitan", "Category:Khitan_texts", "Category:zkt"]:
        r = requests.get(
            mul_api,
            params={"action": "query", "list": "categorymembers", "cmtitle": cat, "cmlimit": 100, "format": "json"},
            headers=HEADERS,
            timeout=20,
        )
        if r.status_code == 200:
            members = r.json().get("query", {}).get("categorymembers", [])
            if members:
                print(f"   mul.wikisource {cat}: {len(members)} pages -> {[m['title'] for m in members]}")
                for m in members:
                    title = m["title"]
                    rr = requests.get(
                        mul_api,
                        params={"action": "query", "prop": "revisions", "rvprop": "content", "titles": title, "format": "json"},
                        headers=HEADERS,
                        timeout=20,
                    )
                    if rr.status_code == 200:
                        for pid, pinfo in rr.json().get("query", {}).get("pages", {}).items():
                            revs = pinfo.get("revisions", [])
                            if revs:
                                txt = revs[0].get("*", "")
                                n_kss = sum(1 for ch in txt if 0x18B00 <= ord(ch) <= 0x18CFF)
                                if n_kss > 0:
                                    fn = f"mul_ws_{pid}.txt"
                                    (EXT / "khitan" / fn).write_text(f"# TITLE: {title}\n{txt}", encoding="utf-8")
                                    print(f"     Saved {title} ({n_kss} KSS chars) -> {fn}")

    # Also search mul.wikisource for Khitan Unicode characters directly (e.g. U+18B00 or 𘬀 or Khitan)
    r_sr = requests.get(
        mul_api,
        params={"action": "query", "list": "search", "srsearch": "Khitan", "srlimit": 50, "format": "json"},
        headers=HEADERS,
        timeout=20,
    )
    if r_sr.status_code == 200:
        hits = r_sr.json().get("query", {}).get("search", [])
        print(f"   mul.wikisource search 'Khitan': {len(hits)} hits -> {[h['title'] for h in hits[:20]]}")
        for h in hits:
            title = h["title"]
            rr = requests.get(
                mul_api,
                params={"action": "query", "prop": "revisions", "rvprop": "content", "titles": title, "format": "json"},
                headers=HEADERS,
                timeout=20,
            )
            if rr.status_code == 200:
                for pid, pinfo in rr.json().get("query", {}).get("pages", {}).items():
                    revs = pinfo.get("revisions", [])
                    if revs:
                        txt = revs[0].get("*", "")
                        n_kss = sum(1 for ch in txt if 0x18B00 <= ord(ch) <= 0x18CFF)
                        if n_kss >= 10:
                            fn = f"mul_ws_{pid}.txt"
                            if not (EXT / "khitan" / fn).exists():
                                (EXT / "khitan" / fn).write_text(f"# TITLE: {title}\n{txt}", encoding="utf-8")
                                print(f"     Saved {title} ({n_kss} KSS chars) -> {fn}")

    # 4. Inspect mongoliancorpus_index.html for API URL to fetch Secret History of the Mongols!
    print("\n4. Inspecting mongoliancorpus.org for Middle Mongolian API / data...")
    mc_html = (EXT / "mongolic" / "mongoliancorpus_index.html").read_text(encoding="utf-8", errors="ignore")
    # Try common API endpoints on mongoliancorpus.org
    for ep in [
        "https://mongoliancorpus.org/api/text/SH",
        "https://mongoliancorpus.org/api/texts/SH",
        "https://mongoliancorpus.org/data/SH.json",
        "https://mongoliancorpus.org/static/SH.json",
    ]:
        ok, n = fetch(ep, EXT / "mongolic" / ("mc_" + ep.split("/")[-1] + ".json"))
        if ok:
            print(f"   HIT! {ep} ({n:,d} B)")
    # Also check JS bundle links in mongoliancorpus_index.html
    js_links = re.findall(r'src="([^"]+\.js)"', mc_html)
    print(f"   mongoliancorpus JS links: {js_links[:5]}")

    # 5. Fetch CLDF / GitHub Mongolic & Dagur comparative wordlists + UDHR negative control (Basque)
    print("\n5. Fetching comparative Mongolic/Dagur & unrelated-language negative control...")
    extra_urls = {
        "udhr_basque.xml": "https://raw.githubusercontent.com/unicode-org/udhr/main/xml/udhr_eus.xml",
        "udhr_khalkha_cyrl.xml": "https://raw.githubusercontent.com/unicode-org/udhr/main/xml/udhr_khk.xml",
        "udhr_swahili.xml": "https://raw.githubusercontent.com/unicode-org/udhr/main/xml/udhr_swh.xml",
    }
    for fn, url in extra_urls.items():
        ok, n = fetch(url, EXT / "mongolic" / fn)
        print(f"   {'OK' if ok else 'FAIL'} {fn} ({n:,d} B)")


if __name__ == "__main__":
    main()
