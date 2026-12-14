"""Build structured Liao/Jin Historical Onomasticon (data/processed/liao_jin_onomasticon.json)
from public-domain Liao Shi (遼史) and Jin Shi (金史) Wikisource chapters,
with 10th-12th c. Liao Northern Late Middle Chinese / Early Mandarin phonology
derived from Baxter-Sagart MC (primary) + Unicode Unihan kTang/kCantonese/kMandarin (fallback).

Categories:
  - OFFICIAL_TITLE
  - PREFECTURE_TOPONYM
  - REIGN_ERA_DYNASTY
  - BIOGRAPHICAL_PERSON_CLAN (tagged with linked_epitaphs & source_chapter for O2 Cross-Biography Test)
"""
from __future__ import annotations

import json
import pathlib
import re
import unicodedata
from collections import Counter, defaultdict
from typing import Any

ROOT = pathlib.Path(__file__).resolve().parents[2]
PROC_DIR = ROOT / "data" / "processed"
EXT_ZH = ROOT / "data" / "external" / "chinese"
DEFAULT_SCRATCH = pathlib.Path(
    r"C:\Users\Szczepan\.gemini\antigravity\brain\71030efb-97d3-43d1-b68b-9a61214a8c47\scratch\open_sources\liaoshi"
)
OUT_PATH = PROC_DIR / "liao_jin_onomasticon.json"

# ---------------------------------------------------------------------------
# 1. Wikisource markup cleaner & CJK helpers
# ---------------------------------------------------------------------------
STOP_PROSE_CHARS = set(
    "之於以爲為有無其而則者也曰等及與皆乃又遂既所至從在如自各置設屬改名故本治分領隸統初後入出遷徙廢併復更賜封贈追加授拜除補升轉歷終卒年月日歲子父母兄弟孫祖妻女人名民皆凡因並仍即此彼或且但亦猶蓋嘗曾未不弗莫非勿毋何誰豈安焉哉乎矣耳兮"
    "一二三四五六七八九十百千萬億兩雙半幾多少大小上下前後左右中外內東西南北"
    "今昔古舊新初末終始立建起開定平破克降伐征討擊敗走擒斬殺獲執掠叛亂逃亡奔歸還來往行去止留居處坐臥"
    "聞見視觀言說語問對奏表上書詔敕命諭戒遣使召徵聘貢朝賀宴獵畋遊幸巡"
    "公私財帛賦稅役戶口兵馬騎步舟車器械城郭宮殿廟陵寺觀橋梁道路"
    "時處方隅境地界區里步丈尺頃畝斗石斤兩匹貫錢銀金銅鐵木石土火水風雨雪雲雷"
)

# Directional / cardinal & numeric prefixes legitimately allowed in Liao/Jin place & title names
ALLOWED_GEO_PREFIX = set("東西南北上中下大小新舊古白黑青赤黃紅金銀玉鐵龍鳳虎馬牛羊鹿熊鶴燕遼燕雲薊幽平營順檀涿易蔚朔應武寰儒歸奉慶祖懷永饒義錦興彰宣咸泰長韓同雙盧蓋復海辰耀濱祺遂通臨大析乾顯瀋宜貴清寧安平定遠廣寧武寧靜德勝保順義昌樂和盛豐瑞祥嘉福壽康泰興隆昌盛永安寧靜")
ALLOWED_TITLE_PREFIX = set("南北東西左右前後大小上中下內外正副同知檢校行守兼攝權判領總都監使司尚中門侍樞宣翰林殿前龍虎金吾武衛驍騎驃騎鎮國輔國奉國定遠懷遠寧遠昭武明威宣威廣威忠武顯武壯武銀青金紫光祿崇祿開府特進太少")


def clean_wiki(txt: str) -> str:
    txt = re.sub(r"\{\{header2[\s\S]*?\}\}", "", txt)
    txt = re.sub(r"\{\{footer[\s\S]*?\}\}", "", txt)
    txt = re.sub(r"\{\{Textquality\|[^}]*\}\}", "", txt)
    txt = re.sub(r"\{\{YL\|([^|}]+)(?:\|[^}]*)?\}\}", r"\1", txt)
    txt = re.sub(r"\{\{\*\|([^}]*)\}\}", r"\1", txt)
    txt = re.sub(r"\{\{[^}]*\}\}", "", txt)
    txt = re.sub(r"-\{([^}]+)\}-", r"\1", txt)
    txt = re.sub(r"\[\[[^|\]]+\|([^\]]+)\]\]", r"\1", txt)
    txt = re.sub(r"\[\[([^\]]+)\]\]", r"\1", txt)
    txt = re.sub(r"<[^>]+>", "", txt)
    txt = txt.replace("__TOC__", "")
    # Normalize variant glyphs common in Wikisource
    txt = txt.replace("裏", "里").replace("註", "注").replace("爲", "為").replace("髙", "高").replace("淸", "清").replace("歳", "歲").replace("絶", "絕").replace("衞", "衛").replace("叠", "疊").replace("於越", "于越")
    return txt


def strip_pinyin_tones(py: str) -> str:
    """Convert accented pinyin to clean ASCII + ü."""
    s = py.lower().strip()
    # Replace v/ü accented variants first
    for ch in ("ǖ", "ǘ", "ǚ", "ǜ"):
        s = s.replace(ch, "ü")
    out = []
    for c in s:
        if c == "ü":
            out.append("ü")
        else:
            decomp = unicodedata.normalize("NFD", c)
            base = "".join(x for x in decomp if unicodedata.category(x) != "Mn")
            out.append(base)
    return re.sub(r"[^a-zü]", "", "".join(out))


