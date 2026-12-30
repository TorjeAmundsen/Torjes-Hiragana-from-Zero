"""Code the deck's scripts share: the cards.txt parser, the build-up rule, the labels and the bundled font."""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
CARDS = os.path.join(HERE, "cards.txt")
CANDIDATES = os.path.join(HERE, "candidates.txt")   # every word considered, several per card

# Word-type code used in cards.txt -> the label on the card's word-type pill. The terms follow Cure Dolly.
CATEGORIES = {
    "N":    "Noun",
    "NP":   "Noun (position)",
    "NV":   "Noun (made from a verb)",
    "NI":   "Noun (used like \"I\")",
    "NQ":   "Noun (question word)",
    "AN":   "Adjectival noun",
    "SN":   "する noun",
    "ADV":  "Adverbial noun",
    "ADJ":  "Adjective",
    "VG":   "Godan verb",
    "VI":   "Ichidan verb",
    "VX":   "Irregular verb",
    "DIR":  "Directional word",
    "DIRQ": "Directional question word",
    "SFX":  "Sound-effect word",
    "EXC":  "Exclamation / answer",
    "CONJ": "Conjunction",
    "SET":  "Set expression",
    "PHR":  "Phrase",
}

# Word-type code -> the short explanation in the tooltip on the word-type pill.
EXPLANATIONS = {
    "N":    "A word for a thing, person, place or idea. Japanese nouns have no plural and never change form.",
    "NP":   "A noun for where something is compared to something else, like on top or inside. It works like any other noun.",
    "NV":   "A verb in its い-stem form, used as a noun. Many Japanese nouns are made this way.",
    "NI":   "Japanese has no real pronouns. Words like this are ordinary nouns, and people leave them out when it's clear who they mean.",
    "NQ":   "A noun that asks a question. It goes where the answer would go.",
    "AN":   "A noun that describes things. It takes な when it comes right before the noun it describes.",
    "SN":   "A noun that turns into a verb when you add する, to do.",
    "ADV":  "A noun that can describe a verb on its own, with no particle after it.",
    "ADJ":  "A describing word. True adjectives always end in い.",
    "VG":   "Most Japanese verbs are godan verbs. Their last sound changes when the verb changes form.",
    "VI":   "Ichidan verbs end in る, and drop the る when the verb changes form.",
    "VX":   "Japanese has only two irregular verbs, する, to do, and くる, to come.",
    "DIR":  "These words point at things. こ is near me, そ is near you, あ is over there, and ど asks which.",
    "DIRQ": "The ど words ask which one, or where.",
    "SFX":  "Japanese has many words that copy a sound, or describe how something looks or feels.",
    "EXC":  "A word said on its own, as a reaction or a reply.",
    "CONJ": "A word that joins two sentences, like but or so.",
    "SET":  "A fixed expression, used as a whole.",
    "PHR":  "A few words that go together. Learn it as one piece for now.",
}
if set(EXPLANATIONS) != set(CATEGORIES):
    raise SystemExit("cardlib.py: EXPLANATIONS and CATEGORIES must list the same word types")

# Word-type code -> the Cure Dolly lesson that explains it: (lesson number, short title, page on the transcript site).
# The card links to it for anyone curious. Word types with no clear lesson have no link.
LESSON_SITE = "https://kellenok.github.io/cure-script/"
LESSONS = {
    "N":    (1, "The basic types of sentences", "1-the-basic-types-of-sentences.html"),
    "NI":   (75, "Japanese is not English", "75-japanese-is-not-english-how-expression-strategies-differ-polite-%E8%8B%B1%E6%9C%AC%E8%AA%9E-rude-japanese.html"),
    "NV":   (72, "The い-stem", "72-the-great-connector-%E3%81%84-stem-magic.html"),
    "AN":   (6, "Adjectives", "6-adjectives.html"),
    "ADJ":  (6, "Adjectives", "6-adjectives.html"),
    "SN":   (41, "5 key facts about Japanese structure", "41-5-key-facts-about-the-basic-structure-of-japanese.html"),
    "ADV":  (41, "5 key facts about Japanese structure", "41-5-key-facts-about-the-basic-structure-of-japanese.html"),
    "VG":   (5, "Verb groups", "5-verb-groups-and-the-%E3%81%A6-form.html"),
    "VI":   (5, "Verb groups", "5-verb-groups-and-the-%E3%81%A6-form.html"),
    "VX":   (5, "Verb groups", "5-verb-groups-and-the-%E3%81%A6-form.html"),
    "DIR":  (20, "Directionals", "20-directionals-%E3%81%9D%E3%82%8C-%E3%81%9D%E3%81%AE-%E3%81%9D%E3%82%93%E3%81%AA-%E3%81%9D%E3%81%86-etc.html"),
    "DIRQ": (20, "Directionals", "20-directionals-%E3%81%9D%E3%82%8C-%E3%81%9D%E3%81%AE-%E3%81%9D%E3%82%93%E3%81%AA-%E3%81%9D%E3%81%86-etc.html"),
    "SFX":  (12, "Compound verbs and nouns", "12-quotation-particle-%E3%81%A8-compound-verbs-nouns.html"),
}


def lesson_link_text(code):
    """The text of the card's lesson link, or "" if the word type has no lesson."""
    if code not in LESSONS:
        return ""
    number, title, _ = LESSONS[code]
    return f"Learn more in Cure Dolly's lesson {number}, {title}"


