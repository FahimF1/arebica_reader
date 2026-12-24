# Arebica reader

https://fahimf1.github.io/arebica_reader/explainer.html

Reads a photo of printed **Arebica** (Bosnian in Arabic letters, reformed spelling, Sarajevo, about 1907 to 1914) and writes it in Latin letters. It runs in the browser and needs no internet once the page is open.

- `docs/index.html`: the reader
- `docs/explainer.html`: an animated explanation, with charts and the code explained

**Status: early test build. No expert has checked the test answers yet.** Please don't quote a reading without checking it.

## Ukratko

Ovaj alat čita fotografiju štampane **arebice** (reformirani pravopis, Sarajevo, oko 1907–1914) i ispisuje tekst latinicom. Radi u pregledniku. Kad se stranica jednom otvori, internet više nije potreban. Ovo je rana probna verzija i stručnjak još nije provjerio rezultate. Ako čitate arebicu, prijavite greške kroz *Issues*.

## Results

91 lines kept out of training, from *Tarik* and *Jenji Misbah*:

| Model | Plain Bosnian: letters wrong | Plain Bosnian: words wrong | Arabic names and terms: words wrong | Everything: letters wrong |
|---|---|---|---|---|
| General Arabic Tesseract | 30.3% | 78.8% | 76.1% | 29.8% |
| Invented lines only | 10.0% | 38.7% | 71.6% | 11.8% |
| + 196 real lines | 3.1% | 12.7% | 62.7% | 5.2% |
| **+ 440 more real lines (this model)** | **1.2%** | **6.0%** | **37.3%** | **2.2%** |

Read these with care:

- An AI (Claude) typed the reference text. No expert has checked it yet.
- 54 of the 91 lines come from an issue whose other pages were used for training. Before any of that issue was used, the model got 3.5% of its plain Bosnian letters wrong. Now it gets 0.8% wrong.
- A separate 8-line book cover gives 4.3% letters wrong and 26% words wrong.
- One development column was used to pick settings and isn't counted above.
- **Unseen journal:** on 144 lines of *Misbah* (October and November 1913), read before any training on it, the model got 2.3% of plain Bosnian letters and 11.3% of plain Bosnian words wrong (2.6% and 12.3% with Arabic words). This is the fairest test so far. The answers were drafted from the model's own reading and then corrected against the pictures, which may flatter it. The model had seen 29 lines of the later *Jenji Misbah*.
- One round of training on 96 of those lines did not lower the error on the other 48, so the model was not changed.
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

## Page scans

The scans are **not** included, because they belong to libraries. `data/` holds only typed text and the position of each column.

## Help wanted

If you read Arebica, please open an issue with the line and your correction.