# ---------------------------------------------------------------------------
# 2. Liao Northern Late Middle Chinese (10th-12th c.) Phonological Engine
# ---------------------------------------------------------------------------
class LiaoPhonologyEngine:
    """Derives 10th-12th c. Liao Northern Late Middle Chinese / Early Mandarin
    phonological transcriptions preserving documented Liao-Khitan correspondences:
      1. Initial ng- preserved (銀 ngin, 御 ngü, 元 ngüan, 義 ngi, 魏 ngui)
      2. Unpalatalized velars k/kh/g/h/x before i/ü (檢 kiem, 乾 kien, 軍 gün, 經 king, 校 kiau, 薊 ki)
      3. Bilabial p/b for labiodental f- (夫 pu, 奉 pung, 府 pu, 駙 pu, 防 pang, 副 pu)
      4. Final -m preserved distinct from -n/-ng (檢 kiem, 兼 kem, 咸 ham, 臨 lim, 錦 kim, 南 nam)
      5. Entering tone -p/-t/-k preserved as coda (-b/-d/-g/-h/-r) WITH eroded open variant
      6. Front rounded /ö, ü/ preserved to align with EXP07 /ö, ü/ Khitan phonology
    """

    # Explicit scholarly overrides for high-frequency Liao/Jin characters with
    # polyphonic or historically fixed readings in Liao Chinese (Kane 2009; Pulleyblank 1984)
    EXPLICIT_READINGS: dict[str, tuple[str, list[str]]] = {
        "耶": ("ie", ["ie", "ye"]),
        "律": ("lü", ["lü", "lu", "lüt"]),
        "蕭": ("siau", ["siau", "sio"]),
        "遼": ("liau", ["liau", "lio"]),
        "契": ("ki", ["ki", "qid", "kit"]),
        "丹": ("dan", ["dan", "tan"]),
        "大": ("dai", ["dai", "da", "tai"]),
        "太": ("tai", ["tai", "dai"]),
        "夫": ("pu", ["pu", "fu"]),
        "府": ("pu", ["pu", "fu"]),
        "副": ("pu", ["pu", "fu"]),
        "傅": ("pu", ["pu", "fu"]),
        "奉": ("pung", ["pung", "fung"]),
        "封": ("pung", ["pung", "fung"]),
        "防": ("pang", ["pang", "fang"]),
        "撫": ("pu", ["pu", "fu"]),
        "輔": ("pu", ["pu", "fu"]),
        "駙": ("pu", ["pu", "fu"]),
        "檢": ("kiem", ["kiem", "giem", "kem"]),
        "校": ("kiau", ["kiau", "giau", "hiau"]),
        "兼": ("kiem", ["kiem", "kem", "giem"]),
        "崇": ("cung", ["cung", "caung", "chung"]),
        "祿": ("luh", ["luh", "luk", "lu"]),
        "銀": ("ngin", ["ngin", "yin"]),
        "青": ("cing", ["cing", "sing"]),
        "節": ("zie", ["zie", "ziet", "cie"]),
        "度": ("du", ["du", "tu"]),
        "使": ("shi", ["shi", "sh", "si"]),
        "中": ("jung", ["jung", "chung"]),
        "書": ("shü", ["shü", "siu", "shu"]),
        "令": ("ling", ["ling", "leng"]),
        "尚": ("shang", ["shang", "cang"]),
        "侍": ("shi", ["shi", "si"]),
        "相": ("siang", ["siang", "xiang"]),
        "公": ("gung", ["gung", "kung"]),
        "將": ("siang", ["siang", "jiang", "ziang"]),
        "軍": ("gün", ["gün", "kiün", "gun"]),
        "王": ("ong", ["ong", "wang", "uang"]),
        "國": ("gui", ["gui", "gok", "gu"]),
        "宣": ("syüan", ["syüan", "süan", "suan"]),
        "懿": ("ii", ["ii", "i", "yi"]),
        "乾": ("kien", ["kien", "gien", "kan"]),
        "陵": ("ling", ["ling"]),
        "梁": ("liang", ["liang"]),
        "山": ("san", ["san", "shan"]),
        "醴": ("li", ["li"]),
        "陽": ("iang", ["iang", "yang"]),
        "通": ("tung", ["tung"]),
        "判": ("pan", ["pan"]),
        "聖": ("sheng", ["sheng", "shng", "sing"]),
        "承": ("cing", ["cing", "ching", "shing"]),
        "天": ("tien", ["tien", "ten"]),
        "后": ("heu", ["heu", "hou", "hu"]),
        "皇": ("huang", ["huang", "xuang", "hong"]),
        "帝": ("di", ["di", "ti"]),
        "海": ("xai", ["xai", "hai"]),
        "興": ("hing", ["hing", "sing", "xing"]),
        "慶": ("king", ["king", "ging"]),
        "京": ("ging", ["ging", "king"]),
        "州": ("jiu", ["jiu", "ju", "ceu"]),
        "縣": ("hyüan", ["hyüan", "hien", "xien"]),
        "路": ("lu", ["lu"]),
        "城": ("cing", ["cing", "cheng", "shing"]),
        "衛": ("ui", ["ui", "wei"]),
        "龍": ("liung", ["liung", "lung"]),
        "虎": ("xu", ["xu", "hu"]),
        "招": ("jau", ["jau", "chau"]),
        "討": ("tau", ["tau", "dau"]),
        "樞": ("shu", ["shu", "shü", "cu"]),
        "密": ("mi", ["mi", "mit", "mid"]),
        "留": ("liu", ["liu"]),
        "守": ("shiu", ["shiu", "shu", "seu"]),
        "都": ("du", ["du", "tu"]),
        "統": ("tung", ["tung", "dung"]),
        "經": ("king", ["king", "ging"]),
        "略": ("liaü", ["liaü", "liau", "liak"]),
        "郎": ("lang", ["lang"]),
        "君": ("gün", ["gün", "kiün", "gun"]),
        "林": ("lim", ["lim", "lin"]),
        "牙": ("nga", ["nga", "ia", "ya"]),
        "惕": ("ti", ["ti", "tik"]),
        "隱": ("in", ["in", "yin"]),
        "詳": ("siang", ["siang", "ziang"]),
        "穩": ("un", ["un", "uen", "wen"]),
        "于": ("yü", ["yü", "yu", "ü"]),
        "越": ("yüe", ["yüe", "yüet", "yue"]),
        "秦": ("sin", ["sin", "cin", "zin"]),
        "晉": ("zin", ["zin", "cin", "jin"]),
        "齊": ("ci", ["ci", "zi", "si"]),
        "楚": ("cu", ["cu", "chu"]),
        "燕": ("ien", ["ien", "yen"]),
        "趙": ("jau", ["jau", "cau"]),
        "韓": ("xan", ["xan", "han"]),
        "隋": ("sui", ["sui", "zui"]),
        "吳": ("ngu", ["ngu", "wu", "u"]),
        "許": ("hyü", ["hyü", "hü", "sü"]),
        "蘭": ("lan", ["lan"]),
        "陵": ("ling", ["ling"]),
        "漆": ("ci", ["ci", "cit", "si"]),
        "水": ("shui", ["shui", "sui"]),
        "觀": ("guan", ["guan", "kuan"]),
        "音": ("im", ["im", "in", "yim"]),
        "敵": ("di", ["di", "dik", "ti"]),
        "迪": ("di", ["di", "dik", "ti"]),
        "烈": ("lie", ["lie", "liet", "le"]),
        "仁": ("rin", ["rin", "ren", "nin"]),
        "先": ("sien", ["sien", "sen"]),
        "室": ("shi", ["shi", "shit", "si"]),
        "魯": ("lu", ["lu"]),
        "胡": ("xu", ["xu", "hu"]),
        "篤": ("du", ["du", "duk", "tu"]),
        "睹": ("du", ["du", "tu"]),
        "斤": ("gin", ["gin", "kin"]),
        "高": ("gau", ["gau", "kau"]),
        "十": ("shib", ["shib", "shi", "sip"]),
        "知": ("ji", ["ji", "chi", "ti"]),
        "古": ("gu", ["gu", "ku"]),
        "匡": ("kuang", ["kuang", "kiuang"]),
        "嗣": ("si", ["si", "zi"]),
        "德": ("de", ["de", "dek", "te"]),
        "讓": ("riang", ["riang", "niang", "rang"]),
        "昌": ("chang", ["chang", "cang"]),
        "隆": ("lung", ["lung", "liung"]),
        "運": ("yün", ["yün", "yun", "ün"]),
        "威": ("ui", ["ui", "wei"]),
        "源": ("ngüan", ["ngüan", "yüan", "yuan"]),
        "凝": ("nging", ["nging", "ning"]),
        "撒": ("sa", ["sa", "sat", "sar"]),
        "離": ("li", ["li"]),
        "喝": ("xa", ["xa", "xat", "ha"]),
        "宗": ("zung", ["zung", "cung"]),
        "弼": ("bi", ["bi", "bit", "pi"]),
        "仲": ("jung", ["jung", "chung"]),
        "恭": ("gung", ["gung", "kung"]),
        "重": ("cung", ["cung", "jung", "chung"]),
        "熙": ("hi", ["hi", "xi", "si"]),
        "清": ("cing", ["cing", "sing"]),
        "寧": ("ning", ["ning"]),
        "咸": ("xam", ["xam", "ham"]),
        "雍": ("yung", ["yung", "ung"]),
        "康": ("kang", ["kang"]),
        "安": ("an", ["an"]),
        "壽": ("shiu", ["shiu", "shu", "seu"]),
        "會": ("xui", ["xui", "hui"]),
        "統": ("tung", ["tung"]),
        "開": ("kai", ["kai"]),
        "泰": ("tai", ["tai"]),
        "平": ("ping", ["ping", "bing"]),
        "景": ("ging", ["ging", "king"]),
        "福": ("puk", ["puk", "pu", "fu"]),
        "保": ("bau", ["bau", "pau"]),
        "亨": ("xeng", ["xeng", "heng", "hang"]),
        "神": ("shin", ["shin", "shen"]),
        "冊": ("ce", ["ce", "cek", "che"]),
        "贊": ("zan", ["zan", "can"]),
        "顯": ("hien", ["hien", "xien", "sien"]),
        "天": ("tien", ["tien"]),
        "收": ("shiu", ["shiu", "shu"]),
        "輔": ("pu", ["pu", "fu"]),
        "牌": ("pai", ["pai", "bai"]),
        "印": ("in", ["in", "yin"]),
        "司": ("si", ["si", "zi"]),
        "徒": ("tu", ["tu", "du"]),
        "空": ("kung", ["kung", "gung"]),
        "尉": ("ui", ["ui", "wei"]),
        "師": ("shi", ["shi", "sh", "si"]),
        "工": ("gung", ["gung", "kung"]),
        "戶": ("xu", ["xu", "hu"]),
        "吏": ("li", ["li"]),
        "禮": ("li", ["li"]),
        "兵": ("bing", ["bing", "ping"]),
        "刑": ("hing", ["hing", "xing"]),
        "部": ("bu", ["bu", "pu"]),
        "殿": ("dien", ["dien", "tien"]),
        "點": ("diem", ["diem", "tiem"]),
        "金": ("gim", ["gim", "kim"]),
        "吾": ("ngu", ["ngu", "wu", "u"]),
        "上": ("shang", ["shang", "cang"]),
        "下": ("xia", ["xia", "ha"]),
        "北": ("bek", ["bek", "bu", "be"]),
        "南": ("nam", ["nam", "nan"]),
        "東": ("dung", ["dung", "tung"]),
        "西": ("si", ["si", "sei"]),
        "左": ("zo", ["zo", "co"]),
        "右": ("iu", ["iu", "yu", "yiu"]),
        "同": ("tung", ["tung", "dung"]),
        "章": ("jang", ["jang", "chang"]),
        "事": ("shi", ["shi", "si"]),
        "參": ("cam", ["cam", "can"]),
        "政": ("jing", ["jing", "cheng"]),
        "刺": ("ci", ["ci", "si"]),
        "史": ("shi", ["shi", "si"]),
        "御": ("ngü", ["ngü", "ngiu", "yü"]),
        "玉": ("ngü", ["ngü", "yü", "yu"]),
        "元": ("ngüan", ["ngüan", "yüan", "yuan"]),
        "義": ("ngi", ["ngi", "i", "yi"]),
        "魏": ("ngui", ["ngui", "ui", "wei"]),
        "瀋": ("shim", ["shim", "shin", "shen"]),
        "錦": ("gim", ["gim", "kim"]),
        "臨": ("lim", ["lim", "lin"]),
        "潢": ("xuang", ["xuang", "huang"]),
        "析": ("si", ["si", "sik"]),
        "津": ("zin", ["zin", "cin"]),
        "薊": ("gi", ["gi", "ki"]),
        "檀": ("tan", ["tan", "dan"]),
        "涿": ("jok", ["jok", "jo", "juo"]),
        "順": ("shün", ["shün", "shun"]),
        "雲": ("yün", ["yün", "yun", "ün"]),
        "朔": ("shok", ["shok", "sho", "suo"]),
        "應": ("ing", ["ing", "ying"]),
        "蔚": ("yü", ["yü", "ui", "wei"]),
        "歸": ("gui", ["gui", "kui"]),
        "化": ("xua", ["xua", "hua"]),
        "儒": ("rü", ["rü", "ru", "niu"]),
        "祖": ("zu", ["zu", "cu"]),
        "懷": ("xuai", ["xuai", "huai"]),
        "永": ("yung", ["yung", "iung"]),
        "饒": ("riau", ["riau", "niau", "rau"]),
        "宥": ("iu", ["iu", "yu"]),
        "塌": ("ta", ["ta", "tap", "tab"]),
        "母": ("mu", ["mu", "mo"]),
        "彰": ("jang", ["jang", "chang"]),
        "武": ("mu", ["mu", "u", "wu"]),
        "渤": ("bo", ["bo", "bot", "bu"]),
        "察": ("cha", ["cha", "chat", "ca"]),
        "團": ("tuan", ["tuan", "duan"]),
        "練": ("lien", ["lien", "len"]),
        "禦": ("ngü", ["ngü", "yü"]),
        "馬": ("ma", ["ma"]),
        "沙": ("sha", ["sha", "sa"]),
        "里": ("li", ["li"]),
        "撻": ("ta", ["ta", "tat", "da"]),
        "乙": ("i", ["i", "it", "yi"]),
        "辛": ("sin", ["sin"]),
        "濬": ("syün", ["syün", "sün", "zün"]),
        "浚": ("syün", ["syün", "sün", "zün"]),
        "惠": ("xui", ["xui", "hui"]),
        "孝": ("xiau", ["xiau", "hiau"]),
        "穆": ("mu", ["mu", "muk", "mo"]),
        "婆": ("po", ["po", "bo"]),
        "盧": ("lu", ["lu"]),
        "火": ("xo", ["xo", "ho", "huo"]),
        "頭": ("teu", ["teu", "tou", "du"]),
        "霸": ("ba", ["ba", "pa"]),
        "易": ("i", ["i", "ik", "yi"]),
        "平": ("ping", ["ping", "bing"]),
        "幽": ("iu", ["iu", "yiu"]),
        "營": ("ing", ["ing", "ying"]),
        "遼": ("liau", ["liau", "lio"]),
    }

    def __init__(self, scratch_dir: pathlib.Path = DEFAULT_SCRATCH) -> None:
        self.bs: dict[str, list[tuple[str, str]]] = {}
        bs_path = EXT_ZH / "baxter_sagart_mc_oc.tsv"
        with bs_path.open(encoding="utf-8") as f:
            next(f)
            for ln in f:
                p = ln.split("\t")
                if len(p) >= 6:
                    self.bs.setdefault(p[0], []).append((p[1].strip(), p[2].strip()))

        self.unihan: dict[str, dict[str, str]] = {}
        uni_path = scratch_dir / "Unihan_Readings.txt"
        if uni_path.exists():
            with uni_path.open(encoding="utf-8") as f:
                for ln in f:
                    if ln.startswith("U+"):
                        p = ln.strip().split("\t")
                        if len(p) >= 3 and p[1] in ("kMandarin", "kCantonese", "kTang"):
                            ch = chr(int(p[0][2:], 16))
                            self.unihan.setdefault(ch, {})[p[1]] = p[2]

    def _from_baxter(self, mc: str, pinyin: str) -> tuple[str, list[str]]:
        s = re.sub(r"[HX]$", "", mc.strip())
        py = strip_pinyin_tones(pinyin)

        # Preserve initial ng- and bilabial p/b for modern f-
        is_labiodental = py.startswith("f")
        has_front_round = (
            "ü" in py
            or py.startswith(("yu", "ju", "qu", "xu", "lü", "nü"))
            or any(x in s for x in ("jwen", "jwet", "jwo", "jun", "jwon", "lwit", "sjwe", "kjwe"))
        )

        # Convert Baxter ASCII MC to Liao Northern LMC
        # CRITICAL: handle palatals/retroflexes and medial 'j' BEFORE introducing phonetic 'j'!
        out = s
        # First collapse Baxter vowel/coda compounds with 'j'
        out = out.replace("juwng", "ung").replace("jowng", "ung").replace("uwng", "ung").replace("owng", "ung")
        out = out.replace("uwk", "uk").replace("owk", "ok").replace("iwk", "ik")
        # Convert Baxter consonant clusters using uppercase placeholders for new 'j'/'zh'
        repl = [
            ("tsyh", "ch"), ("tsy", "ZH"), ("dzy", "ZH"), ("zy", "sh"), ("sy", "sh"),
            ("tsrh", "ch"), ("tsr", "ZH"), ("dzr", "c"), ("sr", "sh"), ("zr", "sh"),
            ("trh", "ch"), ("tr", "ZH"), ("dr", "ZH"),
            ("ny", "r"), ("tsh", "c"), ("ts", "z"), ("dz", "z"),
            ("kh", "k"), ("gh", "g"), ("ph", "p"), ("th", "t"),
            ("'", ""), ("+", ""), ("æ", "a"), ("ɛ", "e"), ("ɨ", "i"),
        ]
        for a, b in repl:
            out = out.replace(a, b)

        # Now convert remaining Baxter medial j/w (guaranteed to be glides, never initials!)
        out = out.replace("jw", "yü" if has_front_round else "u")
        out = out.replace("ji", "i").replace("j", "i")
        out = out.replace("ZH", "j")
        out = out.replace("ew", "iau").replace("aw", "au").replace("uw", "iu").replace("ow", "ou")
        out = out.replace("oj", "ai").replace("aj", "ai").replace("ej", "ei").replace("ij", "i").replace("uj", "ui")
        out = re.sub(r"[^a-zü]", "", out.lower())
        out = re.sub(r"([aeiouü])\1+", r"\1", out)
        if not out:
            out = py or "a"

        # If front-rounded in Liao Chinese, ensure ü is present when appropriate
        if has_front_round and "ü" not in out:
            if out.endswith("un"):
                out = out[:-2] + "ün"
            elif out.endswith("u"):
                out = out[:-1] + "ü"
            elif "ua" in out:
                out = out.replace("ua", "üa", 1)

        variants = [out]
        # Entering tone erosion variant (-p/-t/-k -> open or -h)
        if out.endswith(("p", "t", "k")) and len(out) >= 2:
            if out.endswith("k"):
                variants.append(out[:-1] + "h")
            variants.append(out[:-1])
        # Labiodental f- <-> p- variant
        if is_labiodental:
            if out.startswith(("p", "b")):
                variants.append("f" + out[1:])
            elif out.startswith("f"):
                variants.insert(0, "p" + out[1:])
                out = variants[0]
        # ng- attrition variant
        if out.startswith("ng") and len(out) >= 3:
            variants.append(out[2:])
        # Add clean Mandarin-like Liao variant if onset is compatible (preserving unpalatalized k/g/h!)
        if py and not (py.startswith(("j", "q", "x")) and out.startswith(("k", "g", "h", "x"))):
            if py not in variants and not (out.endswith("m") and py.endswith("n")):
                if len(variants) < 3:
                    variants.append(py)

        # Deduplicate preserving order
        seen = set()
        uniq = []
        for v in variants:
            v = re.sub(r"[^a-zöü]", "", v)
            if v and v not in seen:
                seen.add(v)
                uniq.append(v)
        return uniq[0], uniq[:3]

    def _from_unihan(self, ch: str) -> tuple[str, list[str]]:
        rec = self.unihan.get(ch, {})
        mand_raw = rec.get("kMandarin", "").split()[0] if rec.get("kMandarin") else ""
        cant_raw = rec.get("kCantonese", "").split()[0] if rec.get("kCantonese") else ""
        tang_raw = rec.get("kTang", "").split()[0] if rec.get("kTang") else ""

        py = strip_pinyin_tones(mand_raw)
        cant = re.sub(r"[0-9]", "", cant_raw.lower())
        tang = strip_pinyin_tones(tang_raw.lstrip("*").replace("ɑ", "a").replace("ɛ", "e").replace("ə", "e").replace("ɔ", "o").replace("ŋ", "ng"))

        # Start from Northern Mandarin base, then restore Liao LMC features from Cantonese/Tang
        base = py or tang or cant
        if not base:
            return "", []

        # Restore front-rounded ü for ju/qu/xu/yu
        if base.startswith(("yu", "ju", "qu", "xu")):
            base = base[:1] + "ü" + base[2:] if base[0] in "jqx" else "yü" + base[2:]

        # Restore unpalatalized velar k/g/h before i/ü if Cantonese/Tang shows velar
        if base.startswith(("j", "q")) and (cant.startswith(("g", "k")) or tang.startswith(("g", "k"))):
            base = "k" + base[1:]
        elif base.startswith("x") and (cant.startswith("h") or tang.startswith(("h", "x"))):
            base = "h" + base[1:]
        # Restore initial ng- if Cantonese starts with ng
        if cant.startswith("ng") and not base.startswith("ng"):
            base = "ng" + base.lstrip("yw")
        # Restore bilabial p- for f-
        is_f = py.startswith("f")
        if is_f:
            base = "p" + base[1:]
        # Restore final -m if Cantonese/Tang ends in -m
        if (cant.endswith("m") or tang.endswith("m")) and base.endswith("n"):
            base = base[:-1] + "m"
        # Restore entering tone coda -p/-t/-k if Cantonese/Tang has it
        ent_coda = ""
        for src in (tang, cant):
            if src.endswith(("p", "t", "k")):
                ent_coda = src[-1]
                break

        variants = []
        if ent_coda and not base.endswith(("p", "t", "k", "n", "m", "ng")):
            variants.append(base + ent_coda)
            if ent_coda == "k":
                variants.append(base + "h")
        variants.append(base)
        if is_f and py:
            variants.append(py)
        if base.startswith("ng") and len(base) >= 3:
            variants.append(base[2:])

        seen = set()
        uniq = []
        for v in variants:
            v = re.sub(r"[^a-zöü]", "", v)
            if v and v not in seen:
                seen.add(v)
                uniq.append(v)
        return (uniq[0], uniq[:3]) if uniq else ("", [])

    def transcribe_char(self, ch: str) -> tuple[str, list[str], str]:
        """Return (canonical_liao_syl, variants, source_tag)."""
        if ch in self.EXPLICIT_READINGS:
            c, vs = self.EXPLICIT_READINGS[ch]
            return c, list(vs), "curated_liao_lmc"
        if ch in self.bs:
            py, mc = self.bs[ch][0]
            c, vs = self._from_baxter(mc, py)
            return c, vs, "baxter_sagart_mc"
        c, vs = self._from_unihan(ch)
        if c:
            return c, vs, "unihan_lmc_fallback"
        return "", [], "missing"

    def transcribe_entity(self, zh: str) -> dict[str, Any] | None:
        syls = []
        var_lists = []
        sources = []
        for ch in zh:
            c, vs, src = self.transcribe_char(ch)
            if not c:
                return None
            syls.append(c)
            var_lists.append(vs)
            sources.append(src)
        return {
            "liao_syls": syls,
            "liao_variants": var_lists,
            "phon_sources": sorted(set(sources)),
        }


