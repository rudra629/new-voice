"""Turns a messy transcript (Hinglish, Devanagari, Marathi, English...) into
{incident, location}. Pure rules: no model, no training, runs in milliseconds."""
import re
import unicodedata
from difflib import SequenceMatcher
from functools import lru_cache
from urllib.parse import quote_plus

from hotwords import HELP, HOTWORDS, LABELS, NOT, NOT_BEFORE, OVER, STILL_ON
from places import CITIES, LOCALITIES, SOUNDS_LIKE_A_WORD, SUBURBS

# ---------------------------------------------------------------- sound matching
_CONS = dict(zip(
    "कखगघङचछजझञटठडढणतथदधनपफबभमयरलवशषसहळ",
    "k kh g gh n ch chh j jh n t th d dh n t th d dh n p ph b bh m y r l v sh sh s h l".split()))
_VOWEL = dict(zip("अआइईउऊऋएऐओऔऍऑ", "a aa i ii u uu ri e ai o au e o".split()))
_VOWEL |= {"ऎ": "e", "ऒ": "o"}
_SIGN = dict(zip("ािीुूृेैोौॅॉॆॊ", "aa i ii u uu ri e ai o au e o e o".split()))


# Letters that sit outside the shared layout
_ODD = {"ൺ": "ण्", "ൻ": "न्", "ർ": "र्", "ൽ": "ल्", "ൾ": "ळ्", "ൿ": "क्", "ੰ": "ं", "ੱ": "", "ৰ": "र", "ৱ": "व", "ৎ": "त्", "ୱ": "व", "ஃ": ""}


@lru_cache(maxsize=20000)
def romanize(text: str) -> str:
    """Any major Indian script -> rough Latin. The Unicode blocks of Indian scripts
    are laid out in parallel, so each is mapped onto Devanagari first."""
    text = unicodedata.normalize("NFC", text)      # keeps two-part vowels (Malayalam, Tamil...) whole
    text = "".join(_ODD[c] if c in _ODD else (chr(0x900 + (ord(c) & 0x7F)) if 0x980 <= ord(c) <= 0xD7F else c)
                   for c in text if c not in "\u200c\u200d")
    text = unicodedata.normalize("NFD", text)
    out = []
    for i, c in enumerate(text):
        nxt = text[i + 1:i + 2]
        if nxt == "\u093c":            # nukta
            nxt = text[i + 2:i + 3]
        if c in _CONS:
            out.append(_CONS[c] + ("" if nxt in _SIGN or nxt == "\u094d" else "a"))
        elif c in _VOWEL:
            out.append(_VOWEL[c])
        elif c in _SIGN:
            out.append(_SIGN[c])
        elif c in "\u0901\u0902":      # nasal marks
            out.append("n")
        elif 0x900 <= ord(c) <= 0x97F and c not in "।॥":
            continue
        elif unicodedata.combining(c):
            continue
        else:
            out.append(c)
    return "".join(out).lower()


@lru_cache(maxsize=4096)
def sound(word: str) -> str:
    """Spelling-independent key: aag/agg/aggg/आग -> 'ag', kandivli/कांदिवली -> 'kndivli'."""
    w = re.sub(r"[^a-z0-9]", "", word)
    w = re.sub(r"ga+(nva?|on|va?|m)$", "gaun", w)
    w = w.replace("ck", "k").replace("ch", "\1").replace("c", "k").replace("\1", "c")
    w = w.replace("ph", "f").replace("w", "v").replace("z", "j").replace("q", "k").replace("x", "ks")
    w = w.replace("sh", "x")          # keeps Vashi and Vasai apart
    w = w.replace("oo", "u").replace("ee", "i")
    w = re.sub(r"(?<=[bcdfgjklmnpqrstv])h", "", w)
    w = re.sub(r"m(?=[bp])", "n", w)
    w = re.sub(r"(.)\1+", r"\1", w)
    w = w.replace("o", "u").replace("e", "i")
    w = re.sub(r"y$", "i", w)
    return w[:1] + w[1:].replace("a", "")


def tokenize(text: str):
    words = re.findall(r"[^\s,.!?;:।॥\"'()\-–—/…]+", text)
    pairs = [(w, sound(romanize(w))) for w in words]
    return [(w, k) for w, k in pairs if k]


@lru_cache(maxsize=200000)
def _close(a: str, b: str, cutoff: float) -> bool:
    if a == b:
        return True
    if min(len(a), len(b)) < 5 or a[0] != b[0]:   # short words must match exactly
        return False
    if 2 * min(len(a), len(b)) < cutoff * (len(a) + len(b)):   # lengths alone rule it out
        return False
    return SequenceMatcher(None, a, b).ratio() >= cutoff


