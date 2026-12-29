// Runs the engine cut out of app.html. stdin: JSON list of {w, marks?}; stdout: JSON list of results.
const fs = require('fs'), path = require('path');
const src = fs.readFileSync(path.join(__dirname, '..', 'app.html'), 'utf8').split('/*ENGINE-START*/')[1].split('/*ENGINE-END*/')[0];
const CT = new Function(src + '\nreturn CT;')();
const cases = JSON.parse(fs.readFileSync(0, 'utf8'));
process.stdout.write(JSON.stringify(cases.map(c => {
  const t = Date.now(), r = CT.schedule(c.w), o = { r, ms: Date.now() - t, valid: CT.validate(c.w) };
  if (r.ok) {
    o.sum = CT.summary(c.w, r.jobs);
    if (c.lateSeed !== undefined) {
      let s = c.lateSeed + 1; const R = n => (s = (s * 48271) % 2147483647) % n;
      o.marks = Array.from({ length: 1 + R(4) }, () => { const j = r.jobs[R(r.jobs.length)]; return { job: j.p + ':' + j.s, minutes: 5 * (1 + R(12)) }; });
      o.late = CT.late(c.w, r.jobs, o.marks);
    }
  }
  return o;
})));
