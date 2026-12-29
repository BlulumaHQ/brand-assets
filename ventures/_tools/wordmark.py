#!/usr/bin/env python3
"""wordmark.py FONT "Text" [--track -10]  -> JSON {d, width, cap, x} : text as one SVG path, baseline at y=0.
Put the result in <path d="..." transform="translate(x y)">. Edit 1-2 letters afterwards, never ship plain type."""
import sys, json, argparse
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
a=argparse.ArgumentParser(); a.add_argument('font'); a.add_argument('text'); a.add_argument('--track',type=float,default=0); a.add_argument('--size',type=float,default=100)
a=a.parse_args(); f=TTFont(a.font); gs=f.getGlyphSet(); cm=f.getBestCmap(); s=a.size/f['head'].unitsPerEm
kern={}
x=0; out=[]
for ch in a.text:
    if ord(ch) not in cm: sys.exit(f'glyph missing: {ch}')
    g=cm[ord(ch)]; p=SVGPathPen(gs,ntos=lambda v:f'{v:.2f}'.rstrip('0').rstrip('.')); gs[g].draw(TransformPen(p,(s,0,0,-s,x,0))); out.append(p.getCommands()); x+=gs[g].width*s+a.track*a.size/1000
o=f['OS/2']; print(json.dumps({'letters':out,'d':' '.join(out),'width':round(x,2),'cap':round(getattr(o,'sCapHeight',0)*s,2),'xheight':round(getattr(o,'sxHeight',0)*s,2)}))
