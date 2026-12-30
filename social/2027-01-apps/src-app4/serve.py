import threading,functools,http.server
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
def serve(d,port):
    s=http.server.ThreadingHTTPServer(('127.0.0.1',port),functools.partial(H,directory=d))
    threading.Thread(target=s.serve_forever,daemon=True).start()
def block(ctx):
    # no backend / database / analytics calls from any screenshot session
    import re
    def h(route):
        u=route.request.url
        if 'supabase' in u or '/api/' in u or 'functions/v1' in u or route.request.method not in ('GET','HEAD'): route.abort()
        else: route.continue_()
    ctx.route('**/*',h)

def fonts(ctx):
    import os
    base=os.path.dirname(os.path.abspath(__file__))+'/fonts/'
    ctx.route(re_('fonts.googleapis.com'),lambda r:r.fulfill(status=200,content_type='text/css',body=open(base+'all.css').read()))
    def g(r):
        d,f=r.request.url.split('?')[0].split('/')[-2:]
        r.fulfill(status=200,content_type='font/woff2',headers={'Access-Control-Allow-Origin':'*'},path=f'{base}{d}/package/files/{f}')
    ctx.route(re_('fonts.gstatic.com'),g)
def re_(s):
    import re
    return re.compile(re.escape(s))
