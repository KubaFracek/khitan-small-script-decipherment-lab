"""Download primary public Khitan Small Script, Kane 2009, Middle Mongolian, Dagur/Mongolic,
and Middle Chinese corpora into D:\\Dev\\BYBLOS\\Pismo Małe Kitanów\\data\\external\\."""
from __future__ import annotations

import json
import pathlib
import requests

ROOT = pathlib.Path(__file__).resolve().parents[2]
EXT = ROOT / "data" / "external"
for sub in ("khitan", "mongolic", "chinese"):
    (EXT / sub).mkdir(parents=True, exist_ok=True)

HEADERS = {"User-Agent": "KhitanDeciphermentLab/1.0 (academic non-commercial research)"}


def fetch(url: str, dest: pathlib.Path) -> tuple[bool, int]:
    try:
        r = requests.get(url, headers=HEADERS, timeout=30)
        if r.status_code == 200 and len(r.content) > 100:
            dest.write_bytes(r.content)
            return True, len(r.content)
        print(f"  [HTTP {r.status_code}] {url} ({len(r.content)} B)")
        return False, len(r.content)
    except Exception as e:
        print(f"  [ERR] {url}: {e}")
        return False, 0


def main():
    manifest = {}

    # 1. Inspect Frostbyrne/khitan-graphemes repo tree via GitHub API to get all data files!
    print("1. Fetching Frostbyrne/khitan-graphemes corpus & reference files...")
    r_tree = requests.get(
        "https://api.github.com/repos/Frostbyrne/khitan-graphemes/git/trees/main?recursive=1",
        headers=HEADERS,
        timeout=20,
    )
    if r_tree.status_code == 200:
        tree = r_tree.json().get("tree", [])
        data_files = [
            x["path"]
            for x in tree
            if x["type"] == "blob"
            and (x["path"].startswith("data/") or x["path"].endswith(".json") or x["path"].endswith(".csv") or x["path"].endswith(".tsv"))
        ]
        print(f"   Found {len(data_files)} data/json/csv files in Frostbyrne/khitan-graphemes: {data_files[:15]}")
        for rel in data_files:
            raw_url = f"https://raw.githubusercontent.com/Frostbyrne/khitan-graphemes/main/{rel}"
            safe_name = "frostbyrne_" + rel.replace("/", "_")
            ok, n = fetch(raw_url, EXT / "khitan" / safe_name)
            manifest[safe_name] = {"url": raw_url, "ok": ok, "bytes": n}

    # 2. BabelStone (Andrew West): Official Kane 2009 380-glyph list + Unicode texts (Langjun bilingual, Bronze Mirror)
    print("2. Fetching BabelStone Kane 2009 list & Unicode Khitan Small Script texts...")
    babel_urls = {
        "babelstone_kane2009.html": "https://www.babelstone.co.uk/Khitan/Kane2009List.html",
        "babelstone_index.html": "https://www.babelstone.co.uk/Khitan/",
        "babelstone_langjun.html": "https://www.babelstone.co.uk/Khitan/Langjun.html",
        "babelstone_mirror.html": "https://www.babelstone.co.uk/Khitan/Mirror.html",
    }
    for fn, url in babel_urls.items():
        ok, n = fetch(url, EXT / "khitan" / fn)
        manifest[fn] = {"url": url, "ok": ok, "bytes": n}

    # 3. Check Chinese Wikisource for ALL Khitan Small Script Unicode epitaphs!
    print("3. Querying zh.wikisource.org API for all Khitan Small Script texts...")
    ws_api = "https://zh.wikisource.org/w/api.php"
    for cat in ["Category:契丹小字", "Category:契丹小字碑刻", "Category:辽代碑刻"]:
        r = requests.get(
            ws_api,
            params={"action": "query", "list": "categorymembers", "cmtitle": cat, "cmlimit": 100, "format": "json"},
            headers=HEADERS,
            timeout=20,
        )
        if r.status_code == 200:
            members = r.json().get("query", {}).get("categorymembers", [])
            if members:
                print(f"   Wikisource {cat}: {len(members)} pages -> {[m['title'] for m in members[:10]]}")
                manifest[f"ws_{cat}"] = [m["title"] for m in members]
                # Download wikitext of Khitan pages (those in 契丹小字 categories)
                if "契丹小字" in cat:
                    for m in members:
                        title = m["title"]
                        rr = requests.get(
                            ws_api,
                            params={"action": "query", "prop": "revisions", "rvprop": "content", "titles": title, "format": "json"},
                            headers=HEADERS,
                            timeout=20,
                        )
                        if rr.status_code == 200:
                            pages = rr.json().get("query", {}).get("pages", {})
                            for pid, pinfo in pages.items():
                                revs = pinfo.get("revisions", [])
                                if revs:
                                    txt = revs[0].get("*", "")
                                    # Check if contains Khitan Small Script Unicode U+18B00..U+18CFF
                                    n_kss = sum(1 for ch in txt if 0x18B00 <= ord(ch) <= 0x18CFF)
                                    if n_kss > 0:
                                        fn = f"wikisource_{pid}.txt"
                                        (EXT / "khitan" / fn).write_text(f"# TITLE: {title}\n{txt}", encoding="utf-8")
                                        print(f"     Saved {title} ({n_kss} KSS chars) -> {fn}")
                                        manifest[fn] = {"title": title, "n_kss_chars": n_kss}

    # 4. Middle Mongolian: Secret History of the Mongols (mongoliancorpus.org)
    print("4. Fetching Middle Mongolian (Secret History of the Mongols) & Dagur/Mongolic comparanda...")
    ok, n = fetch("https://mongoliancorpus.org/text/SH", EXT / "mongolic" / "secret_history_mongols.html")
    manifest["secret_history_mongols.html"] = {"url": "https://mongoliancorpus.org/text/SH", "ok": ok, "bytes": n}
    # Check if mongoliancorpus has other Middle Mongolian texts (e.g. Huayi Yiyu, Phags-pa)
    ok_idx, n_idx = fetch("https://mongoliancorpus.org/", EXT / "mongolic" / "mongoliancorpus_index.html")
    manifest["mongoliancorpus_index.html"] = {"ok": ok_idx, "bytes": n_idx}
    # ILCAA Mongolic Basic Vocabulary (Dagur + Classical Mongolian + Khalkha + Buryat!)
    ok_bv, n_bv = fetch("https://mongolicbv.aa-ken.jp/index.htm", EXT / "mongolic" / "ilcaa_mongolic_bv_index.html")
    manifest["ilcaa_mongolic_bv_index.html"] = {"ok": ok_bv, "bytes": n_bv}
    # Also fetch Mongolian UDHR & Dagur/Mongolic Swadesh/Wiktionary data if available
    ok_mn_udhr, n_mn = fetch("https://unicode.org/udhr/d/udhr_khk.txt", EXT / "mongolic" / "khalkha_udhr.txt")
    manifest["khalkha_udhr.txt"] = {"ok": ok_mn_udhr, "bytes": n_mn}

    # 5. Middle Chinese / Baxter-Sagart phonological reading table
    print("5. Fetching Baxter-Sagart Middle Chinese & Old Chinese reading table...")
    ok_bs, n_bs = fetch(
        "https://raw.githubusercontent.com/yawnoc/baxter-sagart-old-chinese/master/BaxterSagartOC2015-10-13.tsv",
        EXT / "chinese" / "baxter_sagart_mc_oc.tsv",
    )
    manifest["baxter_sagart_mc_oc.tsv"] = {"ok": ok_bs, "bytes": n_bs}

    # 6. Unrelated negative-control language (e.g. Swahili or Turkish or Basque UDHR / already have Old Rapa Nui!)
    ok_eu, n_eu = fetch("https://unicode.org/udhr/d/udhr_eus.txt", EXT / "mongolic" / "basque_ctrl_udhr.txt")
    manifest["basque_ctrl_udhr.txt"] = {"ok": ok_eu, "bytes": n_eu}

    (EXT / "sources_manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    print("\n=== FETCH SUMMARY ===")
    for k, v in manifest.items():
        if isinstance(v, dict) and "ok" in v:
            print(f"  {k:<42} ok={v['ok']}  bytes={v['bytes']:,d}")


if __name__ == "__main__":
    main()
