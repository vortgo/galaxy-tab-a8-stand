"""Rebuild B11 from the B10 source solids. No printer connection or slicer."""
import argparse
from pathlib import Path
import subprocess
import sys

root = Path(__file__).resolve().parents[1]
folder = root / 'B11'
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--browser', metavar='PYTHON', help='Python with Playwright and Chromium')
args = parser.parse_args()
for name, report in [('geometry', None), ('fit', 'fit.txt'), ('release', 'release.txt'),
                     ('publish', None), ('verify_ui', 'ui.txt'), ('package', None)]:
    if name == 'verify_ui' and not args.browser:
        continue
    python = args.browser if name == 'verify_ui' else sys.executable
    print('Building', name, flush=True)
    result = subprocess.run([python, '-u', name + '.py'], cwd=folder, text=True,
                            stdout=subprocess.PIPE if report else None)
    if report:
        print(result.stdout, end='')
    result.check_returncode()
    if report:
        (folder / 'checks' / report).write_text(result.stdout)
