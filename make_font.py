"""Make the cut-down Noto Sans JP the deck ships, fonts/_hfz-NotoSansJP.woff2.

    python make_font.py               # always rebuild
    python make_font.py --if-needed   # only if the cards' characters changed

The full font is 9.6 MB. The deck only needs the characters its cards show, so this keeps exactly those,
plus those of every word in candidates.txt, at the regular weight. That comes to under 100 KB.
Because the candidates are included, swapping a card's word for one of them doesn't change the font.
Run this again after changing cards.txt or candidates.txt.
verify_cards.py tells you when you need to, and build.py does it for you. The full font is downloaded once into .cache/.

Noto Sans JP is under the SIL Open Font License 1.1. fonts/OFL.txt is its licence text.
"""
import argparse, hashlib, os, shutil, sys, urllib.parse, urllib.request

from fontTools import subset
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

from cardlib import HERE, CANDIDATES, CardsError, load, font_wanted, font_chars, FONT_FILE

# A fixed version of the font in Google's font repository, so every build starts from the same file.
COMMIT = "295d98a7a0c17c68f1341eaeea354e7960ea70d3"
BASE = f"https://raw.githubusercontent.com/google/fonts/{COMMIT}/ofl/notosansjp/"
SOURCES = {
    "NotoSansJP[wght].ttf": "c2f3b4d463500a2ddcd3849cded1fceeb9fd6d1c32e6cbecd568453ba50fc68f",
    "OFL.txt": "1c05c68c34f9708415aada51f17e1b0092d2cea709bf4a94cd38114f9e73d7d9",
}
OUT = os.path.join(HERE, FONT_FILE)
LICENCE = os.path.join(os.path.dirname(OUT), "OFL.txt")


def fetch(name):
    """Return the path of a source file in .cache/, downloading it first if needed. Stops if the file isn't the expected one."""
    path = os.path.join(HERE, ".cache", name)
    if not os.path.exists(path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        print(f"downloading {name}", flush=True)
        part = path + ".part"   # a cut-off download stays here and never looks like a finished file
        try:
            with urllib.request.urlopen(BASE + urllib.parse.quote(name)) as r, open(part, "wb") as f:
                shutil.copyfileobj(r, f)
        except OSError as e:
            sys.exit(f"error: couldn't download {name}: {e}")
        os.replace(part, path)
    with open(path, "rb") as f:
        digest = hashlib.sha256(f.read()).hexdigest()
    if digest != SOURCES[name]:
        sys.exit(f"error: .cache/{name} isn't the expected file. Delete it and run this again.")
    return path


def make(force=False):
    """Make the font unless it already has exactly the characters the cards need. Returns True if it wrote one."""
    want = font_wanted(load(), load(CANDIDATES, one_word=False))
    up_to_date = not force and os.path.exists(OUT) and font_chars(OUT) == want
    if up_to_date and os.path.exists(LICENCE):
        return False   # nothing to do, and nothing to download
    licence = fetch("OFL.txt")   # before the font is written, so it never ships without its licence
    if up_to_date:
        shutil.copyfile(licence, LICENCE)
        return False

    full = TTFont(fetch("NotoSansJP[wght].ttf"))
    missing = want - {chr(c) for c in full.getBestCmap()}
    if missing:
        sys.exit("error: Noto Sans JP has no glyph for " + " ".join(sorted(missing))
                 + ". Change those characters in cards.txt or candidates.txt.")
    # updateFontNames makes the names say Regular. Without it they keep the default instance's name, Thin.
    font = instancer.instantiateVariableFont(full, {"wght": 400}, updateFontNames=True)
    opts = subset.Options()
    opts.hinting = False
    opts.name_IDs = ["*"]          # keep the copyright and licence entries
    opts.name_languages = ["*"]
    sub = subset.Subsetter(opts)
    sub.populate(text="".join(sorted(want)))
    sub.subset(font)
    font["head"].modified = font["head"].created   # a fixed date, so the same cards always give the same file
    font.recalcTimestamp = False                    # otherwise saving stamps the current time over it
    font.flavor = "woff2"
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    font.save(OUT)
    shutil.copyfile(licence, LICENCE)
    print(f"wrote {FONT_FILE}: {len(want)} characters, {os.path.getsize(OUT) // 1024} KB")
    return True


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--if-needed", action="store_true", help="only rebuild if the cards' characters changed")
    args = ap.parse_args()
    try:
        wrote = make(force=not args.if_needed)
    except CardsError as e:
        sys.exit(f"error: {e}")
    if not wrote:
        print(f"{FONT_FILE} is up to date")


if __name__ == "__main__":
    main()
