"""Turns a messy transcript (Hinglish, Devanagari, Marathi, English...) into
{incident, location}. Pure rules: no model, no training, runs in milliseconds."""
import re
import unicodedata
from difflib import SequenceMatcher
from functools import lru_cache
from urllib.parse import quote_plus

from places import LOCALITIES, SUBURBS

# ---------------------------------------------------------------- sound matching
_CONS = dict(zip(
    "कखगघङचछजझञटठडढणतथदधनपफबभमयरलवशषसहळ",
    "k kh g gh n ch chh j jh n t th d dh n t th d dh n p ph b bh m y r l v sh sh s h l".split()))
_VOWEL = dict(zip("अआइईउऊऋएऐओऔऍऑ", "a aa i ii u uu ri e ai o au e o".split()))
_SIGN = dict(zip("ािीुूृेैोौॅॉ", "aa i ii u uu ri e ai o au e o".split()))


def romanize(text: str) -> str:
    """Any major Indian script -> rough Latin. The Unicode blocks of Indian scripts
    are laid out in parallel, so each is mapped onto Devanagari first."""
    text = unicodedata.normalize("NFD", text)
    text = "".join(chr(0x900 + (ord(c) & 0x7F)) if 0x980 <= ord(c) <= 0xD7F else c for c in text)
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


def _close(a: str, b: str, cutoff: float) -> bool:
    if a == b:
        return True
    if min(len(a), len(b)) < 5 or a[0] != b[0]:   # short words must match exactly
        return False
    return SequenceMatcher(None, a, b).ratio() >= cutoff


# ---------------------------------------------------------------- incidents
# Ordered by priority. Phrases beat the single words they contain ("heart attack" is medical).
INCIDENTS = {
    "FIRE": ["aag", "fire", "fayar", "burning", "smoke", "dhuan nikal", "dhuan uth", "dhuan dikh", "dhuan bhar", "dhur nighat", "jal raha", "jal rahe",
             "jal gaya", "gas leak", "cylinder blast", "cylinder phat", "blast", "dhamaka", "sfot"],
    "BUILDING_COLLAPSE": ["building gir", "building collapse", "collapsed", "imarat gir", "deewar gir",
                          "malba", "malbe", "building kosal", "imarat kosal", "bhukamp", "earthquake"],
    "DROWNING_FLOOD": ["drowning", "doob", "doob raha", "dub raha", "flood", "baadh aa", "baadh aayi", "baadh aali", "baadh ka paani", "paani bhar",
                       "paani ghus", "pur aala", "budat", "budtoy", "budala"],
    "VIOLENCE": ["attack", "hamla", "chaku", "knife", "goli maar", "goli chal", "gunshot", "gun hai", "maar raha", "maar rahe",
                 "maar dega", "maar denge", "chhodo mujhe", "mujhe chhodo", "chhod do", "chor", "robbery",
                 "kidnap", "kidnapping", "maramari", "pistol", "let me go", "leave me"],
    "ACCIDENT": ["accident", "apghat", "durghatna", "takkar", "gaadi thok"],
    "MEDICAL": ["ambulance", "heart attack", "bleeding", "injured", "behosh", "beshudh", "unconscious",
                "khoon beh", "khoon nikal", "saans nahi", "heatstroke", "chot lag", "jakhmi", "current lag", "doctor bulao"],
    "TRAPPED": ["trapped", "phas gaya", "phas gaye", "phas gayi", "phase hue", "phasa", "phasle",
                "adkla", "adakle", "stuck"],
}
HELP = ["bachao", "bachaao", "bachav", "bachavo", "help", "madad", "madat", "vachva", "save me", "save us",
        "emergency", "sos", "danger", "khatra", "dhoka aahe", "police bulao", "call police", "police la bolva",
        "raksha", "rakshikkanum", "kapathunga", "kaapaathunga", "sahayam", "kapadandi", "banchao"]
CANCEL = ["aag nahi", "aag nahin", "koi aag nahi", "no fire", "not a fire", "aag bujh gayi", "aag bujh gai",
          "aag nahi lagi", "aag vijhli"]
LABELS = {
    "FIRE": "Fire", "BUILDING_COLLAPSE": "Building collapse", "DROWNING_FLOOD": "Drowning / flood",
    "VIOLENCE": "Violence / attack", "ACCIDENT": "Accident", "MEDICAL": "Medical emergency",
    "TRAPPED": "Person trapped", "GENERAL_HELP": "Call for help",
}


def _compile(phrases):
    return [(p, [sound(w) for w in p.split()]) for p in phrases]


_INC = {k: _compile(v) for k, v in INCIDENTS.items()}
_HELP, _CANCEL = _compile(HELP), _compile(CANCEL)


def _find(keys, compiled):
    """-> [(start, end, phrase)]"""
    hits = []
    for phrase, pk in compiled:
        n = len(pk)
        for i in range(len(keys) - n + 1):
            if all(_close(a, b, 0.86) for a, b in zip(keys[i:i + n], pk)):
                hits.append((i, i + n, phrase))
    return hits


# ---------------------------------------------------------------- places
def _place_index():
    index = []
    for name, extra in SUBURBS.items():
        index += [("".join(sound(w) for w in a.lower().split()), len(a.split()), "suburb", name)
                  for a in [name, *extra]]
    for name, (_, extra) in LOCALITIES.items():
        index += [("".join(sound(w) for w in a.lower().split()), len(a.split()), "locality", name)
                  for a in [name, *extra]]
    return index


_PLACES = _place_index()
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
    "pain house home here this that of near paas ithe tithe amchya majhya").split()}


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
                if _close(joined, alias, 0.86):
                    score = SequenceMatcher(None, joined, alias).ratio()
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
            return ", ".join(filter(None, [locality, suburb and suburb[0]])), "unlisted"
    if locality:
        parent = LOCALITIES[locality][0]
        if suburb and suburb[1] not in parent:
            parent = suburb[0]                                # speaker named another suburb
        return f"{locality}, {parent}", "known"
    if suburb:
        return suburb[0], "known"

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
    tokens = tokenize(text)
    keys = [k for _, k in tokens]
    help_hits = _find(keys, _HELP)
    hits = [(s, e, p, t) for t, c in _INC.items() for s, e, p in _find(keys, c)]
    hits = [h for h in hits if not any(
        o[0] <= h[0] and h[1] <= o[1] and (o[1] - o[0]) > (h[1] - h[0]) for o in hits)]
    if not help_hits and _find(keys, _CANCEL):                # "no fire here" - unless also shouting for help
        hits = [h for h in hits if h[3] != "FIRE"]

    types = [t for t in INCIDENTS if any(h[3] == t for h in hits)]
    if not types and help_hits:
        types = ["GENERAL_HELP"]
    used = {i for s, e, *_ in hits + help_hits for i in range(s, e)}
    location, match = _locate(tokens, used)

    summary = ""
    if types:
        summary = " + ".join(LABELS[t] for t in types)
        summary += f" reported in {location}" if location else " reported, location not stated"
    query = location and (location if match == "unlisted" and "," not in location else f"{location}, Maharashtra")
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
