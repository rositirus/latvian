"""Build index.html from content/curriculum.txt and scripts/template.html."""
import hashlib, json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GROUP_ORDER_FIRST = ["Basics", "Settling in"]


FIX = dict(re.split(r"\s*=\s*", l.strip(), maxsplit=1)
           for l in (ROOT / "content" / "pronunciation.txt").read_text(encoding="utf-8").splitlines()
           if l.strip() and not l.startswith("#"))
LETTERS = r"[^\W\d_]+"


def respell(text):
    """Text as the voice must read it: words from content/pronunciation.txt are respelled."""
    def one(m):
        w = m.group(0)
        f = FIX.get(w.lower())
        return w if not f else f[0].upper() + f[1:] if w[0].isupper() else f
    return re.sub(LETTERS, one, text)


def audio_id(text: str) -> str:
    # A respelled clip gets a new name, because browsers keep the old file for a year.
    key = "|".join([text] + [FIX[w.lower()] for w in re.findall(LETTERS, text) if w.lower() in FIX])
    return hashlib.md5(key.encode("utf-8")).hexdigest()[:10]


def parse(path=ROOT / "content" / "curriculum.txt"):
    modules, group = [], None
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("# Latvian curriculum") or line.startswith("# Format:"):
            continue
        if line.startswith("## "):
            group = line[3:]
            continue
        if line.startswith("# "):
            modules.append({"t": line[2:], "g": group, "w": [], "s": []})
            continue
        if line.startswith("! "):  # rule note (Grammar)
            modules[-1].setdefault("n", []).append(line[2:])
            continue
        if line.startswith("|# "):  # new table with a heading
            modules[-1].setdefault("tbs", []).append({"h": line[3:], "tb": []})
            continue
        if line.startswith("|"):  # table row: | a | b | c |
            if not modules[-1].get("tbs"):
                modules[-1]["tbs"] = [{"tb": []}]
            modules[-1]["tbs"][-1]["tb"].append([c.strip() for c in line.strip("|").split("|")])
            continue
        sentence = line.startswith("> ")
        if sentence:
            line = line[2:]
        say = None
        m = re.search(r"\s*\{say:\s*(.+?)\}\s*$", line)
        if m:
            say, line = m.group(1), line[: m.start()]
        lv, en = [x.strip() for x in line.split(" = ", 1)]
        modules[-1]["s" if sentence else "w"].append([lv, en])
        if say:
            modules[-1].setdefault("say", {})[lv] = say
    order = []
    for mod in modules:
        if mod["g"] not in order:
            order.append(mod["g"])
    for g in reversed(GROUP_ORDER_FIRST):
        if g in order:
            order.remove(g)
            order.insert(0, g)
    modules.sort(key=lambda mod: order.index(mod["g"]))  # stable
    return modules


COURSE_LEVELS = ["A0", "A1.1", "A1.2", "A2.1", "A2.2", "B1.1", "B1.2", "B2.1", "B2.2", "C1.1", "C1.2", "C2.1", "C2.2"]
coband = lambda lv: "A1" if lv == "A0" else lv[:2]
LEVELS = ["A1–A2", "B1–B2", "C1–C2"]
CEFR = {c: g for g in LEVELS for c in g.split("–")}  # A1 → A1–A2 …


def _lines(prefix):
    for f in sorted((ROOT / "content").glob(prefix + "*.txt")):
        if f.name != "reading_words.txt":
            yield from f.read_text(encoding="utf-8").splitlines()


def parse_reading():
    out = []
    for raw in _lines("reading"):
        line = raw.strip()
        if not line:
            continue
        if line.startswith("# "):
            p = [x.strip() for x in line[2:].split("|")]
            if len(p) == 4 and p[0] in COURSE_LEVELS:
                out.append({"l": CEFR[coband(p[0])], "c": p[0], "t": p[1], "e": p[2], "k": p[3], "p": []})
            continue
        if line == "--":
            out[-1]["p"].append(None)
            continue
        lv, en = [x.strip() for x in line.split("|", 1)]
        out[-1]["p"].append([lv, en])
    out.sort(key=lambda r: COURSE_LEVELS.index(r["c"]))
    return out


def parse_speaking():
    out = []
    for raw in _lines("speaking"):
        line = raw.strip()
        if not line:
            continue
        if line.startswith("# "):
            p = [x.strip() for x in line[2:].split("|")]
            if len(p) == 4 and p[0] in COURSE_LEVELS:
                out.append({"l": CEFR[coband(p[0])], "c": p[0], "t": p[1], "e": p[2], "k": p[3], "q": [], "v": [], "st": [], "a": []})
            continue
        if line[0] not in "?+>=":
            continue
        lv, _, en = line[1:].partition("|")
        out[-1][{"?": "q", "+": "v", ">": "st", "=": "a"}[line[0]]].append([lv.strip(), en.strip()])
    out.sort(key=lambda r: COURSE_LEVELS.index(r["c"]))
    return out


