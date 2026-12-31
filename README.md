# Arebica reader

**[Try the reader](https://fahimf1.github.io/arebica_reader/)** · **[See how it works](https://fahimf1.github.io/arebica_reader/explainer.html)**

Made by **Fahim Karim**, with assistance from Claude AI on the code and the typed text.

Reads a photo of printed **Arebica** (Bosnian in Arabic letters, reformed spelling, Sarajevo, about 1907 to 1914) and writes it in Latin letters. It runs in the browser and needs no internet once the page is open.

- `docs/index.html`: the reader
- `docs/explainer.html`: an animated explanation, with charts and the code explained

**Status: early test build.** Fatima Tinjak, senior librarian at the Gazi Husrev-beg Library, has reviewed 147 of the test answers. Please don't quote a reading without checking it.

## Source of the journals

The *Tarik*, *Misbah*, *Jenji Misbah* and *Muallim* pages come from the digital collection of the **Gazi Husrev-beg Library in Sarajevo** (Gazi Husrev-begova biblioteka u Sarajevu), [digital.ghb.ba](https://digital.ghb.ba/ghb/fulltextSearchPage.xhtml). To see the original pages, look under **Serijske publikacije** (serial publications), for example *Misbah → Misbah_1913-1914*. *Muallim* is under **Glasila Islamske zajednice**. This is an independent research project, with thanks to the library.

## Expert review

Until December 2026, nobody who reads Arebica had checked the answers this tool is tested against, so its accuracy scores could not be trusted. **Fatima Tinjak**, senior librarian in the Department of Special Collections at the Gazi Husrev-beg Library in Sarajevo, then went through all 147 test lines and sent back her corrections. She changed one: the journal had printed *što* without the mark that makes the letter an *o*, so it had been copied as *štv*. The reader now writes *što* for that word. The typed line in `data/` keeps the letters as the journal printed them, because that is what the picture shows.

Her review means the scores below rest on checked answers. She reviewed the typed answers, not the tool's own readings. Many thanks to her for her time and care.

## What comes next

1. **Try other publications.** Test the tool on journals, books and documents from other printers.
2. **Work with libraries.** Help them make these pages searchable and easier to read.

The aim is to use technology and AI to make society a better place, starting with pages that few people can still read.

## Thank you

**Thank you, Ms. Fatima Tinjak.** She is a senior librarian at the Gazi Husrev-beg Library in Sarajevo. She gave her time to review 147 test lines, and she showed where to find *Muallim*, which became the tool's newest test.

Hvala Vam, gospođo Tinjak.

## Ukratko

Ovaj alat čita fotografiju štampane **arebice** (reformirani pravopis, Sarajevo, oko 1907–1914) i ispisuje tekst latinicom. Radi u pregledniku. Kad se stranica jednom otvori, internet više nije potreban. Ovo je rana probna verzija. Fatima Tinjak, viša bibliotekarka Gazi Husrev-begove biblioteke, pregledala je 147 redova teksta s kojim se alat poredi. Stranice časopisa *Tarik*, *Misbah*, *Jenji Misbah* i *Muallim* potječu iz digitalne zbirke Gazi Husrev-begove biblioteke u Sarajevu. Ako čitate arebicu, prijavite greške kroz *Issues*.

## Results

91 lines kept out of training, from *Tarik* and *Jenji Misbah*:

| Model | Plain Bosnian: letters wrong | Plain Bosnian: words wrong | Arabic names and terms: words wrong | Everything: letters wrong |
|---|---|---|---|---|
| General Arabic Tesseract | 30.3% | 78.8% | 76.1% | 29.8% |
| Invented lines only | 10.0% | 38.7% | 71.6% | 11.8% |
| + 196 real lines | 3.1% | 12.7% | 62.7% | 5.2% |
| **+ 440 more real lines (this model)** | **1.2%** | **6.0%** | **37.3%** | **2.2%** |

Read these with care:

- The 147 reviewed lines are these 91, the 8-line book cover, and 48 *Misbah* lines.
- On the 139 journal lines she reviewed, the tool gets 2.2% of letters and 10.7% of words wrong. For plain Bosnian alone it is 1.6% and 8.4%.
- The text used for training, and the other 96 *Misbah* lines, have not been reviewed.
- 54 of the 91 lines come from an issue whose other pages were used for training. Before any of that issue was used, the model got 3.5% of its plain Bosnian letters wrong. Now it gets 0.8% wrong.
- A separate 8-line book cover gives 4.3% letters wrong and 26% words wrong.
- One development column was used to pick settings and isn't counted above.
- **Unseen journal:** on 144 lines of *Misbah* (October and November 1913), read before any training on it, the model got 2.3% of plain Bosnian letters and 11.3% of plain Bosnian words wrong (2.6% and 12.3% with Arabic words). This is the fairest test so far. The answers were drafted from the model's own reading and then corrected against the pictures, which may flatter it. The model had seen 29 lines of the later *Jenji Misbah*.
- One round of training on 96 of those lines did not lower the error on the other 48, so the model was not changed.
- **Second unseen journal:** on 232 lines of *Muallim* (1910, 1911 and 1912), read before any training on it, the model got 1.8% of plain Bosnian letters and 8.7% of plain Bosnian words wrong (1.9% and 9.4% with Arabic words). Arabic names and terms alone: 27.7% of 47 words wrong. General Arabic Tesseract got 78.5% of all words wrong on the same lines. The answers were drafted the same way as for *Misbah* and have not been reviewed.
- One round of training on 151 *Muallim* lines made no clear difference on the other 81, so the model was not changed.
- Other printers, handwriting and the older spelling are untested.

## The code

| File | Job |
|---|---|
| `train/letters.py` | Latin to Arebica letter table |
| `train/synth.py` | Draws invented practice lines |
| `train/lines.py` | Finds the lines on a page |
| `train/real.py` | Cuts real lines and pairs them with typed text |
| `train/train.sh` | Teaches the model with Tesseract's trainer |
| `train/score.py` | Marks the test, plain Bosnian and Arabic words apart |
| `web/translit.js` | Arebica to Latin, with a word list |
| `web/build.py`, `web/build_explainer.py` | Pack each page into one file |

This is a tidied version of the scripts that trained the model. The steps are the same, but a rerun won't give an identical model.

## Run it

```bash
pip install -r requirements.txt
python3 train/synth.py practice 5000 SomeArabicFont.ttf
python3 train/lines.py column.png lines/
python3 train/real.py pages/ real/
bash train/train.sh practice Arabic.traineddata 6000 new.traineddata
python3 train/score.py exam/ model/arebica.traineddata

npm install tesseract.js@7.0.0 tesseract.js-core@7.0.0 @fontsource/scheherazade-new @fontsource/gelasio
python3 web/build.py && python3 web/build_explainer.py
```

`Arabic.traineddata` is `script/Arabic` from [tessdata_best](https://github.com/tesseract-ocr/tessdata_best).

## Data

`data/` holds typed text from the journals and the position of each column. The original pages are on the library's site: [digital.ghb.ba](https://digital.ghb.ba/ghb/fulltextSearchPage.xhtml).

The journal text is shared for research, in line with the library's terms. Please name the Gazi Husrev-beg Library as the source.

## License and credit

- **Code:** MIT. Keep the copyright notice in every copy.
- **Model** (`model/arebica.traineddata`): [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/). Free for non-commercial use, with credit. Details are in [`model/LICENSE.md`](model/LICENSE.md).
- **Commercial use of the model or of the reader page:** needs a separate license from Fahim Karim. Please [ask first](https://github.com/FahimF1/arebica_reader/issues).
- **Other people's work** keeps its own license. See [`THIRD_PARTY.md`](THIRD_PARTY.md).

If you publish something you read with this tool, please credit it:

> Read with the Arebica reader by Fahim Karim, github.com/FahimF1/arebica_reader

## Help wanted

If you read Arebica, please open an issue with the line and your correction.