# ---------------------------------------------------------------- incidents (words: hotwords.py)
@lru_cache(maxsize=20000)
def _script(word: str) -> str:
    """'main' for Latin/Devanagari, otherwise the script block, so that a short Tamil
    word is never compared with a Hindi word that happens to sound alike."""
    for c in word:
        if 0x980 <= ord(c) <= 0xD7F:
            return str(ord(c) >> 7)
    return "main"


@lru_cache(maxsize=20000)
def _plain(word: str) -> str:
    return unicodedata.normalize("NFC", unicodedata.normalize("NFD", word)).lower().strip("\u200c\u200d")


def _compile(entries: str):
    """'pul gir*, =तीर' -> [(phrase, [(mode, key, script), ...]), ...]"""
    out = []
    for phrase in filter(None, (p.strip() for p in entries.split(","))):
        parts = []
        for word in phrase.split():
            mode = "=" if word[0] == "=" else "*" if word[-1] == "*" else "~"
            word = word.strip("=*")
            if mode == "=":
                parts.append((mode, _plain(word), _script(word)))
            else:
                key = sound(romanize(word))
                parts.append((mode, key[:-1] if mode == "*" and len(key) > 3 and _script(word) == "main"
                              and key[-1] in "iu" else key, _script(word)))
        out.append((phrase.replace("=", "").replace("*", ""), parts))
    return out


@lru_cache(maxsize=200000)
def _word_hit(token, part) -> bool:
    (word, key), (mode, want, script) = token, part
    if mode == "=":
        return _plain(word) == want
    mine = _script(word)
    if mine != script and (script != "main" or len(want) < 5):
        return False
    if key == want or (mode == "*" and key.startswith(want)):
        return True
    # Most Indian languages glue endings onto the word: ಪ್ರವಾಹ + ದಲ್ಲಿ
    if script != "main" and len(want) >= 5 and key.startswith(want) and len(key) - len(want) <= 5:
        return True
    return _close(key, want, 0.88)


def _find(tokens, compiled):
    """-> [(start, end, phrase)]"""
    hits = []
    for phrase, parts in compiled:
        n = len(parts)
        for i in range(len(tokens) - n + 1):
            if all(_word_hit(t, p) for t, p in zip(tokens[i:i + n], parts)):
                hits.append((i, i + n, phrase))
    return hits


_INC = {k: _compile(", ".join(v.values())) for k, v in HOTWORDS.items()}
_HELP = _compile(", ".join(HELP.values()))
_NOT, _NOT_BEFORE, _STILL_ON, _OVER = map(_compile, (NOT, NOT_BEFORE, STILL_ON, OVER))


def _denied(tokens, start, end) -> bool:
    """'aag nahi hai' -> True, 'aag nahi bujh rahi' -> False"""
    def at(i, words):
        return 0 <= i < len(tokens) and any(_word_hit(tokens[i], p[0]) for _, p in words if len(p) == 1)
    if at(end, _NOT):
        return not at(end + 1, _STILL_ON)
    return at(start - 1, _NOT_BEFORE) or (at(start - 2, _NOT_BEFORE) and tokens[start - 1][0].lower() in ("a", "any", "the"))


# ---------------------------------------------------------------- places
def _place_index():
    index = []
    for name, extra in SUBURBS.items():
        index += [("".join(sound(w) for w in a.lower().split()), len(a.split()), "suburb", name)
                  for a in [name, *extra]]
    for state, cities in CITIES.items():
        for name, *extra in ([w.strip() for w in c.split("/")] for c in [state, *cities.split(",")] if c.strip()):
            kind = "state" if name == state else "city"
            index += [("".join(sound(w) for w in a.lower().split()), len(a.split()), kind,
                       name if kind == "state" else f"{name}, {state}") for a in [name, *extra]]
    for name, (_, extra) in LOCALITIES.items():
        index += [("".join(sound(w) for w in a.lower().split()), len(a.split()), "locality", name)
                  for a in [name, *extra]]
    return index


_PLACES = _place_index()
_HARDEN = str.maketrans("gjdb", "kctp")       # Tamil script writes g/k, j/ch, d/t, b/p the same way
_CITY_WORD = {sound(w) for w in ("city", "shahar", "sheher", "station", "district", "jila", "zila", "taluka", "airport")}
# Case endings glued to a place name: Punyat, Mumbaila, Chennaiyil, Hyderabadlo, Bengaluralli
_ENDING = re.compile(r"(t|yt|l|lu|m|mn|mdi|mdyi|c|cy|ci|cya|yil|il|vil|til|n?li|inli|ynli|ti|r|ri|ru|yr|yil|yi|y|i|in|n)$")