# ---------------------------------------------------------------------------
# 3. Curated Core Liao/Jin Lists (strictly historical Liao Shi / Jin Shi data)
# ---------------------------------------------------------------------------
CURATED_REIGN_ERAS_DYNASTIES: list[tuple[str, str, str]] = [
    # Liao reign eras (907-1125 CE)
    ("神冊", "Liao_era_Shence_916_922", "Liao_Shi_Annals"),
    ("天贊", "Liao_era_Tianzan_922_926", "Liao_Shi_Annals"),
    ("天顯", "Liao_era_Tianxian_926_938", "Liao_Shi_Annals"),
    ("會同", "Liao_era_Huitong_938_947", "Liao_Shi_Annals"),
    ("大同", "Liao_era_Datong_947", "Liao_Shi_Annals"),
    ("天祿", "Liao_era_Tianlu_947_951", "Liao_Shi_Annals"),
    ("應曆", "Liao_era_Yingli_951_969", "Liao_Shi_Annals"),
    ("保寧", "Liao_era_Baoning_969_979", "Liao_Shi_Annals"),
    ("乾亨", "Liao_era_Qianheng_979_983", "Liao_Shi_Annals"),
    ("統和", "Liao_era_Tonghe_983_1012", "Liao_Shi_Annals"),
    ("開泰", "Liao_era_Kaitai_1012_1021", "Liao_Shi_Annals"),
    ("太平", "Liao_era_Taiping_1021_1031", "Liao_Shi_Annals"),
    ("景福", "Liao_era_Jingfu_1031_1032", "Liao_Shi_Annals"),
    ("重熙", "Liao_era_Chongxi_1032_1055", "Liao_Shi_Annals"),
    ("清寧", "Liao_era_Qingning_1055_1064", "Liao_Shi_Annals"),
    ("咸雍", "Liao_era_Xianyong_1065_1074", "Liao_Shi_Annals"),
    ("大康", "Liao_era_Dakang_1075_1084", "Liao_Shi_Annals"),
    ("太康", "Liao_era_Taikang_1075_1084", "Liao_Shi_Annals"),
    ("大安", "Liao_era_Daan_1085_1094", "Liao_Shi_Annals"),
    ("壽昌", "Liao_era_Shouchang_1095_1100", "Liao_Shi_Annals"),
    ("壽隆", "Liao_era_Shoulong_1095_1100", "Liao_Shi_Annals"),
    ("乾統", "Liao_era_Qiantong_1101_1110", "Liao_Shi_Annals"),
    ("天慶", "Liao_era_Tianqing_1111_1120", "Liao_Shi_Annals"),
    ("保大", "Liao_era_Baoda_1121_1125", "Liao_Shi_Annals"),
    # Early Jin reign eras (1115-1189 CE)
    ("收國", "Jin_era_Shouguo_1115_1116", "Jin_Shi_Annals"),
    ("天輔", "Jin_era_Tianfu_1117_1123", "Jin_Shi_Annals"),
    ("天會", "Jin_era_Tianhui_1123_1137", "Jin_Shi_Annals"),
    ("天眷", "Jin_era_Tianjuan_1138_1140", "Jin_Shi_Annals"),
    ("皇統", "Jin_era_Huangtong_1141_1149", "Jin_Shi_Annals"),
    ("天德", "Jin_era_Tiande_1149_1153", "Jin_Shi_Annals"),
    ("貞元", "Jin_era_Zhenyuan_1153_1156", "Jin_Shi_Annals"),
    ("正隆", "Jin_era_Zhenglong_1156_1161", "Jin_Shi_Annals"),
    ("大定", "Jin_era_Dading_1161_1189", "Jin_Shi_Annals"),
    # Dynasties, temple names, imperial titles
    ("大遼", "Great_Liao", "Liao_Shi"),
    ("大契丹", "Great_Khitan", "Liao_Shi"),
    ("契丹", "Khitan", "Liao_Shi"),
    ("大金", "Great_Jin", "Jin_Shi"),
    ("大唐", "Great_Tang", "Liao_Jin_Shi"),
    ("大宋", "Great_Song", "Liao_Shi"),
    ("女直", "Jurchen", "Liao_Shi"),
    ("渤海", "Bohai", "Liao_Shi"),
    ("高麗", "Goryeo", "Liao_Shi"),
    ("西夏", "Western_Xia", "Liao_Shi"),
    ("室韋", "Shiwei", "Liao_Shi"),
    ("太祖", "Emperor_Taizu", "Liao_Shi"),
    ("太宗", "Emperor_Taizong", "Liao_Shi"),
    ("世宗", "Emperor_Shizong", "Liao_Shi"),
    ("穆宗", "Emperor_Muzong", "Liao_Shi"),
    ("景宗", "Emperor_Jingzong", "Liao_Shi"),
    ("聖宗", "Emperor_Shengzong", "Liao_Shi"),
    ("興宗", "Emperor_Xingzong", "Liao_Shi"),
    ("道宗", "Emperor_Daozong", "Liao_Shi"),
    ("順宗", "Emperor_Shunzong", "Liao_Shi"),
    ("天祚", "Emperor_Tianzuo", "Liao_Shi"),
    ("承天", "Empress_Chengtian", "Liao_Shi_j71"),
    ("承天太后", "Empress_Dowager_Chengtian", "Liao_Shi_j71"),
    ("睿智", "Empress_Ruizhi", "Liao_Shi_j71"),
    ("欽哀", "Empress_Qinai", "Liao_Shi_j71"),
    ("仁懿", "Empress_Renyi", "Liao_Shi_j71"),
    ("仁懿皇后", "Empress_Renyi", "Liao_Shi_j71"),
    ("宣懿", "Empress_Xuanyi", "Liao_Shi_j71"),
    ("宣懿皇后", "Empress_Xuanyi", "Liao_Shi_j71"),
    ("懿德", "Empress_Yide", "Liao_Shi_j71"),
    ("懿德皇后", "Empress_Yide", "Liao_Shi_j71"),
    ("淳欽", "Empress_Chunqin", "Liao_Shi_j71"),
    ("應天", "Empress_Yingtian", "Liao_Shi_j71"),
    ("皇太后", "Empress_Dowager", "Liao_Shi_j71"),
    ("太皇太后", "Grand_Empress_Dowager", "Liao_Shi_j71"),
    ("皇帝", "Emperor", "Liao_Shi"),
    ("皇后", "Empress", "Liao_Shi"),
    ("太后", "Empress_Dowager", "Liao_Shi"),
    ("皇太子", "Crown_Prince", "Liao_Shi"),
    ("皇太弟", "Imperial_Younger_Brother_Heir", "Liao_Shi"),
    ("皇太叔", "Imperial_Uncle", "Liao_Shi"),
    ("皇弟", "Imperial_Younger_Brother", "Jin_Shi"),
    ("聖神", "Imperial_Epithet_Shengshen", "Liao_Shi"),
    ("孝文", "Imperial_Epithet_Xiaowen", "Liao_Shi"),
    ("孝章", "Imperial_Epithet_Xiaozhang", "Liao_Shi"),
    ("孝成", "Imperial_Epithet_Xiaocheng", "Liao_Shi"),
    ("孝貞", "Imperial_Epithet_Xiaozhen", "Liao_Shi"),
    ("宣簡", "Imperial_Epithet_Xuanjian", "Liao_Shi"),
]

