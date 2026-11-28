import subprocess
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import local_ocr


class LocalOcrTests(unittest.TestCase):
    @unittest.skipUnless(shutil.which('vips') and shutil.which('tesseract'), 'Requires local OCR image')
    def test_real_native_commands_accept_a_tall_image(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / 'poster.jpg'
            subprocess.run(['vips', 'black', str(source), '600', '4500'], check=True, capture_output=True)
            text, panels = local_ocr.transcribe(source)
            self.assertGreater(panels, 1)
            self.assertIsInstance(text, str)

    def test_tall_poster_is_read_to_bottom_with_bounded_overlapping_panels(self):
        calls = []

        def run(command, **kwargs):
            calls.append(command)
            if command[0] == 'vipsheader':
                value = '2400' if command[2] == 'width' else '30000'
            elif command[0] == 'tesseract':
                self.assertNotEqual('/poster.jpg', command[1])
                value = '읽은 본문'
            else:
                value = ''
            return subprocess.CompletedProcess(command, 0, value, '')

        with patch.object(local_ocr.subprocess, 'run', side_effect=run):
            text, panels = local_ocr.transcribe(Path('/poster.jpg'))
        crops = [c for c in calls if c[0] == 'vips']
        self.assertEqual(len(crops), panels)
        self.assertIn('읽은 본문', text)
        bottom = 0
        for crop in crops:
            left, top, width, height = map(int, crop[-4:])
            self.assertLessEqual(width * height, 2_000_000)
            self.assertLessEqual(top, bottom)
            self.assertGreater(top + height, bottom)
            bottom = top + height
        self.assertEqual(30000, bottom)

    def test_unbounded_input_is_rejected_before_decode(self):
        with patch.object(local_ocr.subprocess, 'run', return_value=subprocess.CompletedProcess([], 0, '100000')) as run:
            with self.assertRaises(ValueError):
                local_ocr.transcribe(Path('/poster.jpg'))
            self.assertEqual(2, run.call_count)


if __name__ == '__main__':
    unittest.main()
