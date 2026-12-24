"""STEP 1. The alphabet: Latin Bosnian <-> reformed Arebica.

Every Bosnian sound has one Arebica letter, so turning Latin text into Arebica is a lookup.
We use this direction to invent practice lines. web/translit.js does the reverse for readers.
"""
import re

LATIN_TO_AREBICA = {
    'a':'ا','b':'ب','c':'ڄ','č':'چ','ć':'\u088a','d':'د','dž':'ج','đ':'ݗ','e':'ە','f':'ف','g':'غ',
    'h':'ه','i':'ي','j':'ي','k':'ق','l':'ل','lj':'ڵ','m':'م','n':'ن','nj':'\u0889','o':'ۉ','p':'پ',
    'r':'ر','s':'س','š':'ش','t':'ت','u':'ۆ','v':'و','z':'ز','ž':'ژ'}
# x is our private sign for the second h (ح), which the printers also used.

# Three letters are missing from the base model's alphabet. While training, we swap in three
# letters it already knows but Bosnian never uses, and swap them back after reading.
STAND_IN = {'\u088a':'ڃ', 'ݗ':'ڇ', '\u0889':'ڼ'}          # ć, đ, nj
SWAP_BACK = {v: k for k, v in STAND_IN.items()}


def to_arebica(word, silent_alif=True):
    """One Latin word -> Arebica. silent_alif: Tarik writes an unread alif before a first o or u."""
    out, i = '', 0
    while i < len(word):
        pair, ch, first = word[i:i+2], word[i], i == 0
        if pair in ('lj', 'nj', 'dž'):
            out += LATIN_TO_AREBICA[pair]; i += 2; continue
        if   ch == 'i' and first:                out += 'اي' if len(word) > 1 else 'اى'
        elif ch in 'ij' and i == len(word) - 1:  out += 'ى'
        elif ch in 'uo' and first and silent_alif: out += 'ا' + LATIN_TO_AREBICA[ch]
        elif ch == 'a' and first:                out += 'آ'
        elif ch == 'e' and first:                out += 'ئە'
        elif ch == 'x':                          out += 'ح'
        else:                                    out += LATIN_TO_AREBICA.get(ch, ch)
        i += 1
    return out


def line_to_arebica(line, silent_alif=True):
    """A typed line -> Arebica. Words in {braces} are Arabic spellings and pass through as they are."""
    out = ''
    for part in re.findall(r'\{[^}]*\}|[a-zčćđšž]+|[^a-zčćđšž{}]+', line):
        out += part[1:-1] if part[0] == '{' else to_arebica(part, silent_alif) if part[0] in 'abcčćdđefghijklmnopqrsštuvwxyzž' else part
    return out


def for_training(text):
    return ''.join(STAND_IN.get(c, c) for c in text.replace('،', ','))


def after_reading(text):
    return ''.join(SWAP_BACK.get(c, c) for c in text)
