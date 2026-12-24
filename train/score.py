"""STEP 6. Mark the exam on lines the model never trained on.

    python3 score.py TEST_FOLDER MODEL.traineddata

TEST_FOLDER holds 00.png + 00.gt.txt, and so on. Words listed in 00.arabic.txt (one per line)
are counted separately, so Arabic names never hide in, or drag down, the plain Bosnian score.
Both scores are always printed.
"""
import re, subprocess, sys
from pathlib import Path
from rapidfuzz.distance import Levenshtein
from letters import after_reading


def tidy(s):
    s = re.sub('[«»"()\\[\\]—_|\u200b-\u200f\u202a-\u202e\u0640\u064b-\u0652-]', '', after_reading(s))
    for a, b in ('،,', 'ہە', 'ھە', 'هە', 'ةە', 'یي', 'کك'):
        s = s.replace(a, b)
    return ' '.join(s.split())


def read(png, model):
    model = Path(model)
    return subprocess.run(['tesseract', str(png), '-', '--tessdata-dir', str(model.parent), '-l', model.stem, '--psm', '13'],
                          capture_output=True, text=True).stdout


def score(folder, model):
    n = {k: [0, 0, 0, 0] for k in ('plain', 'arabic')}        # letters, wrong letters, words, wrong words
    for png in sorted(Path(folder).glob('*.png')):
        right, got = tidy(png.with_suffix('.gt.txt').read_text(encoding='utf8')), tidy(read(png, model))
        extra = png.with_suffix('.arabic.txt')
        arabic = {tidy(w) for w in extra.read_text(encoding='utf8').split()} if extra.exists() else set()
        kinds, owner = [], []
        for i, w in enumerate(right.split(' ')):
            kinds.append('arabic' if w.strip('.,:;؛!؟?') in arabic else 'plain')
            owner += [i] * (len(w) + 1)
        owner.pop()
        bad = set()
        for op, i, j in Levenshtein.editops(right, got):      # the fewest edits that fix the reading
            w = owner[min(i, len(owner) - 1)]
            n[kinds[w]][1] += 1; bad.add(w)
        for w in owner: n[kinds[w]][0] += 1
        for i, k in enumerate(kinds): n[k][2] += 1; n[k][3] += i in bad
    return n


if __name__ == '__main__':
    n = score(*sys.argv[1:3])
    n['all'] = [a + b for a, b in zip(n['plain'], n['arabic'])]
    for k, (l, le, w, we) in n.items():
        if l: print(f'{k:7} letters wrong {100*le/l:5.1f}%   words wrong {100*we/w:5.1f}%   ({w} words)')
