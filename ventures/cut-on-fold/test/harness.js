const fs=require('fs');
const src=fs.readFileSync(__dirname+'/../app.html','utf8').split('/* ENGINE-START */')[1].split('/* ENGINE-END */')[0];
const E=new Function(src+';return {cleanUrl,classify,parsePaste,evaluate,pdfUri}')();
const inp=JSON.parse(fs.readFileSync(0,'utf8'));
process.stdout.write(JSON.stringify({
 urls:inp.urls.map(r=>{const u=E.cleanUrl(r);return [u,E.classify(u),E.cleanUrl(u)];}),
 pastes:inp.pastes.map(E.parsePaste),
 states:inp.states.map(s=>E.evaluate(s))}));
