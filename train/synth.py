"""STEP 2. Invent practice lines.

Take real Bosnian words, write them in Arebica, draw them with a font, then make them look
like old, blurry, uneven print. The machine gets thousands of lines with known answers.

    python3 synth.py OUT_FOLDER HOW_MANY FONT.ttf [FONT.ttf ...]
"""
import os, random, sys
from pathlib import Path
import numpy as np
from bidi.algorithm import get_display
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from letters import for_training, to_arebica

WORDS = (Path(__file__).parent.parent / 'web/lex.txt').read_text(encoding='utf8').split()


def make_text(rnd):
    # Common words come up more often: squaring a random number leans towards the top of the list.
    words = [WORDS[int(len(WORDS) * rnd.random() ** 2)] for _ in range(rnd.randint(1, 8))]
    silent = rnd.random() < .5
    text = ''
    for w in words:
        text += to_arebica(w, silent) + (rnd.choice('،.:؛') if rnd.random() < .15 else '') + ' '
    return text.strip()


def draw(text, font_path, rnd, noise):
    font = ImageFont.truetype(font_path, rnd.randint(34, 80), layout_engine=ImageFont.Layout.RAQM)
    l, t, r, b = font.getbbox(text, direction='rtl')
    im = Image.new('L', (r - l + 40, b - t + 24), 0)
    ImageDraw.Draw(im).text((20 - l, 12 - t), text, font=font, fill=255, direction='rtl')
    im = im.rotate(rnd.uniform(-.7, .7), Image.BICUBIC)                    # crooked scan
    if rnd.random() < .45:
        im = im.filter(ImageFilter.MaxFilter(3))                           # too much ink
    k = rnd.uniform(.4, 1); full = im.size
    im = im.resize((int(im.width * k), int(im.height * k)), 3).resize(full, 3)   # low resolution
    im = im.filter(ImageFilter.GaussianBlur(rnd.uniform(.2, 1.3)))         # out of focus
    ink = np.asarray(im) / 255.
    small = noise.integers(0, 255, (im.height // 6 + 2, im.width // 6 + 2), dtype=np.uint8)
    stains = np.asarray(Image.fromarray(small).resize(full, 3)) / 255. - .5
    ink = np.clip(ink * (1 + stains * noise.uniform(0, .5)), 0, 1)         # patchy ink
    paper = noise.uniform(170, 250)
    out = paper + stains * 20 + (noise.uniform(15, 85) - paper) * ink + noise.normal(0, noise.uniform(1, 7), ink.shape)
    return Image.fromarray(np.clip(out, 0, 255).astype('uint8'))


def save(folder, number, im, text):
    """Write the picture, the answer, and the .box file Tesseract trains from."""
    base = f'{folder}/{number:05d}'
    im.save(base + '.png')
    Path(base + '.gt.txt').write_text(text, encoding='utf8')
    visual = get_display(for_training(text), base_dir='R')                 # left-to-right drawing order
    Path(base + '.box').write_text(
        f'WordStr 0 0 {im.width} {im.height} 0 #{visual}\n\t 0 0 {im.width} {im.height} 0\n', encoding='utf8')


if __name__ == '__main__':
    folder, count, fonts = sys.argv[1], int(sys.argv[2]), sys.argv[3:]
    os.makedirs(folder, exist_ok=True)
    rnd, noise = random.Random(1), np.random.default_rng(1)
    for i in range(count):
        text = make_text(rnd)
        save(folder, i, draw(text, rnd.choice(fonts), rnd, noise), text)
    print(count, 'practice lines in', folder)