CURATED_CORE_TITLES: list[tuple[str, str]] = [
    ("節度使", "military_commissioner"),
    ("觀察使", "surveillance_commissioner"),
    ("防禦使", "defense_commissioner"),
    ("團練使", "militia_training_commissioner"),
    ("招討使", "pacification_punitive_commissioner"),
    ("轉運使", "fiscal_transport_commissioner"),
    ("宣徽使", "commissioner_palace_affairs"),
    ("樞密使", "privy_council_commissioner"),
    ("樞密副使", "deputy_privy_commissioner"),
    ("樞密院", "privy_council"),
    ("刺史", "prefect"),
    ("留守", "regent_governor"),
    ("副留守", "deputy_regent_governor"),
    ("都統", "commander_in_chief"),
    ("經略", "pacification_commissioner"),
    ("經略使", "pacification_commissioner"),
    ("中書令", "chief_secretariat"),
    ("中書省", "secretariat"),
    ("中書", "secretariat"),
    ("尚書令", "chief_chancellery_department"),
    ("尚書", "minister_director"),
    ("侍中", "palace_attendant_chancellor"),
    ("侍郎", "vice_minister"),
    ("平章事", "grand_councillor"),
    ("同平章事", "joint_grand_councillor"),
    ("平章政事", "grand_councillor_state_affairs"),
    ("參知政事", "vice_grand_councillor"),
    ("檢校", "acting_inspector_honorific"),
    ("檢校太師", "acting_grand_preceptor"),
    ("檢校太傅", "acting_grand_mentor"),
    ("檢校太保", "acting_grand_guardian"),
    ("檢校太尉", "acting_grand_commandant"),
    ("檢校司徒", "acting_minister_education"),
    ("檢校司空", "acting_minister_works"),
    ("檢校尚書", "acting_minister"),
    ("銀青", "silver_green_prestige_rank"),
    ("金紫", "gold_purple_prestige_rank"),
    ("崇祿", "chonglu_prestige_rank"),
    ("光祿", "guanglu_prestige_rank"),
    ("大夫", "grand_master_daifu"),
    ("崇祿大夫", "grand_master_chonglu"),
    ("光祿大夫", "grand_master_guanglu"),
    ("銀青崇祿", "silver_green_chonglu"),
    ("金紫崇祿", "gold_purple_chonglu"),
    ("開府", "kaifu_prestige_rank"),
    ("特進", "tejin_prestige_rank"),
    ("太師", "grand_preceptor"),
    ("太傅", "grand_mentor"),
    ("太保", "grand_guardian"),
    ("太尉", "grand_commandant"),
    ("司徒", "minister_education"),
    ("司空", "minister_works"),
    ("司馬", "marshal_sima"),
    ("通判", "controller_general"),
    ("知州", "prefectural_magistrate"),
    ("知府", "metropolitan_prefect"),
    ("同知", "vice_administrator"),
    ("判官", "administrative_assistant"),
    ("推官", "judicial_investigator"),
    ("龍虎", "dragon_tiger_guard"),
    ("龍虎衛", "dragon_tiger_guard"),
    ("龍虎軍", "dragon_tiger_army"),
    ("金吾", "jinwu_guard"),
    ("金吾衛", "jinwu_guard"),
    ("上將軍", "supreme_general"),
    ("大將軍", "grand_general"),
    ("小將軍", "junior_general"),
    ("將軍", "general"),
    ("殿前", "palace_command"),
    ("都點檢", "chief_inspector_guard"),
    ("副點檢", "deputy_inspector_guard"),
    ("林牙", "linya_khitan_scholar_official"),
    ("惕隱", "tiyin_imperial_clan_chief"),
    ("夷離畢", "yilibi_judicial_chief"),
    ("夷離堇", "yilijin_tribal_chief"),
    ("詳穩", "xiangwen_commander"),
    ("于越", "yuyue_highest_khitan_rank"),
    ("大王", "great_prince"),
    ("國王", "state_prince"),
    ("郡王", "commandery_prince"),
    ("親王", "prince_of_blood"),
    ("國公", "state_duke"),
    ("郡公", "commandery_duke"),
    ("公主", "princess"),
    ("夫人", "lady_noblewoman"),
    ("駙馬", "imperial_son_in_law"),
    ("駙馬都尉", "imperial_son_in_law_commandant"),
    ("郎君", "young_gentleman_langjun"),
    ("沙里", "shari_khitan_noble_officer"),
    ("撻馬", "tama_retinue_officer"),
    ("宰相", "chancellor"),
    ("丞相", "prime_minister"),
    ("相公", "lord_minister_xianggong"),
    ("政事令", "chief_state_affairs"),
    ("承旨", "recipient_edicts"),
    ("翰林", "hanlin_academy"),
    ("學士", "academician"),
    ("都部署", "chief_commander_deployment"),
    ("副部署", "deputy_commander_deployment"),
    ("都監", "chief_supervisor"),
    ("工部", "ministry_works"),
    ("戶部", "ministry_revenue"),
    ("吏部", "ministry_personnel"),
    ("禮部", "ministry_rites"),
    ("兵部", "ministry_war"),
    ("刑部", "ministry_justice"),
    ("工部尚書", "minister_works"),
    ("戶部尚書", "minister_revenue"),
    ("吏部尚書", "minister_personnel"),
    ("禮部尚書", "minister_rites"),
    ("兵部尚書", "minister_war"),
    ("刑部尚書", "minister_justice"),
    ("牌印", "seals_and_tallies"),
    ("起居注", "imperial_diary_office"),
    ("宿衛", "palace_guard"),
    ("護衛", "bodyguard"),
    ("祗候", "attendant_official"),
    ("御史", "censor"),
    ("太守", "governor_taishou"),
    ("職方", "bureau_operations"),
    ("郎中", "director_bureau"),
    ("員外郎", "vice_director_bureau"),
    ("功臣", "meritorious_official"),
    ("上柱國", "supreme_pillar_of_state"),
    ("柱國", "pillar_of_state"),
    ("食邑", "fief_households"),
    ("實封", "actual_fief"),
    ("左僕射", "left_vice_director"),
    ("右僕射", "right_vice_director"),
    ("僕射", "vice_director"),
    ("北院", "northern_chancellery"),
    ("南院", "southern_chancellery"),
    ("北府", "northern_administration"),
    ("南府", "southern_administration"),
    ("橫帳", "horizontal_imperial_tent"),
    ("國舅", "imperial_maternal_uncles"),
    ("孟父", "elder_uncle_lineage"),
    ("仲父", "middle_uncle_lineage"),
    ("季父", "younger_uncle_lineage"),
    ("六院", "six_tribes_division"),
    ("五院", "five_tribes_division"),
    ("迭剌", "diela_tribe"),
    ("遙輦", "yaonian_lineage"),
    ("大賀", "dahe_lineage"),
    ("石烈", "shilie_khitan_district"),
    ("彌里", "mili_khitan_township"),
    ("宮使", "ordu_palace_commissioner"),
    ("節度副使", "deputy_military_commissioner"),
    ("觀察判官", "surveillance_assistant"),
    ("指揮使", "commander_guards"),
    ("統軍使", "army_commander"),
    ("都元帥", "grand_marshal"),
    ("副元帥", "deputy_marshal"),
    ("元帥", "marshal"),
    ("先鋒", "vanguard_commander"),
    ("馬步軍", "cavalry_and_infantry"),
    ("宣撫使", "pacification_envoy"),
    ("安撫使", "appeasement_envoy"),
    ("采訪使", "investigating_commissioner"),
    ("行宮", "travelling_palace_ordu"),
    ("群牧", "imperial_herds_office"),
    ("太醫", "imperial_physician"),
    ("國史", "state_historiography"),
    ("宣政", "xuanzheng_hall"),
    ("崇德", "chongde_palace"),
    ("永興", "yongxing_palace"),
    ("長寧", "changning_palace"),
    ("彰湣", "zhangmin_palace"),
    ("延慶", "yanqing_palace"),
    ("太和", "taihe_palace"),
    ("興聖", "xingsheng_palace"),
    ("弘義", "hongyi_palace"),
    ("敦睦", "dunmu_palace"),
    ("積慶", "jiqing_palace"),
    ("永昌", "yongchang_palace"),
]