# Section code in cards.txt -> the label at the top of the card.
SECTION_LABEL = {
    "basic": "Basic hiragana",
    "dakuten": "Dakuten ゛ / handakuten ゜",
    "youon": "Small ゃ ゅ ょ",
    "sokuon": "Small っ",
    "long": "Long vowels",
}

# The deck ships a cut-down copy of Noto Sans JP with only the characters the cards show. make_font.py makes it.
FONT_FILE = "fonts/_hfz-NotoSansJP.woff2"   # Anki keeps media files starting with "_" even though no field names them
FONT_FAMILY = "HFZ Noto Sans JP"

SMALL = "ゃゅょ"


class CardsError(ValueError):
    """A mistake in cards.txt. The message says which line it's on."""


def units(s):
    """Split a word into the units a learner reads: one kana, or a kana with its small ゃ, ゅ or ょ.
    きょう gives きょ, う. Spaces are ignored."""
    out = []
    for ch in s.replace(" ", ""):
        if ch in SMALL and out:
            out[-1] += ch
        else:
            out.append(ch)
    return out


def load(path=CARDS, one_word=True):
    """Read cards.txt into a list of cards, in teaching order. Each card's example word is in its "options" list.

    Stops with a CardsError on a line it can't use: a missing field, an unknown section or word type,
    a second card for the same kana, or a second example word when `one_word` is set. The local picker's
    candidate list has several words per card, so it passes one_word=False.
    """
    cards, seen = [], set()

    def fail(lineno, msg):
        raise CardsError(f"{os.path.basename(path)} line {lineno}: {msg}")

    with open(path, encoding="utf-8") as f:
        for lineno, raw in enumerate(f, 1):
            line = raw.strip()
            if not line or line.startswith("#"):
                continue
            is_card = line.startswith("@")
            fields = [x.strip() for x in (line[1:] if is_card else line).split("|")]
            if is_card:
                if not 3 <= len(fields) <= 5:
                    fail(lineno, f"a card line has 3 to 5 fields, this one has {len(fields)}")
                kana, romaji, section, note, audio = (fields + [""] * 5)[:5]
                if section not in SECTION_LABEL:
                    fail(lineno, f"unknown section {section!r}. It must be one of: {', '.join(SECTION_LABEL)}")
                if kana in seen:
                    fail(lineno, f"there is already a card for {kana}")
                seen.add(kana)
                cards.append(dict(kana=kana, romaji=romaji, section=section, note=note, audio=audio, options=[]))
                continue
            if not cards:
                fail(lineno, "a word line comes before the first card line")
            card = cards[-1]
            if not 4 <= len(fields) <= 7:
                fail(lineno, f"a word line has 4 to 7 fields, this one has {len(fields)}")
            word, spelling, meaning, cat, note, highlight, audio = (fields + [""] * 7)[:7]
            if cat not in CATEGORIES:
                fail(lineno, f"unknown word type {cat!r}. The codes are at the top of cardlib.py")
            if highlight and highlight not in word:
                fail(lineno, f"the highlight {highlight!r} isn't part of {word!r}")
            if card["section"] == "long" and not highlight:
                fail(lineno, "words on long-vowel cards need the highlight field, the part of the word to colour")
            if one_word and card["options"]:
                fail(lineno, f"the {card['kana']} card already has an example word")
            card["options"].append(dict(word=word, spelling=spelling, meaning=meaning, cat=cat, note=note,
                                        highlight=highlight, audio=audio))
    return cards


def check_word(word, kana, learned, section=""):
    """Return None if `word` may go on the card for `kana`, or the reason it can't.

    The word must contain the card's kana, and every unit in it must be in `learned`, the kana taught so far.
    Long-vowel cards teach a spelling pattern, not a kana, so their words skip the first check."""
    u = units(word)
    if section != "long" and kana not in u:
        return f"doesn't contain {kana}"
    bad = [x for x in u if x not in learned]
    if bad:
        return "uses kana not taught yet: " + " ".join(dict.fromkeys(bad))   # each kana once, in order
    return None


def rule_problems(cards):
    """Check every example word against the build-up rule, card by card in teaching order.
    Yields (card, word, reason) for each word that breaks it."""
    learned = set()
    for c in cards:
        learned.add(c["kana"])
        for o in c["options"]:
            why = check_word(o["word"], c["kana"], learned, c["section"])
            if why:
                yield c, o["word"], why


def needed_chars(cards):
    """Every character the cards can show: the fields from cards.txt, the word-type and section labels,
    and printable ASCII for the fixed text on the card."""
    text = [chr(c) for c in range(0x20, 0x7f)]
    for c in cards:
        text += [c["kana"], c["romaji"], c["note"]]
        for o in c["options"]:
            text += [o["word"], o["spelling"], o["meaning"], o["note"]]
    for code, label in CATEGORIES.items():
        text += [label, EXPLANATIONS[code], lesson_link_text(code)]
    text += SECTION_LABEL.values()
    return set("".join(text))


def font_wanted(cards, candidates):
    """The characters the bundled font should have: those the cards show, plus those of every candidate word.
    With the candidates included, swapping a card's word for one of them never needs a new font."""
    return needed_chars(cards) | needed_chars(candidates)


def font_chars(path):
    """The characters a font file has glyphs for. Needs fontTools, which build_deck.py doesn't."""
    from fontTools.ttLib import TTFont
    return {chr(c) for c in TTFont(path).getBestCmap()}
