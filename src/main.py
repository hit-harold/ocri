import functools
import time
import subprocess

from draw import Rect  # for `eval` call
from scan import capture_screen_region, perform_ocr


@functools.lru_cache(maxsize=10)
def maybe_print(text: str, padding: int = 1):
    lines = text.splitlines()
    width = max([len(line) for line in lines], default=0) + padding * 2
    top = f'┌{"─" * width}┐'
    bottom = f'└{"─" * width}┘'

    print(top)
    for line in lines:
        padded = line.ljust(width - padding)
        print(f'│{" " * padding}{padded}│')
    print(bottom)


string = subprocess.check_output(['uv', 'run', 'src/draw.py'], encoding='utf-8')
rect = eval(string)
old_text = None
while True:
    image = capture_screen_region(**rect.model_dump())
    text = perform_ocr(image)
    maybe_print(text)
    time.sleep(0.1)
