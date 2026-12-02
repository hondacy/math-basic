import sys, importlib
from PIL import Image, ImageDraw
mod = sys.argv[1]
sys.argv = [mod, 'none']
m = importlib.import_module(mod)
import lib
for nm, dur, fn, ev in lib.scenes:
    for i in range(int(dur * 30)):
        img = Image.new('RGB', (1280, 720)); d = ImageDraw.Draw(img, 'RGBA'); fn(d, i / 30)
print(mod, 'dry ok')
