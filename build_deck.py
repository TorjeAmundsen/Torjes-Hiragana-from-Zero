"""Build Torjes-Hiragana-from-Zero.apkg from cards.txt and the recordings in audio/.

    python build_deck.py [--out FILE]

Stops with an error if a word breaks the build-up rule or a recording is missing.

The deck also gets its own options preset, see PRESET. The deck, note type, notes and preset keep the same IDs from build to build. Importing a new build
updates the cards people already have, without duplicates and without losing their reviews.
"""
import argparse, html, json, os, sqlite3, sys, tempfile, zipfile

import genanki
from cardlib import (HERE, CardsError, load, units, rule_problems, CATEGORIES, EXPLANATIONS, SECTION_LABEL, FONT_FILE, FONT_FAMILY,
                     LESSONS, LESSON_SITE, lesson_link_text)

DECK_NAME = "Torje's Hiragana from Zero"
# Never change these IDs or the note guids below. Anki matches on them when someone imports a newer build.
DECK_ID = 1735532871
MODEL_ID = 1735532872
PRESET_ID = 1735532873
OUT = "Torjes-Hiragana-from-Zero.apkg"

# The deck's options preset. Anki only applies it if the importer ticks "Import any deck presets",
# and only adds it once: a later build with other values doesn't change a preset people already have.
PRESET = {
    "name": "Torje's Hiragana from Zero",
    "new_per_day": 20,
    "reviews_per_day": 9999,       # no review limit, so reviews never pile up behind a cap
    "desired_retention": 0.90,     # used when FSRS is on. FSRS itself is a collection setting a deck can't turn on.
}

DESCRIPTION = """\
<p>Each card teaches one hiragana, with a word made only of the ones you already know.</p>
<ol>
<li>Press Study Now. Say the sound out loud, then press space to check.</li>
<li>Got the sound wrong? Press <b>Again</b>. Got it right? Press <b>Good</b>. Ignore the other two buttons.</li>
<li>Only the hiragana's sound counts. The example word and its meaning are there to help, not to be graded.</li>
<li>Come back every day until Anki says you're done. Missed days pile up.</li>
</ol>
<p>Turn on FSRS in the deck options, under the gear or Options at the bottom of this page. It schedules reviews better.
Credits are on <a href="https://github.com/TorjeAmundsen/Torjes-Hiragana-from-Zero#credits-and-licences">GitHub</a>.</p>
"""

FIELDS = ["Kana", "Romaji", "KanaNote", "Word", "WordHighlighted", "Spelling", "Meaning",
          "Category", "WordNote", "Section", "Number", "KanaClass", "KanaAudio", "WordAudio", "Lesson", "CategoryHelp"]

FRONT = """<div class="sec">{{Section}}</div>
<div class="kana {{KanaClass}}">{{Kana}}</div>"""

# The "?" in the word-type pill opens a tooltip with a short explanation of the word type and, where there is one,
# a link to the Cure Dolly lesson about it. It opens on hover with a mouse and on tap on a phone
# (tabindex makes it focusable, and the tooltip shows while it has focus).
BACK = """<div class="sec">{{Section}}</div>
<div class="kana {{KanaClass}}">{{Kana}}</div>
<div class="rom"><span>{{Romaji}}</span>{{KanaAudio}}</div>
{{#KanaNote}}<div class="knote">{{KanaNote}}</div>{{/KanaNote}}
{{#Word}}
<div class="panel">
  <div class="word"><span>{{WordHighlighted}}</span>{{WordAudio}}</div>
  {{#Spelling}}<div class="spell">usually written <span class="jp">{{Spelling}}</span></div>{{/Spelling}}
  <div class="mean">{{Meaning}}</div>
  {{#WordNote}}<div class="wnote">{{WordNote}}</div>{{/WordNote}}
  <div class="meta"><span class="cat">{{Category}}{{#CategoryHelp}}<span class="help" tabindex="0">?<span class="tip"><span class="tipbox">{{CategoryHelp}}{{#Lesson}}<span class="more">{{Lesson}}</span>{{/Lesson}}</span></span></span>{{/CategoryHelp}}</span></div>
</div>
{{/Word}}"""

