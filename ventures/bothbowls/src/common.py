import re,pathlib
D=pathlib.Path(__file__).resolve().parent.parent
def svg(n,style='',cls=''):
    s=(D/n).read_text(); s=re.sub(r'<\?xml.*?\?>','',s).strip()
    return s.replace('<svg ',f'<svg aria-hidden="true" class="{cls}" style="display:block;{style}" ',1)
O,T,G,K,P='#F2542D','#1F7A8C','#E9E4DC','#1D1A1B','#FBF8F3'
FF=''.join(f"@font-face{{font-family:{f};font-weight:{w};src:url(fonts/{n}-{w}.woff2)}}" for f,n,w in(('BO','bowlby-one',400),('HL','hedvig-letters-serif',400),('KA','karla',400),('KA','karla',700)))
def page(w,h,body,bg=G,extra=''):
    return f'''<!doctype html><html lang="en"><meta charset="utf-8"><title>Bothbowls</title><style>{FF}*{{box-sizing:border-box;margin:0}}body{{position:relative;overflow:hidden;width:{w}px;height:{h}px;background:{bg};color:{K};font:400 34px/1.35 KA,sans-serif}}.a{{position:absolute}}.b{{font-family:BO,sans-serif;font-weight:400;line-height:1;letter-spacing:-.015em}}.s{{font-family:HL,serif;line-height:1.25}}img{{display:block}}{extra}</style><body>{body}</body></html>'''