# In regional scripts, short names count only at home: Bengali "kothay" (where) is not Kota
_HOME = {str(block >> 7): states for block, states in {
    0x980: ("West Bengal", "Assam", "Tripura"), 0xA00: ("Punjab", "Chandigarh"), 0xA80: ("Gujarat",),
    0xB00: ("Odisha",), 0xB80: ("Tamil Nadu", "Puducherry"), 0xC00: ("Andhra Pradesh", "Telangana"),
    0xC80: ("Karnataka",), 0xD00: ("Kerala",)}.items()}


@lru_cache(maxsize=200000)
def _place_hit(joined, alias, script, kind):
    """0 = no match, 1 = perfect"""
    if script == str(0xB80 >> 7):
        joined, alias = joined.translate(_HARDEN), alias.translate(_HARDEN)
    strict = kind in ("city", "state") and min(len(joined), len(alias)) < 6    # monday is not Mundakkai
    if joined == alias or (not strict and _close(joined, alias, 0.86)):
        return SequenceMatcher(None, joined, alias).ratio()
    stem = alias[:-1] if len(alias) > 5 and alias[-1] in "iu" else alias
    head, tail = joined[:len(stem)], joined[len(stem):]
    if tail and len(stem) >= 4 and (head == stem or len(stem) >= 6 and _close(head, stem, 0.86)):
        if script != "main" and len(tail) <= 5 or _ENDING.fullmatch(tail):
            return 0.9 * SequenceMatcher(None, head, stem).ratio()
    if tail and script != "main" and len(stem) == 3 and head == stem and _ENDING.fullmatch(tail):
        return 0.8
    return 0
_EAST, _WEST = {sound(w) for w in ("east", "purva", "poorv")}, {sound(w) for w in ("west", "paschim", "pashchim")}
_POST = {sound(w) for w in ("me", "mein", "mai", "main", "madhe", "madhye", "par", "pe", "ke paas", "la")}
_PRE = {"in", "at", "near"}
_SUFFIX = {sound(w) for w in ("nagar", "road", "colony", "chawl", "gaon", "wadi", "pada", "village", "chowk",
                              "station", "society", "complex", "market", "naka", "tower", "sector", "apartment",
                              "hospital", "school", "college", "mall", "marg", "galli", "gali")}
_STOP = {sound(w) for w in (
    "hai hain hua hui gaya gayi gaye lagi laga lag lagli lagle ahe aahe aah raha rahi rahe koi kahi yaha yahan "
    "yahaan waha wahan idhar udhar ghar ghara room kamra kamre building imarat jaldi please plz mere mera meri "
    "hamare hamara humare hum ham mujhe muje hame hamko bhai log sab bahut khup aao aaiye karo kara do ek ka ki "
    "ke ko se aur and the a an is are there my our on i we us fire bulao jungle floor kitchen office area sir "
    "bhaiya are arey oh o to toh ab yeh ye wo woh is us iss uss itna sabhi pani paani gadi gaadi danger trouble "
    "pain house home here this that of near paas ithe tithe amchya majhya khai nadi river talab lift kuan borewell malbe malba pahad jungle forest water "
    "train plane boat naav truck mandir masjid khet dam pul bridge zor bas mil gir gira toot").split()}