WORD_RE = re.compile(r"[A-Za-zĀČĒĢĪĶĻŅŠŪŽāčēģīķļņšūž]+")




def parse_course():
    """Read content/course*.txt. A level ("## LV | title | can-do") may be continued in later files
    with just "## LV"; lessons are grouped by module ("### Module") in first-seen order."""
    levels = {}
    for f in sorted((ROOT / "content").glob("course*.txt")):
        lvl = mod = None
        for raw in f.read_text(encoding="utf-8").splitlines():
            line = raw.strip()
            if not line or (line.startswith("# ") and lvl is None):
                continue
            if line.startswith("## "):
                p = [x.strip() for x in line[3:].split("|")]
                lvl = levels.setdefault(p[0], {"lv": p[0], "t": "", "d": "", "ls": []})
                if len(p) == 3:
                    lvl["t"], lvl["d"] = p[1], p[2]
                continue
            if line.startswith("### "):
                mod = line[4:].strip()
                continue
            if line.startswith("@ "):  # add to an existing lesson of this level
                t = line[2:].strip()
                cur = next(x for lv in levels.values() for x in lv["ls"] if x["t"] == t)
                continue
            if line.startswith("# "):
                t, _, e = line[2:].partition("|")
                cur = {"m": mod, "t": t.strip(), "e": e.strip(), "x": [], "w": [], "s": [], "tbs": [], "q": []}
                lvl["ls"].append(cur)
                continue
            L = cur
            if line.startswith("? "):
                L["x"].append(line[2:])
            elif line.startswith("|# "):
                L["tbs"].append({"h": line[3:], "tb": []})
            elif line.startswith("|"):
                if not L["tbs"]:
                    L["tbs"].append({"h": "", "tb": []})
                L["tbs"][-1]["tb"].append([c.strip() for c in line.strip("|").split("|")])
            elif line.startswith("* "):
                L["q"].append([c.strip() for c in line[2:].split("|")])
            elif line.startswith("+ ") or line.startswith("> "):
                body, say = line[2:], None
                m = re.search(r"\s*\{say:\s*(.+?)\}\s*$", body)
                if m:
                    say, body = m.group(1), body[: m.start()]
                lv, en = [x.strip() for x in body.split(" = ", 1)]
                if say:
                    L.setdefault("say", {})[lv] = say
                L["w" if line[0] == "+" else "s"].append([lv, en])
    seen = set()
    for k in COURSE_LEVELS:
        for L in levels.get(k, {"ls": []})["ls"]:
            ws = []
            for w in L["w"]:
                key = w[0].lower()
                if key not in seen:
                    seen.add(key)
                    ws.append(w)
            L["w"] = ws
    out = []
    for k in COURSE_LEVELS:
        if k in levels:
            lvl = levels[k]
            mods = list(dict.fromkeys(L["m"] for L in lvl["ls"]))
            lvl["ls"].sort(key=lambda L: mods.index(L["m"]))
            out.append(lvl)
    return out


def parse_focus():
    """Read content/focus.txt: hand-picked Focus material, keyed by course lesson title (format in README)."""
    out = []
    pair = lambda t: [x.strip() for x in t.split(" = ", 1)]
    cells = lambda t: [x.strip() for x in t.split("|")]
    for raw in (ROOT / "content" / "focus.txt").read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("## "):
            continue
        k, body = line[0], line[1:].strip()
        if k == "#":
            out.append({"k": body, "w": [], "p": [], "d": [], "dq": [], "g": [], "gq": [],
                        "r": [], "rq": [], "s": []})
            continue
        T = out[-1]
        if k in "+>=-":
            T[{"+": "w", ">": "p", "=": "r", "-": "d"}[k]].append(pair(body))
        elif k in "*%!?~":
            T[{"*": "dq", "%": "rq", "!": "s", "?": "g", "~": "gq"}[k]].append(cells(body))
        else:
            raise ValueError("focus.txt: " + line)
    for T in out:  # [gap sentence, right, wrong, wrong, English] -> add the full sentence for the audio clip
        for q in T["gq"]:
            q.append(re.sub(r"\s*\(.*?\)", "", q[0]).replace("___", q[1]))
        want = {"w": 8, "p": 6, "dq": 2, "g": 1, "gq": 3, "rq": 2, "s": 3}
        bad = {k: len(T[k]) for k, n in want.items() if len(T[k]) != n}
        assert not bad, (T["k"], bad)
    titles = {L["t"] for c in parse_course() for L in c["ls"]}
    assert not (miss := [T["k"] for T in out if T["k"] not in titles]), miss
    return out


