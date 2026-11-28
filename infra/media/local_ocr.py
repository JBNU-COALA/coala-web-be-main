"""Offline Korean OCR for future Hermes operation without an OpenAI account."""
import json
import os
import subprocess
import tempfile
import time
from pathlib import Path

ROOT = Path('/contest-data/media')

def transcribe(source):
    """Decode and recognize bounded panels, including very tall scanned posters."""
    def dimension(name):
        return int(subprocess.run(['vipsheader', '-f', name, str(source)],
                                 capture_output=True, text=True, timeout=15, check=True).stdout)
    width, height = dimension('width'), dimension('height')
    if not 0 < width <= 8000 or not 0 < height <= 30000 or width * height > 80_000_000:
        raise ValueError('Offline OCR image exceeds normalized image limits')
    # Bound both pixels and height so wide images also fit the 192 MB worker.
    panel_height = min(2000, max(250, 2_000_000 // width))
    texts = []
    with tempfile.TemporaryDirectory(prefix='coala-ocr-') as directory:
        top = 0
        while top < height:
            panel = Path(directory) / 'panel.png'
            rows = min(panel_height, height - top)
            subprocess.run(['vips', '--vips-cache-max-memory=16000000', '--vips-cache-max=0',
                            'crop', str(source), str(panel), '0', str(top), str(width), str(rows)],
                           capture_output=True, timeout=45, check=True)
            result = subprocess.run(['tesseract', str(panel), 'stdout', '-l', 'kor+eng'],
                                    capture_output=True, text=True, timeout=90, check=True,
                                    env=dict(os.environ, OMP_THREAD_LIMIT='1'))
            texts.append(result.stdout.strip())
            panel.unlink(missing_ok=True)
            if top + rows == height:
                break
            top += panel_height - 120
    return '\n\n'.join(texts), len(texts)

def main():
    destination = ROOT / 'ocr'
    destination.mkdir(parents=True, exist_ok=True)
    while True:
        for source in sorted((ROOT / 'ocr-input').glob('*.jpg')):
            target = destination / (source.stem + '.json')
            if target.exists():
                continue
            try:
                text, panels = transcribe(source)
                if not text.strip():
                    continue
                doc = {'sha256': source.stem, 'text': text, 'model': 'tesseract-kor-eng',
                       'recipeVersion': 2, 'imagePanels': panels,
                       'capturedAt': time.time(), 'notice': 'Offline OCR; unreadable text may require checking the source image.'}
                temporary = target.with_suffix('.local.tmp')
                temporary.write_text(json.dumps(doc, ensure_ascii=False)); temporary.chmod(0o644)
                # Publish only if no higher-quality campaign OCR appeared in the meantime.
                try:os.link(temporary, target)
                except FileExistsError:pass
                temporary.unlink(missing_ok=True)
            except Exception as error:
                print(json.dumps({'ocr':source.stem,'error':type(error).__name__}), flush=True)
        time.sleep(60)

if __name__ == '__main__':main()