# Night mode: Anki desktop and AnkiMobile mark it with .nightMode, AnkiDroid with .night_mode.
# The colours come from Anki's own theme variables (--canvas and friends), so the card matches the rest of Anki.
# The fallbacks are Anki 26.11's values, for apps that don't set the variables.
CSS = """
@font-face { font-family: "FONT_FAMILY_HERE"; src: url("FONT_FILE_HERE") format("woff2"); }
.card { font-family: system-ui, "FONT_FAMILY_HERE", "Noto Sans JP", "Noto Sans CJK JP", "Hiragino Sans", "Yu Gothic", "Meiryo", sans-serif;
        background: var(--canvas, #f5f5f5); color: var(--fg, #18181b); text-align: center; padding: 20px 16px 28px; font-size: 18px; line-height: 1.4; }
.jp, .kana, .word, .spell, .knote, .wnote { font-family: "FONT_FAMILY_HERE", "Noto Sans JP", "Noto Sans CJK JP", "Hiragino Sans", "Yu Gothic", "Meiryo", sans-serif; }
.sec { font-size: 11px; letter-spacing: .12em; text-transform: uppercase; opacity: .45; }
.kana { font-size: 128px; line-height: 1.1; margin-top: 6px; }
.kana.wide { font-size: 60px; margin: 30px 0 14px; }
.rom { font-size: 22px; opacity: .7; display: flex; align-items: center; justify-content: center; gap: 6px; }
.rom .replay-button svg, .word .replay-button svg { width: 30px; height: 30px; }
.knote { font-size: 14px; opacity: .75; max-width: 26em; margin: 8px auto 0; }
.panel { background: var(--canvas-elevated, #fff); border-radius: 18px; box-shadow: 0 1px 3px rgba(0,0,0,.08), 0 8px 24px rgba(0,0,0,.05);
         max-width: 380px; margin: 26px auto 0; padding: 22px 20px 18px; }
.word { font-size: 40px; display: flex; align-items: center; justify-content: center; gap: 8px; }
.word .new { color: #4f46e5; }
.spell { font-size: 14px; opacity: .55; margin-top: 2px; }
.mean { font-size: 21px; margin-top: 10px; }
.wnote { font-size: 14px; opacity: .75; margin-top: 8px; }
.meta { margin-top: 16px; font-size: 13px; }
.cat { position: relative; display: inline-flex; align-items: center; gap: 6px; background: rgba(0,0,0,.06); border-radius: 999px; padding: 3px 12px; }
.help { display: inline-flex; align-items: center; justify-content: center; width: 16px; height: 16px;
        border-radius: 50%; background: rgba(0,0,0,.12); font-size: 11px; font-weight: 600; cursor: pointer; outline: none; }
.tip { visibility: hidden; opacity: 0; transition: opacity .15s, visibility 0s linear .35s; position: absolute; bottom: 100%; left: 50%; transform: translateX(-50%); padding-bottom: 8px;
       width: 260px; max-width: 80vw; font-weight: 400; z-index: 1; }
.tipbox { display: block; background: var(--canvas-overlay, #fcfcfc); color: var(--fg, #18181b); text-align: left;
          border: 1px solid var(--border, #c4c4c4); border-radius: 10px; box-shadow: 0 6px 20px rgba(0,0,0,.15);
          padding: 10px 12px; font-size: 13px; line-height: 1.4; }
.tipbox .more { display: block; margin-top: 6px; }
.tipbox a { color: var(--fg-link, #1d4ed8); text-underline-offset: 2px; }
.help:hover .tip, .help:focus .tip, .help:focus-within .tip { visibility: visible; opacity: 1; transition-delay: 0s; }
/* Moving the mouse from the ? up to the tooltip crosses a strip of the pill. This invisible box covers that strip so the
   ? stays hovered, and the delay above keeps the tooltip open a moment longer if the mouse still slips off. */
.help:hover::before { content: ""; position: absolute; left: 0; right: 0; bottom: 50%; height: 24px; }

.nightMode.card, .nightMode .card, .night_mode .card { background: var(--canvas, #2c2c2c); color: var(--fg, #ececee); }
.nightMode .panel, .night_mode .panel { background: var(--canvas-elevated, #363636); box-shadow: none; }
.nightMode .word .new, .night_mode .word .new { color: #a5b4fc; }
.nightMode .cat, .night_mode .cat { background: rgba(255,255,255,.08); }
.nightMode .help, .night_mode .help { background: rgba(255,255,255,.16); }
.nightMode .tipbox, .night_mode .tipbox { background: var(--canvas-overlay, #2c2c2c); color: var(--fg, #ececee);
                                         border-color: var(--border, #202020); box-shadow: 0 6px 20px rgba(0,0,0,.4); }
.nightMode .tipbox a, .night_mode .tipbox a { color: var(--fg-link, #bfdbfe); }
"""


def highlight(word, kana, part=""):
    """Return the word as HTML with the card's kana wrapped in <span class="new">, which the CSS colours.
    The match is by unit, so the き card doesn't colour the き in きゃ.
    Long-vowel cards pass `part`, the bit of the word to colour, such as かあ in おかあさん.
    Only its first occurrence is coloured."""
    if part:
        i = word.index(part)
        return html.escape(word[:i]) + f'<span class="new">{html.escape(part)}</span>' + html.escape(word[i + len(part):])
    return " ".join("".join(f'<span class="new">{html.escape(u)}</span>' if u == kana else html.escape(u)
                            for u in units(chunk))
                    for chunk in word.split(" "))