CURATED_CORE_TOPONYMS: list[tuple[str, str]] = [
    ("上京", "Supreme_Capital"),
    ("中京", "Central_Capital"),
    ("東京", "Eastern_Capital"),
    ("南京", "Southern_Capital"),
    ("西京", "Western_Capital"),
    ("燕京", "Yanjing_Southern_Capital"),
    ("析津", "Xijin_prefecture"),
    ("析津府", "Xijin_prefecture"),
    ("臨潢", "Linhuang_Supreme_Capital"),
    ("臨潢府", "Linhuang_Supreme_Capital"),
    ("大定", "Dading_Central_Capital"),
    ("大定府", "Dading_Central_Capital"),
    ("遼陽", "Liaoyang_Eastern_Capital"),
    ("遼陽府", "Liaoyang_Eastern_Capital"),
    ("大同", "Datong_Western_Capital"),
    ("大同府", "Datong_Western_Capital"),
    ("彰武", "Zhangwu_command"),
    ("彰武軍", "Zhangwu_command"),
    ("興中", "Xingzhong_prefecture"),
    ("興中府", "Xingzhong_prefecture"),
    ("奉聖", "Fengsheng_prefecture"),
    ("奉聖州", "Fengsheng_prefecture"),
    ("歸化", "Guihua_prefecture"),
    ("歸化州", "Guihua_prefecture"),
    ("海北", "Haibei_prefecture"),
    ("海北州", "Haibei_prefecture"),
    ("義州", "Yizhou"),
    ("錦州", "Jinzhou"),
    ("霸州", "Bazhou"),
    ("順州", "Shunzhou"),
    ("檀州", "Tanzhou"),
    ("薊州", "Jizhou"),
    ("涿州", "Zhuozhou"),
    ("易州", "Yizhou_Hebei"),
    ("雲州", "Yunzhou"),
    ("朔州", "Shuozhou"),
    ("應州", "Yingzhou"),
    ("蔚州", "Weizhou"),
    ("儒州", "Ruzhou"),
    ("慶州", "Qingzhou"),
    ("祖州", "Zuzhou"),
    ("懷州", "Huaizhou"),
    ("永州", "Yongzhou"),
    ("饒州", "Raozhou"),
    ("瀋州", "Shenzhou"),
    ("顯州", "Xianzhou"),
    ("乾州", "Qianzhou"),
    ("宜州", "Yizhou_Liaoning"),
    ("幽州", "Youzhou"),
    ("平州", "Pingzhou"),
    ("營州", "Yingzhou_Liaoxi"),
    ("武州", "Wuzhou"),
    ("寰州", "Huanzhou"),
    ("新州", "Xinzhou"),
    ("媯州", "Guizhou"),
    ("宥州", "Youzhou_Shaanxi"),
    ("醴陽", "Liyang_Shaanxi"),
    ("梁山", "Mount_Liang_Shaanxi"),
    ("乾陵", "Qianling_Tang_Mausoleum"),
    ("慶陵", "Qingling_Liao_Mausoleum"),
    ("永慶陵", "Yongqingling_Mausoleum"),
    ("永興陵", "Yongxingling_Mausoleum"),
    ("祖陵", "Zuling_Mausoleum"),
    ("懷陵", "Huailing_Mausoleum"),
    ("木葉山", "Muye_Mountain"),
    ("頭下軍", "Touxia_privately_held_command"),
    ("頭下州", "Touxia_prefecture"),
    ("臨海軍", "Linhai_command"),
    ("武安州", "Wuan_prefecture"),
    ("塌母城", "Tamu_city"),
    ("玉田", "Yutian_county"),
    ("黃龍府", "Huanglong_prefecture"),
    ("黃龍", "Huanglong"),
    ("咸州", "Xianzhou_Liaodong"),
    ("泰州", "Taizhou"),
    ("長春州", "Changchun_prefecture"),
    ("韓州", "Hanzhou"),
    ("銀州", "Yinzhou"),
    ("遼州", "Liaozhou"),
    ("通州", "Tongzhou"),
    ("漆水", "Qishui_Yelu_choronym"),
    ("蘭陵", "Lanling_Xiao_choronym"),
    ("秦國", "Qin_fief"),
    ("晉國", "Jin_fief"),
    ("齊國", "Qi_fief"),
    ("楚國", "Chu_fief"),
    ("燕國", "Yan_fief"),
    ("趙國", "Zhao_fief"),
    ("韓國", "Han_fief"),
    ("吳國", "Wu_fief"),
    ("隋國", "Sui_fief"),
    ("許國", "Xu_fief"),
    ("海國", "Hai_fief"),
    ("魏國", "Wei_fief"),
    ("宋國", "Song_fief"),
    ("陳國", "Chen_fief"),
    ("鄭國", "Zheng_fief"),
    ("魯國", "Lu_fief"),
    ("衛國", "Wei_State_fief"),
    ("蜀國", "Shu_fief"),
]

