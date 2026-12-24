"""Pack the explainer page: python3 web/build_explainer.py NODE_MODULES -> docs/explainer.html"""
import base64, sys
from pathlib import Path
R = Path(__file__).parent.parent; W = R / 'web'; N = Path(sys.argv[1]) if len(sys.argv) > 1 else R / 'node_modules'
b64 = lambda p: base64.b64encode(p.read_bytes()).decode()
txt = lambda p: p.read_text(encoding='utf8')
g = N / '@fontsource/gelasio/files'
page = txt(W / 'explainer.src.html')
for k, v in {'SCH': b64(next((N / '@fontsource/scheherazade-new/files').glob('*-arabic-400-normal.woff2'))),
    'G4': b64(g / 'gelasio-latin-400-normal.woff2'), 'G7': b64(g / 'gelasio-latin-700-normal.woff2'),
    'X4': b64(g / 'gelasio-latin-ext-400-normal.woff2'), 'X7': b64(g / 'gelasio-latin-ext-700-normal.woff2'),
    'LEX': txt(W / 'lex.txt'), 'TRANS': txt(W / 'translit.js').split('if(typeof module')[0],
    'SCORES': txt(R / 'data/scores.json'), 'CURVE': txt(R / 'data/training_curve.json')}.items():
    page = page.replace('@@' + k + '@@', v)
(R / 'docs/explainer.html').write_text(page, encoding='utf8'); print(round(len(page) / 1e6, 1), 'MB')
