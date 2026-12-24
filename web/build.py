"""STEP 7. Pack everything into one web page that needs no internet.

    npm install tesseract.js@7.0.0 tesseract.js-core@7.0.0 @fontsource/scheherazade-new
    python3 web/build.py            # writes docs/index.html
"""
import base64, sys
from pathlib import Path
R = Path(__file__).parent.parent; W = R / 'web'; N = Path(sys.argv[1]) if len(sys.argv) > 1 else R / 'node_modules'
b64 = lambda p: base64.b64encode(p.read_bytes()).decode()
txt = lambda p: p.read_text(encoding='utf8')
core = txt(N / 'tesseract.js-core/tesseract-core-simd-lstm.wasm.js')
worker = core + ';\nself.TesseractCore=self.TesseractCore||TesseractCore;\n' + txt(N / 'tesseract.js/dist/worker.min.js')
page = txt(W / 'shell.html')
for name, value in {
    'FONT': b64(next((N / '@fontsource/scheherazade-new/files').glob('*-arabic-400-normal.woff2'))),
    'LEX': txt(W / 'lex.txt'), 'MODEL': b64(R / 'model/arebica.traineddata'),
    'WORKER': base64.b64encode(worker.encode()).decode(),
    'TESS': txt(N / 'tesseract.js/dist/tesseract.min.js').replace('</script', '<\\/script').replace('//# sourceMappingURL=tesseract.min.js.map', ''),
    'TRANS': txt(W / 'translit.js').split('if(typeof module')[0], 'DEMO': b64(W / 'sample.jpg')}.items():
    page = page.replace('@@' + name + '@@', value)
(R / 'docs/index.html').write_text(page, encoding='utf8')
print('docs/index.html', round(len(page) / 1e6, 1), 'MB')