# ---------------------------------------------------------------------------
# 4. Automated Extractors from Liao Shi / Jin Shi Wikisource Chapters
# ---------------------------------------------------------------------------
def is_clean_geo_name(s: str) -> bool:
    if not (2 <= len(s) <= 4) or "某" in s:
        return False
    # Stem before geographic suffix (州/府/軍/縣/京/路/城/關/山/陵/河/水)
    stem = s[:-1]
    if any(c in STOP_PROSE_CHARS and c not in ALLOWED_GEO_PREFIX for c in stem):
        return False
    # Reject trailing/leading prose fragments & Liao rank prefixes (上/中/下 + 3-char place)
    if stem[0] in "為以於之在至從分改置設屬領隸故本名曰有其而則入出復更廢併":
        return False
    if len(s) == 4 and s[0] in "上下" and not s.startswith(("上京", "上都", "上黨", "上谷", "上蔡", "下邳", "下邑")):
        return False
    if len(stem) == 1 and stem in "諸本州府軍縣京路城關山陵河水各每他餘此其凡前後大小上下左右中外內":
        return False
    if stem in ("諸州", "九州", "二州", "三州", "四州", "五州", "六州", "七州", "八州", "十州", "百州", "本州", "本府", "本縣", "屬縣", "鄰州", "邊州", "諸縣", "諸府", "諸軍", "諸路", "皇都", "京都"):
        return False
    return True


def is_clean_title_name(s: str) -> bool:
    if not (2 <= len(s) <= 4) or "某" in s:
        return False
    if any(c in STOP_PROSE_CHARS and c not in ALLOWED_TITLE_PREFIX for c in s):
        return False
    if s[0] in "為以於之在至從改置設屬領隸初後入出遷徙復更賜封贈追加授拜除補升轉歷終卒兼知判領攝權行守":
        # Allow 同知, 兼侍中? Better strip verbs like 拜/授/除/加/遷/贈/追/封
        if not s.startswith(("同知", "知州", "知府", "知院", "行宮", "行省", "守太", "守司", "檢校")):
            return False
    return True


def extract_geography_entities(scratch_dir: pathlib.Path) -> dict[str, dict[str, Any]]:
    geo_files = [
        ("liaoshi_j037.txt", "Liao_Shi_j37_Geo1"),
        ("liaoshi_j038.txt", "Liao_Shi_j38_Geo2"),
        ("liaoshi_j039_hant.txt", "Liao_Shi_j39_Geo3"),
        ("liaoshi_j040.txt", "Liao_Shi_j40_Geo4"),
        ("liaoshi_j041.txt", "Liao_Shi_j41_Geo5"),
        ("jinshi_j024.txt", "Jin_Shi_j24_Geo1"),
    ]
    # Primary pattern: proper administrative place names preceded by boundary/punctuation/verbs
    geo_pat = re.compile(
        r"(?:^|[\s，。、；：「」『』（）\(\)　]|曰|名|置|改|領|屬|隸|治|在|於|至|克|降|取|入|出|知|守|徙|封|為)"
        r"([\u4e00-\u9fff]{1,3}(?:州|府|軍|縣|京|路|城|關|山|陵))"
    )
    found: dict[str, dict[str, Any]] = {}
    for zh, gl in CURATED_CORE_TOPONYMS:
        found[zh] = {"zh": zh, "gloss": gl, "sources": ["Liao_Jin_Shi_Geo_Core"], "freq": 10}

    for fn, src in geo_files:
        p = scratch_dir / fn
        if not p.exists():
            continue
        txt = clean_wiki(p.read_text(encoding="utf-8"))
        # Strip headings markup
        txt = re.sub(r"=+", "\n", txt)
        for m in geo_pat.finditer(txt):
            cand = m.group(1)
            if not is_clean_geo_name(cand):
                continue
            if cand not in found:
                found[cand] = {"zh": cand, "gloss": f"toponym_{cand}", "sources": [src], "freq": 1}
            else:
                found[cand]["freq"] += 1
                if src not in found[cand]["sources"]:
                    found[cand]["sources"].append(src)
            # Also add 2-char stem for 3-char 州/府/軍 names (e.g. 奉聖州 -> 奉聖, 彰武軍 -> 彰武)
            if len(cand) == 3 and cand[-1] in "州府軍縣城" and found[cand]["freq"] >= 1:
                stem = cand[:-1]
                if is_clean_geo_name(stem + "州") and stem not in STOP_PROSE_CHARS and len(stem) == 2:
                    if not any(c in STOP_PROSE_CHARS and c not in ALLOWED_GEO_PREFIX for c in stem):
                        if stem not in found:
                            found[stem] = {"zh": stem, "gloss": f"toponym_stem_{cand}", "sources": [src], "freq": 1}
    # Keep curated + any extracted toponym occurring cleanly (prioritize Liao Shi, cap rare 1-off Jin noise)
    filtered = {}
    for zh, rec in found.items():
        is_liao = any(s.startswith("Liao_") for s in rec["sources"])
        if is_liao or rec["freq"] >= 2 or len(zh) >= 3:
            filtered[zh] = rec
    return filtered


def extract_official_titles(scratch_dir: pathlib.Path) -> dict[str, dict[str, Any]]:
    off_files = [
        ("liaoshi_j045_hant.txt", "Liao_Shi_j45_Off1"),
        ("liaoshi_j046_hant.txt", "Liao_Shi_j46_Off2"),
        ("liaoshi_j047.txt", "Liao_Shi_j47_Off3"),
        ("liaoshi_j048_hant.txt", "Liao_Shi_j48_Off4"),
        ("liaoshi_j116.txt", "Liao_Shi_j116_Guoyujie"),
        ("jinshi_j055.txt", "Jin_Shi_j55_Off1"),
        ("jinshi_j056.txt", "Jin_Shi_j56_Off2"),
        ("jinshi_j057.txt", "Jin_Shi_j57_Off3"),
    ]
    suffixes = (
        "節度使|觀察使|防禦使|團練使|招討使|轉運使|宣徽使|樞密使|樞密副使|指揮使|"
        "都點檢|副點檢|副留守|留守|刺史|太師|太傅|太保|太尉|司徒|司空|司馬|"
        "尚書令|尚書|中書令|中書|侍中|侍郎|平章事|參知政事|宰相|丞相|相公|大夫|"
        "上將軍|大將軍|將軍|都統|經略使|經略|通判|判官|推官|學士|林牙|惕隱|"
        "夷離畢|夷離堇|詳穩|于越|大王|國王|郡王|國公|郡公|公主|駙馬|郎君|"
        "都部署|副部署|都監|副使|承旨|太監|常侍|僕射|員外郎|郎中|主事|令史|"
        "少卿|寺卿|御史|知州|知府|提舉|總管|宣撫使|安撫使|采訪使|兵馬使|宮使|"
        "統軍使|元帥|沙里|撻馬|點檢|侍御|太守|司農|都護|都尉|節度|觀察|防禦|樞密"
    )
    pat = re.compile(
        rf"(?:^|[\s，。、；：「」『』（）\(\)　]|為|拜|授|加|遷|改|除|補|任|置|設|曰)"
        rf"([\u4e00-\u9fff]{{0,2}}(?:{suffixes}))"
    )
    found: dict[str, dict[str, Any]] = {}
    for zh, gl in CURATED_CORE_TITLES:
        found[zh] = {"zh": zh, "gloss": gl, "sources": ["Liao_Jin_Shi_Off_Core"], "freq": 10}

    for fn, src in off_files:
        p = scratch_dir / fn
        if not p.exists():
            continue
        txt = clean_wiki(p.read_text(encoding="utf-8"))
        # Also parse standalone line entries in 百官志 (which list office names on their own lines!)
        for ln in txt.splitlines():
            s = ln.strip(" 　○◎=・")
            if 2 <= len(s) <= 4 and re.fullmatch(r"[\u4e00-\u9fff]{2,4}", s) and is_clean_title_name(s):
                if s not in found:
                    found[s] = {"zh": s, "gloss": f"official_title_{s}", "sources": [src], "freq": 2}
                else:
                    found[s]["freq"] += 1
                    if src not in found[s]["sources"]:
                        found[s]["sources"].append(src)
        for m in pat.finditer(txt):
            cand = m.group(1)
            if not is_clean_title_name(cand):
                continue
            if cand not in found:
                found[cand] = {"zh": cand, "gloss": f"official_title_{cand}", "sources": [src], "freq": 1}
            else:
                found[cand]["freq"] += 1
                if src not in found[cand]["sources"]:
                    found[cand]["sources"].append(src)
    return found


