"""Subset the site's fonts to just the glyphs an SVG uses and embed them, so GitHub (which shows SVGs
as images, with no outside requests) still draws them in Shippori Mincho / Yuji Syuku / Zen Old Mincho."""
import base64, io, os
from fontTools import subset
from fontTools.ttLib import TTFont
D = os.path.join(os.path.dirname(__file__), 'fonts')
FILES = {'Mono': 'JetBrainsMono.ttf', 'Mincho': 'ShipporiMinchoB1-ExtraBold.ttf', 'Brush': 'YujiSyuku-Regular.ttf', 'Body': 'ZenOldMincho-Regular.ttf', 'Label': 'ZenKakuGothicAntique-Regular.ttf'}
_cache = {}
def face(fam, text):
    text = ''.join(sorted(set(text + ' ')))
    key = (fam, text)
    if key in _cache: return _cache[key]
    f = TTFont(os.path.join(D, FILES[fam]))
    opt = subset.Options(); opt.flavor = 'woff2'; opt.layout_features = ['*']; opt.name_IDs = []; opt.notdef_outline = True
    s = subset.Subsetter(opt); s.populate(text=text); s.subset(f)
    b = io.BytesIO(); f.flavor = 'woff2'; f.save(b)
    css = f"@font-face{{font-family:'{fam}';src:url(data:font/woff2;base64,{base64.b64encode(b.getvalue()).decode()}) format('woff2')}}"
    _cache[key] = css; return css
def fonts(**texts):
    """fonts(Mincho='Isaac Almeida', Brush='作品') -> <style> with embedded subsets"""
    return '<style>' + ''.join(face(k, v) for k, v in texts.items() if v) + '</style>'
