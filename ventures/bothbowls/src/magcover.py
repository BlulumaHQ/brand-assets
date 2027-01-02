from common import *
# the magazine cover used on the brand wall (1000x1440)
b=f'''<div class="a" style="left:0;top:0;width:500px;height:1440px;background:{O}"></div><div class="a" style="left:500px;top:0;width:500px;height:1440px;background:{T}"></div>
<div class="a" style="left:60px;top:60px;width:880px">{svg('logo-white.svg','width:100%')}</div>
<div class="a" style="left:500px;top:150px;width:500px;height:1290px;overflow:hidden"><img class="a" src="biscuit.webp" style="width:880px;left:-190px;top:20px"></div>
<div class="a" style="left:0;top:150px;width:500px;height:1290px;overflow:hidden"><img class="a" src="moose.webp" style="width:880px;left:-215px;top:30px"></div>
<div class="a" style="left:0;top:1000px;width:1000px;height:440px;background:{G}"></div>
<div class="a b" style="left:60px;top:1048px;font-size:96px;width:900px">did you<br>already give<br>her the pill?</div>'''
(D/'src/magcover.html').write_text(page(1000,1440,b).replace('fonts/','../fonts/').replace('src="','src="../'))