# ---------------------------------------------------------------------------
# 5. Biographical Slice Extractor (STRICTLY from Liao Shi / Jin Shi chapters
#    for Zero-Leakage O2 Cross-Biography Control Test!)
# ---------------------------------------------------------------------------
# Map each target epitaph to its EXACT Liao Shi / Jin Shi biographical slice(s).
# IMPORTANT: Never peeks at KSS text! Purely extracts Chinese proper entities
# from the historical chronicle chapter itself!
BIOGRAPHY_SLICES: list[dict[str, Any]] = [
    {
        "epitaph_id": "Epitaph_for_Yelü_Dilie",
        "short_id": "YeluDilie_1092",
        "bio_label": "LS_j96_YeluDilie",
        "core_exact_bio": True,
        "extracts": [
            ("liaoshi_j096.txt", "耶律敵烈，", "姚景行，"),
        ],
        "source_desc": "Liao Shi j96 Biography of Yelu Dilie (d. Da'an 8 = 1092 CE)",
    },
    {
        "epitaph_id": "Epitaph_for_Empress_Xuanyi",
        "short_id": "EmpressXuanyi_1101",
        "bio_label": "LS_j71_EmpressXuanyi",
        "core_exact_bio": True,
        "extracts": [
            ("liaoshi_j071.txt", "===道宗宣懿皇后蕭氏===", "===道宗惠妃蕭氏==="),
        ],
        "source_desc": "Liao Shi j71 Biography of Empress Xuanyi Xiao Guanyin (honored Qiantong 1 = 1101 CE)",
    },
    {
        "epitaph_id": "Epitaph_for_Yelü_Han_Gaoshi",
        "short_id": "Gaoshi_1078",
        "bio_label": "LS_j74_j82_HanClan",
        "core_exact_bio": True,
        "extracts": [
            ("liaoshi_j074.txt", "==韓知古==", None),
            ("liaoshi_j082.txt", "==耶律隆運==", "==耶律勃古哲=="),
        ],
        "source_desc": "Liao Shi j74 (Han Zhigu, Kuangsi, Deyuan, Dening) + j82 (Yelu Longyun/Han Derang, Dewei) + Han Dechang genealogy",
    },
    {
        "epitaph_id": "大金皇弟都統經略郎君行記",
        "short_id": "Langjun_1134",
        "bio_label": "JS_j84_WanyanSalihe",
        "core_exact_bio": True,
        "extracts": [
            ("jinshi_j084.txt", "==杲==", "==耨碗溫敦思忠=="),
        ],
        "source_desc": "Jin Shi j84 Biography of Wanyan Gao/Salihe (Shaanxi campaign, 1130s)",
    },
    {
        "epitaph_id": "Epitaph_for_Xiao_Hudujin",
        "short_id": "XiaoHudujin_1091",
        "bio_label": "LS_j101_XiaoHudu",
        "core_exact_bio": False,
        "extracts": [
            ("liaoshi_j101.txt", "蕭胡篤，", "論曰："),
        ],
        "source_desc": "Liao Shi j101 Biography of Xiao Hudu (potential namesake/clan comparison)",
    },
    {
        "epitaph_id": "Epitaph_for_Grand_Preceptor_Shilu",
        "short_id": "Shilu_1100",
        "bio_label": "LS_j81_YeluShilu",
        "core_exact_bio": False,
        "extracts": [
            ("liaoshi_j081.txt", "==耶律室魯==", "==王繼忠=="),
        ],
        "source_desc": "Liao Shi j81 Biography of Yelu Shilu (earlier namesake/clan comparison)",
    },
    {
        "epitaph_id": "Epitaph_for_Xiao_Dilu",
        "short_id": "XiaoDilu_1114",
        "bio_label": "LS_j73_j88_XiaoDilu",
        "core_exact_bio": False,
        "extracts": [
            ("liaoshi_j073.txt", "==蕭敵魯==", "==耶律斜涅赤=="),
            ("liaoshi_j088.txt", "==蕭敵烈==", "==耶律盆奴=="),
        ],
        "source_desc": "Liao Shi j73 Xiao Dilu + j88 Xiao Dilie (earlier namesake/clan comparison)",
    },
    {
        "epitaph_id": "Epitaph_for_Yelü_Xiangwen",
        "short_id": "YeluXiangwen_1091",
        "bio_label": "LS_j96_YeluRenxian",
        "core_exact_bio": False,
        "extracts": [
            ("liaoshi_j096.txt", "耶律仁先，", "耶律良，"),
        ],
        "source_desc": "Liao Shi j96 Biography of Yelu Renxian (contemporary Daozong-era Yelu statesman control)",
    },
]


def extract_biographical_entities(
    scratch_dir: pathlib.Path,
    known_titles: set[str],
    known_geos: set[str],
    known_eras: set[str],
) -> tuple[dict[str, dict[str, Any]], dict[str, dict[str, Any]]]:
    """Extract personal names, clan names, courtesy names, AND per-biography
    entity sets (strictly from the raw Liao Shi / Jin Shi biography slices!)."""

    surname_pat = re.compile(
        r"((?:耶律|完顏|烏古論|紇石烈|僕散|移剌|石抹|述律|拔里|乙室|蕭|韓|王|張|劉|李|趙|楊|高|馬|陳|竇|姚|康|武|吳|宋)[\u4e00-\u9fff]{1,3})"
    )
    courtesy_pat = re.compile(r"(?:字|小字|本名|始名|賜名)([\u4e00-\u9fff]{2,3})")
    fief_pat = re.compile(r"(?:封|王|追封|更王|謚|追謚|立為|冊為|葬|合葬|徙|遷|知|改|授|為|拜)([\u4e00-\u9fff]{2,4})")

    persons: dict[str, dict[str, Any]] = {}
    bio_profiles: dict[str, dict[str, Any]] = {}

    # 1. Extract all person/clan names across ALL biographical chapters for general onomasticon
    bio_files = [
        "liaoshi_j071.txt", "liaoshi_j073.txt", "liaoshi_j074.txt",
        "liaoshi_j081.txt", "liaoshi_j082.txt", "liaoshi_j088.txt",
        "liaoshi_j095.txt", "liaoshi_j096.txt", "liaoshi_j097.txt",
        "liaoshi_j098.txt", "liaoshi_j099.txt", "liaoshi_j100.txt",
        "liaoshi_j101.txt", "jinshi_j077.txt", "jinshi_j082.txt", "jinshi_j084.txt",
    ]
    def _clean_person(cand: str) -> str | None:
        # Trim trailing prose verb/particle
        bad_tail = "等之以於于諸為曰卒年子弟孫父兄母妻女既亦嘗遂乃又皆與及從自至在入出封王公侯氏人劾議成敗戰降歸奔反叛亂殺誅死薨崩請奏言謂見知聞欲使令將率領統治守鎮駐居留徙遷"
        while len(cand) > 2 and cand[-1] in bad_tail:
            if cand.endswith("氏") and len(cand) == 2:
                break
            cand = cand[:-1]
        if not (2 <= len(cand) <= 4) or "某" in cand:
            return None
        if cand in ("蕭氏", "耶律", "完顏", "韓氏", "述律", "拔里", "乙室", "移剌", "石抹"):
            return cand
        # Reject single-char surname + prose/country word (e.g. 王燕, 宋和議)
        if cand[0] in "蕭韓王張劉李趙楊高馬陳竇姚康武吳宋":
            if cand[0] in "宋王吳趙陳韓高楊武" and len(cand) == 2 and cand[1] in "燕趙齊楚秦晉韓魏吳越宋梁周唐漢夏金遼人軍兵師帝主后妃朝廷境內外和議":
                return None
            if cand[1] in STOP_PROSE_CHARS or cand[1] in "氏人國州府軍縣王公后妃帝朝家門子弟孫兄父祖和議軍兵師":
                return None
            if len(cand) >= 3 and (cand[2] in STOP_PROSE_CHARS or cand[2] in bad_tail):
                cand = cand[:2]
            if len(cand) == 4:
                # Single-char Chinese surname rarely has 3-char given name; trim to 3
                cand = cand[:3]
        if any(c in "，。、；：「」『』（）一二三四五六七八九十百千萬" for c in cand):
            return None
        if cand in ("宋和", "王燕", "王燕趙"):
            return None
        return cand if 2 <= len(cand) <= 4 else None

    for fn in bio_files:
        p = scratch_dir / fn
        if not p.exists():
            continue
        txt = clean_wiki(p.read_text(encoding="utf-8"))
        for m in surname_pat.finditer(txt):
            nm = _clean_person(m.group(1))
            if nm:
                rec = persons.setdefault(nm, {"zh": nm, "gloss": f"person_or_clan_{nm}", "sources": [], "linked_epitaphs": [], "freq": 0})
                rec["freq"] += 1
                if fn not in rec["sources"]:
                    rec["sources"].append(fn)
                # Also add given-name part for 3-4 char Yelu/Xiao/Han/Wanyan names (e.g. 耶律敵烈 -> 敵烈, 蕭觀音 -> 觀音, 韓德讓 -> 德讓)
                for pfx in ("耶律", "完顏", "蕭", "韓"):
                    if nm.startswith(pfx) and len(nm) - len(pfx) in (2, 3):
                        gn = nm[len(pfx):]
                        if not any(c in STOP_PROSE_CHARS for c in gn):
                            grec = persons.setdefault(gn, {"zh": gn, "gloss": f"given_name_{nm}", "sources": [], "linked_epitaphs": [], "freq": 0})
                            grec["freq"] += 1
                            if fn not in grec["sources"]:
                                grec["sources"].append(fn)
        for m in courtesy_pat.finditer(txt):
            cn = m.group(1)
            if not any(c in STOP_PROSE_CHARS for c in cn):
                rec = persons.setdefault(cn, {"zh": cn, "gloss": f"courtesy_name_{cn}", "sources": [], "linked_epitaphs": [], "freq": 0})
                rec["freq"] += 1
                if fn not in rec["sources"]:
                    rec["sources"].append(fn)

    # 2. Extract STRICT per-biography anchor sets for Module O2 Cross-Biography Control Test
    all_known_vocab = known_titles | known_geos | known_eras | set(persons.keys())
    for spec in BIOGRAPHY_SLICES:
        ep_id = spec["epitaph_id"]
        slice_txt = ""
        for fn, start_kw, end_kw in spec["extracts"]:
            p = scratch_dir / fn
            if not p.exists():
                continue
            raw = clean_wiki(p.read_text(encoding="utf-8"))
            i0 = raw.find(start_kw)
            if i0 < 0:
                continue
            i1 = raw.find(end_kw, i0 + len(start_kw)) if end_kw else len(raw)
            if i1 < 0:
                i1 = len(raw)
            slice_txt += "\n" + raw[i0:i1]

        # Automatically detect EVERY entity from our onomasticon (titles, toponyms, eras, persons/courtesy names)
        # that literally occurs as a substring inside this biography slice!
        bio_entities: set[str] = set()
        for ent in all_known_vocab:
            if 2 <= len(ent) <= 4 and ent in slice_txt:
                bio_entities.add(ent)
        # Also add courtesy names & person names directly parsed from this slice
        for m in surname_pat.finditer(slice_txt):
            nm = _clean_person(m.group(1))
            if nm:
                bio_entities.add(nm)
                persons.setdefault(nm, {"zh": nm, "gloss": f"person_or_clan_{nm}", "sources": [spec["bio_label"]], "linked_epitaphs": [], "freq": 1})
                if ep_id not in persons[nm]["linked_epitaphs"]:
                    persons[nm]["linked_epitaphs"].append(ep_id)
                for pfx in ("耶律", "完顏", "蕭", "韓"):
                    if nm.startswith(pfx) and len(nm) - len(pfx) in (2, 3):
                        gn = nm[len(pfx):]
                        if not any(c in STOP_PROSE_CHARS for c in gn):
                            bio_entities.add(gn)
                            persons.setdefault(gn, {"zh": gn, "gloss": f"given_name_{nm}", "sources": [spec["bio_label"]], "linked_epitaphs": [], "freq": 1})
                            if ep_id not in persons[gn]["linked_epitaphs"]:
                                persons[gn]["linked_epitaphs"].append(ep_id)
        for m in courtesy_pat.finditer(slice_txt):
            cn = m.group(1)
            if not any(c in STOP_PROSE_CHARS for c in cn):
                bio_entities.add(cn)
                persons.setdefault(cn, {"zh": cn, "gloss": f"courtesy_name_{cn}", "sources": [spec["bio_label"]], "linked_epitaphs": [], "freq": 1})
                if ep_id not in persons[cn]["linked_epitaphs"]:
                    persons[cn]["linked_epitaphs"].append(ep_id)

        # Tag linked_epitaphs on any person/clan entry appearing in this biography slice
        for ent in bio_entities:
            if ent in persons and ep_id not in persons[ent]["linked_epitaphs"]:
                persons[ent]["linked_epitaphs"].append(ep_id)

        bio_profiles[ep_id] = {
            "epitaph_id": ep_id,
            "short_id": spec["short_id"],
            "bio_label": spec["bio_label"],
            "core_exact_bio": spec["core_exact_bio"],
            "source_desc": spec["source_desc"],
            "n_raw_chars": len(slice_txt),
            "entities": sorted(bio_entities),
        }

    # 3. Also enrich Han clan from verified Han Dechang Chinese Epitaph (983 CE) in gaoshi_gold_reference.json
    gaoshi_ref_path = PROC_DIR / "gaoshi_gold_reference.json"
    if gaoshi_ref_path.exists():
        gref = json.loads(gaoshi_ref_path.read_text(encoding="utf-8"))
        han_extra = [
            ("韓知古", "Han_Zhigu"), ("韓匡嗣", "Han_Kuangsi"), ("韓德源", "Han_Deyuan"),
            ("韓德慶", "Han_Deqing"), ("韓德彰", "Han_Dezhang"), ("韓德讓", "Han_Derang"),
            ("韓德威", "Han_Dewei"), ("韓德崇", "Han_Dechong"), ("韓德凝", "Han_Dening"),
            ("韓德昌", "Han_Dechang"), ("耶律隆運", "Yelu_Longyun"), ("高十", "Gaoshi_childhood_name"),
            ("國三", "Guosan_son_of_Dechang"), ("秦王", "Prince_of_Qin_HanKuangsi"),
            ("海國公", "Duke_of_Hai"), ("彰武軍", "Zhangwu_command"),
        ]
        for zh, gl in han_extra:
            rec = persons.setdefault(zh, {"zh": zh, "gloss": gl, "sources": ["Han_Dechang_983_Genealogy"], "linked_epitaphs": [], "freq": 3})
            if "Epitaph_for_Yelü_Han_Gaoshi" not in rec["linked_epitaphs"]:
                rec["linked_epitaphs"].append("Epitaph_for_Yelü_Han_Gaoshi")
            if "Epitaph_for_Yelü_Han_Gaoshi" in bio_profiles and zh not in bio_profiles["Epitaph_for_Yelü_Han_Gaoshi"]["entities"]:
                bio_profiles["Epitaph_for_Yelü_Han_Gaoshi"]["entities"].append(zh)

    # Filter persons to keep documented frequent or linked names (avoid 1-off accidental regex strings)
    filtered_persons = {
        zh: rec for zh, rec in persons.items()
        if rec["freq"] >= 2 or rec["linked_epitaphs"] or zh.startswith(("耶律", "完顏"))
    }
    return filtered_persons, bio_profiles