def _locate(tokens, used):
    keys = [k for _, k in tokens]
    found = []
    for alias, words, kind, name in _PLACES:
        for n in {words, words + 1, max(1, words - 1)}:       # model may split or join names
            for i in range(len(keys) - n + 1):
                if used & set(range(i, i + n)):
                    continue
                joined = "".join(keys[i:i + n])
                if n != words and len(alias) < 5:
                    continue
                if name.split(",")[0] in SOUNDS_LIKE_A_WORD and _script(tokens[i][0]) == "main" and not (
                        i + n < len(keys) and keys[i + n] in _POST | _CITY_WORD):
                    continue
                script = _script(tokens[i][0])
                if script != "main" and (len(alias) < 5 or name.split(",")[0] in SOUNDS_LIKE_A_WORD) \
                        and not name.endswith(_HOME.get(script, ())):
                    continue
                score = _place_hit(joined, alias, script, kind)
                if score:
                    # Malad/Malda, Amravati/Amaravati sound the same: prefer the closer spelling
                    said = "".join(romanize(w) for w, _ in tokens[i:i + n])
                    score += 0.005 * SequenceMatcher(None, said, name.split(",")[0].lower().replace(" ", "")).ratio()
                    found.append((score + 0.01 * len(alias), i, i + n, kind, name))
    found.sort(reverse=True)
    picked, taken = [], set()
    for _, i, j, kind, name in found:
        if not taken & set(range(i, j)):
            taken |= set(range(i, j))
            side = ""
            if j < len(keys) and kind == "suburb":
                side = " East" if keys[j] in _EAST else " West" if keys[j] in _WEST else ""
            picked.append((kind, name, side))
    suburb = next(((n + s, n) for k, n, s in picked if k == "suburb"), None)
    locality = next((n for k, n, _ in picked if k == "locality"), None)
    city = next((n for k, n, _ in picked if k == "city"), None) or next((n for k, n, _ in picked if k == "state"), None)
    if city and city.split(",")[0] in ("Mumbai", "Navi Mumbai", "Maharashtra") and (suburb or locality):
        city = None                                           # the suburb already says more

    if not locality:
        # Not in our list, but sounds like a place: "shastri nagar", "gandhi chowk"
        i = next((i for i, k in enumerate(keys) if k in _SUFFIX and i not in taken and i not in used), None)
        name = _words_before(tokens, i, used | taken) if i is not None else []
        if name:
            locality = " ".join(name + [tokens[i][0]]).title()
            if i + 1 < len(tokens) and re.fullmatch(r"\d+", tokens[i + 1][0]):
                locality += " " + tokens[i + 1][0]
        elif i is not None and i + 1 < len(tokens) and re.fullmatch(r"\d+\w?", tokens[i + 1][0]):
            locality = f"{tokens[i][0]} {tokens[i + 1][0]}".title()
        if locality:
            return ", ".join(filter(None, [locality, suburb and suburb[0], city])), "unlisted"
    if locality:
        parent = LOCALITIES[locality][0]
        if suburb and suburb[1] not in parent:
            parent = suburb[0]                                # speaker named another suburb
        elif city:
            parent = city
        return f"{locality}, {parent}", "known"
    if suburb:
        return ", ".join(filter(None, [suburb[0], city])), "known"
    if city:
        return city, "known"

    for i, k in enumerate(keys):                              # "<something> mein", "in <something>"
        if k in _POST and i not in used:
            name = _words_before(tokens, i, used)
            if name:
                return " ".join(name).title(), "unlisted"
        if tokens[i][0].lower() in _PRE:
            name = []
            for j in range(i + 1, min(i + 3, len(tokens))):
                if j in used or keys[j] in _STOP or keys[j] in _POST:
                    break
                name.append(tokens[j][0])
            if name:
                return " ".join(name).title(), "unlisted"
    return None, "none"


def _words_before(tokens, i, blocked, most=2):
    name = []
    for j in range(i - 1, max(-1, i - 1 - most), -1):
        if j in blocked or tokens[j][1] in _STOP or tokens[j][1] in _POST or tokens[j][0].lower() in _PRE:
            break
        name.insert(0, tokens[j][0])
    return name


# ---------------------------------------------------------------- public API
def understand(text: str) -> dict:
    return dict(_understand(text))


@lru_cache(maxsize=500)
def _understand(text: str) -> dict:
    tokens = tokenize(text)
    keys = [k for _, k in tokens]
    help_hits = _find(tokens, _HELP)
    hits = [(s, e, p, t) for t, c in _INC.items() for s, e, p in _find(tokens, c)]
    hits = [h for h in hits if not any(
        o[0] <= h[0] and h[1] <= o[1] and (o[1] - o[0]) > (h[1] - h[0]) for o in hits)]
    if not help_hits:                                         # never dropped when someone shouts for help
        over = bool(_find(tokens, _OVER))
        hits = [h for h in hits if not over and not _denied(tokens, h[0], h[1])]

    types = [t for t in HOTWORDS if any(h[3] == t for h in hits)]
    if not types and help_hits:
        types = ["GENERAL_HELP"]
    used = {i for s, e, *_ in hits + help_hits for i in range(s, e)}
    location, match = _locate(tokens, used)

    summary = ""
    if types:
        summary = " + ".join(LABELS[t] for t in types)
        summary += f" reported in {location}" if location else " reported, location not stated"
    in_mumbai = location and match == "known" and not any(st in location for st in CITIES)
    query = location and f"{location}, {'Maharashtra, India' if in_mumbai else 'India'}"
    return {
        "is_emergency": bool(types),
        "incident_type": types[0] if types else None,
        "incident_types": types,
        "location": location,
        "location_match": match,          # known | unlisted (heard, not in places.py) | none
        "maps_url": f"https://www.google.com/maps/search/?api=1&query={quote_plus(query)}" if location else None,
        "matched_hotwords": sorted({p for _, _, p, *_ in hits + help_hits}),
        "severity": "HIGH" if types and (help_hits or len(hits) > 1 or location) else "MEDIUM",
        "summary": summary,
    }
