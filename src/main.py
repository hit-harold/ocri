import collections
import sys
import os
import time
import subprocess

from draw import Rect  # for `eval` call
from scan import capture_screen_region, perform_ocr


counter = collections.Counter()


def maybe_print(text: str, padding: int = 1):
    os.system('clear')
    print(text)


if sys.argv[1:]:
    kwargs = dict(zip('xywh', map(int, sys.argv[1].split(','))))
    rect = Rect(**kwargs)
else:
    string = subprocess.check_output(['uv', 'run', 'src/draw.py'], encoding='utf-8')
    rect = eval(string)

print(rect)
old_text = None
while True:
    image = capture_screen_region(**rect.model_dump())
    text = perform_ocr(image)
    maybe_print(text)
    time.sleep(0.1)
