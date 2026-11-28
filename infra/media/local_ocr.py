"""Offline Korean OCR for future Hermes operation without an OpenAI account."""
import json
import os
import subprocess
import time
from pathlib import Path

ROOT = Path('/contest-data/media')

def main():
    destination = ROOT / 'ocr'
    destination.mkdir(parents=True, exist_ok=True)
    while True:
        for source in sorted((ROOT / 'ocr-input').glob('*.jpg')):
            target = destination / (source.stem + '.json')
            if target.exists():
                continue
            try:
                result = subprocess.run(['tesseract', str(source), 'stdout', '-l', 'kor+eng'],
                                        capture_output=True, text=True, timeout=90, check=True,
                                        env=dict(os.environ, OMP_THREAD_LIMIT='1'))
                if not result.stdout.strip():
                    continue
                doc = {'sha256': source.stem, 'text': result.stdout, 'model': 'tesseract-kor-eng',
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
