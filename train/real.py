"""STEP 4. Real printed lines, each shown several times with small changes.

    python3 real.py PAGES_FOLDER OUT_FOLDER

PAGES_FOLDER holds your own scans, named as in data/boxes.json. They are not in this repository.
Columns marked "test" are never used here.
"""
import json, os, random, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter
from letters import line_to_arebica
from lines import find_lines, trim
from synth import save

DATA = Path(__file__).parent.parent / 'data'


def vary(im, top, bottom, step, rnd, noise):
    j = int(step * .09)
    c = im.crop((0, max(0, top + rnd.randint(-j, j)), im.width, min(im.height, bottom + rnd.randint(-j, j))))
    c = c.rotate(rnd.uniform(-.6, .6), 3, fillcolor=int(np.percentile(np.asarray(c), 80)))
    h = rnd.randint(56, 84)
    c = c.resize((max(8, int(c.width * rnd.uniform(.93, 1.07) * h / c.height)), h), 3)
    x = np.asarray(c, float)
    x = (x - x.mean()) * rnd.uniform(.75, 1.35) + x.mean() + rnd.uniform(-25, 25) + noise.normal(0, rnd.uniform(0, 5), x.shape)
    c = Image.fromarray(np.clip(x, 0, 255).astype('uint8'))
    if rnd.random() < .4: c = c.filter(ImageFilter.GaussianBlur(rnd.uniform(.2, .9)))
    return trim(c, rnd.randint(4, 26)) if rnd.random() < .75 else c


if __name__ == '__main__':
    pages, folder = sys.argv[1:3]
    os.makedirs(folder, exist_ok=True)
    rnd, noise, n = random.Random(3), np.random.default_rng(5), 0
    text = json.loads((DATA / 'transcriptions.json').read_text(encoding='utf8'))
    for name, col in json.loads((DATA / 'boxes.json').read_text(encoding='utf8')).items():
        page = Path(pages) / (col['page'] + '.png')
        if col['use'] != 'train' or not page.exists():
            continue
        im = Image.open(page).convert('L'); k = im.width / 1596
        im = im.crop([int(v * k) for v in col['box']])
        step, found = find_lines(im)
        typed = text[name]
        if len(found) != len(typed):
            print('skipped', name, len(found), 'lines found,', len(typed), 'typed'); continue
        for (a, b), t in zip(found, typed):
            if t == '#':                          # a line we could not read
                continue
            for _ in range(20 if len(t) < 16 else 11):
                save(folder, n, vary(im, a, b, step, rnd, noise), line_to_arebica(t, col['silent_alif'])); n += 1
    print(n, 'pictures')