def glossary(modules, reading):
    """Meaning for every word form in the reading texts: curriculum single words, then reading_words.txt."""
    g = {}
    for mod in [L for c in parse_course() for L in c["ls"]]:
        for lv, en in mod["w"]:
            k = lv.lower().strip()
            if re.fullmatch(r"[a-zāčēģīķļņšūž]+", k):
                g.setdefault(k, en)
    for raw in (ROOT / "content" / "reading_words.txt").read_text(encoding="utf-8").splitlines():
        if raw.strip() and not raw.startswith("#") and "=" in raw:
            k, v = raw.split("=", 1)
            g[k.strip().lower()] = v.strip()
    used = {w.lower() for r in reading for x in r["p"] if x for w in WORD_RE.findall(x[0])}
    return {k: v for k, v in g.items() if k in used}


def items(modules, reading=None, speaking=None, course=None):
    """Yield (display_text, spoken_text, rate) for every clip."""
    for sec in parse_course() if course is None else course:
        for L in sec["ls"]:
            for lv, _ in L["w"] + L["s"]:
                if lv in L.get("say", {}):
                    yield lv, L["say"][lv], "-25%"
                    continue
                yield lv, re.sub(r"^[AB]: ", "", lv).replace(" / ", ", ").replace("…", ""), "-10%"
    for T in parse_focus():
        for lv, _ in T["w"] + T["p"] + T["r"]:
            yield lv, lv, "-10%"
        for lv, _ in T["d"]:
            yield lv[3:], lv[3:], "-10%"
        for lv in [q[-1] for q in T["gq"]] + [x[1] for x in T["s"]]:
            yield lv, lv, "-10%"
    for mod in modules:
        for lv, _ in mod["w"] + mod["s"]:
            spoken = mod.get("say", {}).get(lv)
            yield lv, spoken or lv, "-25%" if spoken else "-10%"
    reading = parse_reading() if reading is None else reading
    speaking = parse_speaking() if speaking is None else speaking
    for r in reading:
        for x in r["p"]:
            if x:
                yield x[0], x[0], "-10%"
        for w in {w.lower() for x in r["p"] if x for w in WORD_RE.findall(x[0])}:
            yield w, w, "-10%"
    for s in speaking:
        for k in ("q", "v", "st", "a"):
            for x in s[k]:
                yield x[0], x[0].replace("…", ""), "-10%"


def main():
    modules = []
    reading, speaking = parse_reading(), parse_speaking()
    course = parse_course()
    aid = {lv: audio_id(lv) for lv, _, _ in items(modules, reading, speaking, course)}
    data = []
    for c in course:
        for L in c["ls"]:
            L.pop("say", None)
    html = (ROOT / "scripts" / "template.html").read_text(encoding="utf-8")
    dump = lambda x: json.dumps(x, ensure_ascii=False, separators=(",", ":"))
    js = ("var M=" + dump(data) + ",CO=" + dump(course) + ",R=" + dump(reading) + ",SP=" + dump(speaking)
          + ",FO=" + dump(parse_focus())
          + ",RW=" + dump(glossary(modules, reading)) + ",SF=" + dump(FIX) + ";\n")
    name = "data/" + hashlib.md5(js.encode("utf-8")).hexdigest()[:10] + ".js"
    (ROOT / "data").mkdir(exist_ok=True)
    for old in (ROOT / "data").glob("*.js"):
        old.unlink()
    (ROOT / name).write_text(js, encoding="utf-8")
    html = html.replace("__DATAJS__", name)
    fmt = lambda n: f"{n:,}"
    nw = sum(len(L["w"]) for c in course for L in c["ls"])
    for k, v in {"__LESSONS__": str(sum(len(c["ls"]) for c in course)), "__WORDS__": fmt(nw),
                 "__TEXTS__": str(len(reading)), "__TOPICS__": str(len(speaking))}.items():
        html = html.replace(k, v)
    out = ROOT / "index.html"
    out.write_text(html, encoding="utf-8")
    words = sum(len(m["w"]) for m in modules)
    sents = sum(len(m["s"]) for m in modules)
    print(f"Built {out.relative_to(ROOT)}: {len(modules)} modules, {words} words, {sents} sentences, "
          f"{len(reading)} texts, {len(speaking)} speaking topics, {sum(len(c["ls"]) for c in course)} course lessons, {len(aid)} audio clips")


if __name__ == "__main__":
    main()
