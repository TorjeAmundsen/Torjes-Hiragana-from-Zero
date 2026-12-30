"""Check every card in cards.txt. Exits with status 1 if anything is wrong.

1. The build-up rule. A word may only use kana from its own card or earlier ones.
2. The recordings. Every file cards.txt names must be in audio/ with a line in audio/CREDITS.md,
   and every file in audio/ must belong to a card.
3. The font. fonts/_hfz-NotoSansJP.woff2 must have exactly the characters the cards show, plus those
   of every word in candidates.txt. If it doesn't, run make_font.py.
4. The dictionary. JMdict must have the word, and list the given usual spelling for it.

Check 4 needs a Yomitan-format JMdict zip, such as JMdict_english.zip from
https://github.com/yomidevs/jmdict-yomitan/releases. Without one, only checks 1 to 3 run.

    python verify_cards.py [path/to/JMdict_english.zip]
"""
import argparse, json, os, sys, zipfile

from cardlib import HERE, CANDIDATES, CardsError, load, rule_problems, font_wanted, font_chars, FONT_FILE

AUDIO = os.path.join(HERE, "audio")
CREDITS = os.path.join(AUDIO, "CREDITS.md")


def check_rule(cards, problem):
    for c, word, why in rule_problems(cards):
        problem(f"RULE {c['kana']}: {word} {why}")


def check_audio(cards, problem):
    credits = None
    if os.path.exists(CREDITS):
        with open(CREDITS, encoding="utf-8") as f:
            credits = f.read()
    else:
        problem("CREDIT audio/CREDITS.md is missing")
    used = set()
    for c in cards:
        named = [(c["kana"], c["audio"])] + [(f"{c['kana']} {o['word']}", o["audio"]) for o in c["options"]]
        for what, name in named:
            if not name:
                continue
            used.add(name)
            if not os.path.exists(os.path.join(AUDIO, name)):
                problem(f"AUDIO {what}: {name} is missing from audio/")
            elif credits is not None and f"| {name} |" not in credits:
                problem(f"CREDIT {what}: {name} is not listed in audio/CREDITS.md")
    if os.path.isdir(AUDIO):
        for f in sorted(os.listdir(AUDIO)):
            if f != "CREDITS.md" and not f.startswith(".") and f not in used:   # skip .DS_Store and the like
                problem(f"UNUSED audio/{f} isn't used by any card")


def check_font(cards, candidates, problem):
    font = os.path.join(HERE, FONT_FILE)
    if not os.path.exists(font):
        problem(f"FONT {FONT_FILE} is missing. Run python make_font.py")
        return
    want, have = font_wanted(cards, candidates), font_chars(font)
    if want - have:
        problem(f"FONT {FONT_FILE} has no glyph for {' '.join(sorted(want - have))}. Run python make_font.py")
    elif have - want:
        problem(f"FONT {FONT_FILE} has characters that are no longer wanted. Run python make_font.py")


def load_jmdict(path):
    """Read a Yomitan term-bank zip into a dict from reading to the set of spellings JMdict gives for it.
    Kana-only entries have no separate reading, so the headword is the key."""
    idx = {}
    with zipfile.ZipFile(path) as z:
        banks = [name for name in z.namelist() if name.startswith("term_bank")]
        if not banks:
            sys.exit(f"error: {path} has no term_bank files. Is it a Yomitan dictionary zip?")
        for name in banks:
            for row in json.loads(z.read(name)):
                expr, reading, sequence = row[0], row[1], row[6]
                if sequence > 0:   # redirects from one spelling to another entry have negative numbers
                    idx.setdefault(reading or expr, set()).add(expr)
    return idx


def check_jmdict(cards, idx, problem):
    for c in cards:
        for o in c["options"]:
            if o["cat"] == "PHR":   # phrases like きを つけて aren't dictionary entries
                continue
            spellings = idx.get(o["word"])
            if not spellings:
                problem(f"JMDICT {c['kana']}: {o['word']} not found")
            elif o["spelling"] not in spellings:
                problem(f"SPELLING {c['kana']}: {o['word']} {o['spelling']} (JMdict has {', '.join(sorted(spellings)[:5])})")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jmdict", nargs="?", help="a Yomitan-format JMdict zip, for check 4")
    args = ap.parse_args()
    try:
        cards = load()
        candidates = load(CANDIDATES, one_word=False)
    except CardsError as e:
        sys.exit(f"error: {e}")

    problems = []

    def problem(msg):
        print(msg)
        problems.append(msg)

    check_rule(cards, problem)
    for c, word, why in rule_problems(candidates):
        problem(f"RULE candidates.txt {c['kana']}: {word} {why}")
    check_audio(cards, problem)
    check_font(cards, candidates, problem)
    if args.jmdict:
        check_jmdict(cards, load_jmdict(args.jmdict), problem)
    words = sum(len(c["options"]) for c in cards)
    skipped = "" if args.jmdict else " (JMdict check skipped: no zip given)"
    print(f"{len(cards)} cards, {words} words, {len(problems)} problems{skipped}")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