def lesson_link(code):
    """A link to the Cure Dolly lesson about this word type, for the curious, or "" if there's none."""
    if code not in LESSONS:
        return ""
    return f'<a href="{html.escape(LESSON_SITE + LESSONS[code][2])}">{html.escape(lesson_link_text(code))}</a>'


def add_preset(apkg):
    """Give the deck its own options preset inside the package. genanki always uses Anki's Default preset,
    so this edits the package's database after genanki has written it."""
    with tempfile.TemporaryDirectory() as tmp:
        with zipfile.ZipFile(apkg) as z:
            z.extractall(tmp)
            names = z.namelist()
        db = sqlite3.connect(os.path.join(tmp, "collection.anki2"))
        decks_json, dconf_json = db.execute("select decks, dconf from col").fetchone()
        decks, dconf = json.loads(decks_json), json.loads(dconf_json)
        preset = json.loads(json.dumps(dconf["1"]))   # a copy of Default, so every other setting is Anki's
        preset.update(id=PRESET_ID, name=PRESET["name"], desiredRetention=PRESET["desired_retention"])
        preset["new"]["perDay"] = PRESET["new_per_day"]
        preset["rev"]["perDay"] = PRESET["reviews_per_day"]
        dconf[str(PRESET_ID)] = preset
        decks[str(DECK_ID)]["conf"] = PRESET_ID
        db.execute("update col set decks = ?, dconf = ?", (json.dumps(decks), json.dumps(dconf)))
        db.commit()
        db.close()
        with zipfile.ZipFile(apkg, "w", zipfile.ZIP_DEFLATED) as z:
            for name in names:
                z.write(os.path.join(tmp, name), name)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", default=os.path.join(HERE, OUT), help=f"output file (default: {OUT})")
    args = ap.parse_args()
    try:
        cards = load()
    except CardsError as e:
        sys.exit(f"error: {e}")
    for c, word, why in rule_problems(cards):
        sys.exit(f"error: {c['kana']}: {word} {why}")
    model = genanki.Model(
        MODEL_ID, "Torje's Hiragana from Zero",
        fields=[{"name": f} for f in FIELDS],
        templates=[{"name": "Kana to sound and word", "qfmt": FRONT, "afmt": BACK}],
        css=CSS.replace("FONT_FAMILY_HERE", FONT_FAMILY).replace("FONT_FILE_HERE", os.path.basename(FONT_FILE)),
    )
    deck = genanki.Deck(DECK_ID, DECK_NAME, description=DESCRIPTION)
    font = os.path.join(HERE, FONT_FILE)
    if not os.path.exists(font):
        sys.exit(f"error: {FONT_FILE} is missing. Run python make_font.py")
    media = [font]

    def sound(name):
        """Return the [sound:] tag for a file in audio/ and add the file to the package. Stops if it's missing."""
        if not name:
            return ""
        path = os.path.join(HERE, "audio", name)
        if not os.path.exists(path):
            sys.exit(f"error: recording {name} is missing from audio/")
        media.append(path)
        return f"[sound:{name}]"

    for n, c in enumerate(cards, 1):
        w = c["options"][0] if c["options"] else {}
        word = w.get("word", "")
        cat_label = CATEGORIES.get(w.get("cat", ""), "")
        spelling = w.get("spelling", "")
        fields = {
            "Kana": html.escape(c["kana"]),
            "Romaji": html.escape(c["romaji"]),
            "KanaNote": html.escape(c["note"]),
            "Word": html.escape(word),
            "WordHighlighted": highlight(word, c["kana"], w.get("highlight", "")) if word else "",
            # Only shown when it differs from the word, so いい doesn't say "usually written いい".
            "Spelling": html.escape(spelling) if spelling.replace(" ", "") != word.replace(" ", "") else "",
            "Meaning": html.escape(w.get("meaning", "")),
            "Category": html.escape(cat_label),
            "WordNote": html.escape(w.get("note", "")),
            "Section": html.escape(SECTION_LABEL[c["section"]]),
            "Number": str(n),
            "KanaClass": "wide" if " / " in c["kana"] else "",   # two spellings, like えい / ええ, need a smaller font
            "Lesson": lesson_link(w.get("cat", "")),
            "CategoryHelp": html.escape(EXPLANATIONS.get(w.get("cat", ""), "")),
            "KanaAudio": sound(c["audio"]),
            "WordAudio": sound(w.get("audio", "")),
        }
        note = genanki.Note(
            model=model,
            fields=[fields[f] for f in FIELDS],
            guid=genanki.guid_for("hiragana-from-zero", c["kana"]),
            tags=[f"hiragana::{c['section']}"],
            due=n,
        )
        deck.add_note(note)
    genanki.Package(deck, media_files=media).write_to_file(args.out)
    add_preset(args.out)
    print(f"wrote {args.out}: {len(cards)} cards, {len(media) - 1} recordings and the font")


if __name__ == "__main__":
    main()
