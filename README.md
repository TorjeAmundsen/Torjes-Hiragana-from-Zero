# Torje's Hiragana from Zero

An Anki deck that teaches hiragana to complete beginners, one character at a time.
Every card has a real Japanese word that uses only the characters taught so far.
On card 3 you can already read あい, "love".

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/card-dark.png">
  <img src="docs/card-light.png" width="600" alt="The front of the か card shows only the character. The back adds its romaji ka with a play button, and the example word かう with か highlighted, usually written 買う, meaning to buy, a Godan verb.">
</picture>

The front shows a character. The back adds its romaji and a recording of its sound, and an example word with the new character highlighted.
The word has its own recording, its usual spelling, its meaning and its word type.

The order puts each new character to work right away:

1. The basic 46, starting い, え, あ, お, う so the first cards already make words: いい "good", いえ "house", あい "love".
2. Small っ, the double consonant.
3. Long vowels, like おかあさん and おとうさん. They come early because so many later words contain one.
4. Dakuten and handakuten, the が, ざ, だ, ば and ぱ rows.
5. Small ゃ, ゅ and ょ, as in きゃ, しゃ and ちょ.

The word types use the terms from [Cure Dolly's grammar lessons](https://kellenok.github.io/cure-script/),
so a な-adjective is called an "adjectival noun". Her lessons are a good next step once hiragana is done.
Each word type on a card has a ? next to it. Hover or tap it for a one-line explanation of that kind of word,
and for most word types a link to the Cure Dolly lesson about it, for anyone curious sooner.

## Using the deck

### Install

1. Download `Torjes-Hiragana-from-Zero.apkg` from the [latest release](../../releases/latest).
2. Open it with [Anki](https://apps.ankiweb.net/). Double-click the file, or use File, then Import.
3. In the import window, tick **Import any deck presets**. The deck then gets 20 new cards a day and no review limit.
   That's about a week for all of hiragana.
4. Turn on FSRS in the deck options, under the gear or Options at the bottom of the deck's page.
   FSRS is a setting for your whole collection, so the deck can't switch it on for you.

### Study

1. Press Study Now. Say the sound out loud, then press space to check.
2. Got the sound wrong? Press **Again**. Got it right? Press **Good**. Ignore the other two buttons.
3. Only the hiragana's sound counts. The example word and its meaning are there to help, not to be graded.
4. Come back every day until Anki says you're done. Missed days pile up.

### Updating

Import a newer release the same way. Your cards update and keep their review history, and your deck options stay as you set them.

The cards carry their own copy of the font [Noto Sans JP](https://fonts.google.com/noto/specimen/Noto+Sans+JP),
so they look the same everywhere. Install the full font from that link if you want it in the rest of Anki too.

## Building it yourself

You need Python 3.10 or newer and nothing else. In the repo folder, run:

```sh
python build.py        # or python3 build.py, depending on your system
```

It writes `Torjes-Hiragana-from-Zero.apkg`. The first run takes a little longer, because it sets up a virtual environment in `.venv/`
and installs the two libraries the build uses. Later runs reuse it.

`build.py` runs the other scripts in order. It remakes the bundled font if the cards' characters changed,
checks every card with `verify_cards.py`, and only then builds the deck. If a check fails, it stops and prints what's wrong.

## What's in the repo

| File | What it is |
|---|---|
| `cards.txt` | every card in teaching order, with its example word and recordings. The top of the file explains the format. |
| `build.py` | the one command to run. Sets up `.venv/`, then runs the scripts below. |
| `build_deck.py` | builds the `.apkg` from `cards.txt` |
| `verify_cards.py` | checks the words and recordings, see below |
| `cardlib.py` | code the scripts share: the `cards.txt` parser, the build-up rule and the labels |
| `make_font.py` | makes the cut-down font in `fonts/` from the full Noto Sans JP |
| `candidates.txt` | every word considered for each card, in the same format, for when you want to swap one |
| `fonts/` | that font, `_hfz-NotoSansJP.woff2`, and its licence, `OFL.txt` |
| `audio/` | the recordings the cards play |
| `audio/CREDITS.md` | the source, speaker and licence of every recording |
| `docs/` | the card pictures in this README, light and dark |

To change a word, edit `cards.txt` and run `python build.py`.
The build stops if a word uses a character that comes later in the deck, or if a recording named in `cards.txt` is missing.
If you swap a word, swap or remove its recording as well and update `audio/CREDITS.md`.
The build also stops if a recording has no credit line, or if nothing uses it.
To swap a card's word, `candidates.txt` lists the other words that were considered for it.
They all follow the build-up rule, and the bundled font already has their characters.
If a change needs a character that isn't in the font, `build.py` remakes it. The first time, that downloads the full font, 9.6 MB, into `.cache/`.

To check the words against a dictionary too, download a Yomitan-format JMdict zip, such as `JMdict_english.zip` from
[yomidevs/jmdict-yomitan](https://github.com/yomidevs/jmdict-yomitan/releases), and run
`.venv/bin/python verify_cards.py JMdict_english.zip`, or `.venv\Scripts\python verify_cards.py JMdict_english.zip` on Windows.
Run `python build.py` once first, so `.venv/` exists. It then also reports words JMdict doesn't have, and usual spellings it doesn't list.

### Releases

GitHub Actions builds the deck on every push. The `.apkg` is in the run's artifacts.
Pushing a tag publishes a release with the deck attached:

```sh
git tag v1.0
git push origin v1.0
```

## Credits and licences

- The code, meaning the `.py` files and the workflow, is under the [MIT licence](LICENSE).
- The card content, meaning `cards.txt` and the built deck, is under [CC BY-SA 4.0](LICENSE-CONTENT).
  The words and meanings were checked against
  [JMdict](https://www.edrdg.org/wiki/index.php/JMdict-EDICT_Dictionary_Project) by the
  [Electronic Dictionary Research and Development Group](https://www.edrdg.org/), used under
  [CC BY-SA 4.0](https://www.edrdg.org/edrdg/licence.html).
- Each recording in `audio/` keeps its own licence, listed file by file in [audio/CREDITS.md](audio/CREDITS.md).
  The word recordings come from Tofugu's
  [Japanese vocabulary pronunciation audio](https://github.com/tofugu/japanese-vocabulary-pronunciation-audio),
  licensed [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), and from native speakers who recorded for
  [Lingua Libre](https://lingualibre.org) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) or
  [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). All the character sounds are from Lingua Libre.
- The bundled font is a cut-down copy of [Noto Sans JP](https://fonts.google.com/noto/specimen/Noto+Sans+JP)
  by Google and Adobe, under the [SIL Open Font License 1.1](fonts/OFL.txt).
- The word-type terms are **Cure Dolly**'s. Transcripts of her lessons are at
  [kellenok.github.io/cure-script](https://kellenok.github.io/cure-script/).
- The deck is built with [genanki](https://github.com/kerrickstaley/genanki), and the font is cut down with
  [fontTools](https://github.com/fonttools/fonttools).
