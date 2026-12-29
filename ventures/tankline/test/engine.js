// Runs the logic block cut out of app.html over cases from stdin.
const fs=require('fs'),path=require('path');
const html=fs.readFileSync(path.join(__dirname,'..','app.html'),'utf8');
const src=html.split('/*LOGIC-START*/')[1].split('/*LOGIC-END*/')[0];
const L=new Function(src+'\nreturn {view,parse,base,fmt,tenths,addDays};')();
const cases=JSON.parse(fs.readFileSync(0,'utf8'));
process.stdout.write(JSON.stringify(cases.map(c=>{const V=L.view(c.data,c.date,c.today);
 const rows={};for(const k in V.rows){const r=V.rows[k];rows[k]={lines:r.lines,need:r.need||null,add:r.add===undefined?null:r.add}}
 return {kind:V.kind,head:V.head,lines:V.lines,rows,first:V.first===undefined?null:V.first}})));