def build_onomasticon(scratch_dir: pathlib.Path = DEFAULT_SCRATCH, out_path: pathlib.Path = OUT_PATH) -> dict[str, Any]:
    engine = LiaoPhonologyEngine(scratch_dir=scratch_dir)

    raw_eras = {zh: {"zh": zh, "gloss": gl, "sources": [src], "freq": 10} for zh, gl, src in CURATED_REIGN_ERAS_DYNASTIES}
    raw_titles = extract_official_titles(scratch_dir)
    raw_geos = extract_geography_entities(scratch_dir)
    raw_persons, bio_profiles = extract_biographical_entities(
        scratch_dir,
        known_titles=set(raw_titles.keys()),
        known_geos=set(raw_geos.keys()),
        known_eras=set(raw_eras.keys()),
    )

    # Priority order when deduplicating across categories:
    # REIGN_ERA_DYNASTY > BIOGRAPHICAL_PERSON_CLAN > OFFICIAL_TITLE > PREFECTURE_TOPONYM
    entries: dict[str, dict[str, Any]] = {}
    dropped_missing_phon = 0

    def _add_bucket(bucket: dict[str, dict[str, Any]], category: str) -> int:
        nonlocal dropped_missing_phon
        added = 0
        for zh, rec in sorted(bucket.items()):
            if not (2 <= len(zh) <= 4):
                continue
            if zh in entries:
                # Merge linked_epitaphs and secondary_categories without losing info
                if category not in entries[zh]["secondary_categories"] and category != entries[zh]["category"]:
                    entries[zh]["secondary_categories"].append(category)
                for ep in rec.get("linked_epitaphs", []):
                    if ep not in entries[zh]["linked_epitaphs"]:
                        entries[zh]["linked_epitaphs"].append(ep)
                continue
            phon = engine.transcribe_entity(zh)
            if phon is None:
                dropped_missing_phon += 1
                continue
            entries[zh] = {
                "zh": zh,
                "length": len(zh),
                "category": category,
                "secondary_categories": [],
                "gloss": rec["gloss"],
                "liao_syls": phon["liao_syls"],
                "liao_variants": phon["liao_variants"],
                "phon_sources": phon["phon_sources"],
                "sources": rec["sources"],
                "linked_epitaphs": sorted(set(rec.get("linked_epitaphs", []))),
                "chronicle_freq": rec.get("freq", 1),
            }
            added += 1
        return added

    _add_bucket(raw_eras, "REIGN_ERA_DYNASTY")
    _add_bucket(raw_persons, "BIOGRAPHICAL_PERSON_CLAN")
    _add_bucket(raw_titles, "OFFICIAL_TITLE")
    _add_bucket(raw_geos, "PREFECTURE_TOPONYM")

    # Filter bio_profiles entities to those present in `entries`
    for ep_id, bp in bio_profiles.items():
        bp["entities"] = sorted(e for e in set(bp["entities"]) if e in entries)
        bp["n_entities"] = len(bp["entities"])

    cat_counts = Counter(e["category"] for e in entries.values())
    len_counts = Counter(e["length"] for e in entries.values())
    phon_src_counts = Counter(s for e in entries.values() for s in e["phon_sources"])

    payload = {
        "schema_version": "1.0",
        "description": (
            "Structured public-domain Liao Shi (遼史) and Jin Shi (金史) historical onomasticon "
            "with 10th-12th c. Liao Northern Late Middle Chinese / Early Mandarin phonetic transcriptions "
            "(preserving -m, -p/-t/-k, ng-, unpalatalized velars k/kh/h before i/ü, bilabial p- for f-, "
            "and /ö, ü/ alignment with EXP07 Khitan phonology)."
        ),
        "sources_used": [
            "Liao Shi (遼史, Wikisource public-domain punctuated edition): j21-27 (Annals), j37-41 (Geography), j45-48 (Officials), j71/73/74/81/82/88/95-101 (Biographies), j116 (Guoyujie)",
            "Jin Shi (金史, Wikisource public-domain punctuated edition): j24 (Geography), j55-57 (Officials), j77/82/84 (Biographies)",
            "Baxter-Sagart Middle Chinese & Old Chinese TSV (primary phonology)",
            "Unicode Unihan_Readings.txt kTang/kCantonese/kMandarin (fallback phonology for chars absent from BS 4,056-char subset)",
            "Han Dechang Chinese Epitaph (983 CE) genealogy in data/processed/gaoshi_gold_reference.json",
        ],
        "summary": {
            "n_total_entities": len(entries),
            "category_counts": dict(cat_counts),
            "length_counts": {str(k): v for k, v in sorted(len_counts.items())},
            "phon_source_counts": dict(phon_src_counts),
            "n_dropped_missing_phonology": dropped_missing_phon,
            "n_biography_profiles": len(bio_profiles),
        },
        "biography_profiles": bio_profiles,
        "entries": list(entries.values()),
    }
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    return payload


if __name__ == "__main__":
    data = build_onomasticon()
    print(json.dumps(data["summary"], ensure_ascii=False, indent=2))
    print("\nBiography profiles:")
    for ep, bp in data["biography_profiles"].items():
        print(f"  {bp['short_id']} ({bp['bio_label']}, core={bp['core_exact_bio']}): {bp['n_entities']} entities -> {bp['entities'][:15]}")
    print("\nSample entries per category:")
    by_cat = defaultdict(list)
    for e in data["entries"]:
        by_cat[e["category"]].append(e)
    for cat, lst in by_cat.items():
        print(f"  {cat} ({len(lst)}):")
        for e in lst[:10]:
            print(f"    {e['zh']} -> {e['liao_syls']} (vars={e['liao_variants']}) [{e['gloss']}]")
