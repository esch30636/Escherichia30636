from pathlib import Path
from PIL import Image,ImageChops
import json
r=Path(__file__).resolve().parent
a=Image.open(r/'switch_before_render'/'page-1.png').convert('RGB')
b=Image.open(r/'switch_after_render'/'page-1.png').convert('RGB')
v=a.size==b.size and ImageChops.difference(a,b).getbbox() is None
(r/'switch_after_render'/'cover-comparison.json').write_text(json.dumps({'cover_pixel_identical':v,'image_size':a.size},indent=2),encoding='utf-8')
print('cover_pixel_identical',v,flush=True)
assert v
