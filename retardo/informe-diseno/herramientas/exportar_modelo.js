// Exporta el modelo FMEA de ../../probabilidad-fallos.html para el caso A3 (un C_F de 470 µF),
// con TODOS los factores de cada fila explícitos (condicional efectivo, mitigaciones, extras),
// para que probabilidades.py recalcule cada probabilidad y la compare con el modelo.
// Uso: node herramientas/exportar_modelo.js  (desde retardo/informe-diseno)
const { chromium } = require('playwright');
const path = require('path'), fs = require('fs');
(async () => {
  const b = await chromium.launch(); const pg = await b.newPage();
  // Se copia la página y se le agrega, dentro del mismo script y después de las definiciones, una línea que expone las funciones (no se modifica ningún cálculo).
  const src = fs.readFileSync(path.resolve(__dirname, '../../probabilidad-fallos.html'), 'utf8');
  const k = src.indexOf('\n', src.indexOf('function hoursOf(s)'));   // tras definir X, TREC, R, L, SRC
  const tmp = path.resolve(__dirname, '_modelo_expuesto.html');
  fs.writeFileSync(tmp, src.slice(0, k) + '\nwindow.__M = {X, TREC, R, active, lamOf, mitF, extraF, pick, hoursRow, hoursOf, rowProb, compute, L, SRC};\n' + src.slice(k));
  pg.on('pageerror', e => console.error('pageerror:', e.message));
  await pg.goto('file://' + tmp);
  const out = await pg.evaluate(() => {
    const {X, TREC, R, active, lamOf, mitF, extraF, pick, hoursRow, hoursOf, rowProb, compute, L, SRC} = window.__M;
    const cases = {};
    for (const scen of ['geo', 'lo', 'hi']) {
      const s = X(TREC, { cf: '470', scen, m: { hyb: false } });
      const H = hoursOf(s);
      const rows = R.filter(r => active(r, s)).map(r => (!s.m.t1 && r.noT1) ? Object.assign({}, r, { ef: r.noT1 }) : r).map(r => {
        let cnd = null, wf = 1;
        if (!r.p && !r.sys && !r.human) {
          cnd = (s.T30 && r.ref === 'U3, C7') ? 0.05 : (r.cond == null ? 1 : r.cond);
          if (s.W5 && r.ref === 'R_T' && /Deriva/.test(r.modo)) cnd = 0.1;
        }
        if (r.p && s.W5 && /paramétrico/.test(r.modo)) wf = 0.01;
        return { blk: r.blk, ref: r.ref, modo: r.modo, mec: r.mec, ef: r.ef, lat: r.lat || null, fam: r.fam || null,
          n: r.n || 1, lam: r.fam ? lamOf(r, s) : null, frac: r.frac ?? null, cond_dato: r.cond ?? null, cond_ef: cnd,
          mit: r.mit || [], mitF: mitF(r, s), extraF: extraF(r, s), wf, p_dir: r.p ? pick(r.p[0], r.p[1], scen) : null,
          p_rango: r.p || null, fsrc: r.fsrc || null, psrc: r.psrc || null, horas: hoursRow(r, s), p: rowProb(r, s) };
      });
      const c = compute(s);
      cases[scen] = { horas: H, tot: c.tot, rows, calc: c.all.filter(x => x.r.blk === 'calc').map(x => ({ ref: x.r.ref, modo: x.r.modo, ef: x.r.ef, p: x.p, f: x.f })) };
    }
    return { config: 'X(TREC, {cf:"470", m:{hyb:false}})', fams: L, src: SRC, cases };
  });
  fs.writeFileSync(path.resolve(__dirname, '../modelo_fmea_A3_export.json'), JSON.stringify(out, null, 1));
  console.log(Object.fromEntries(Object.entries(out.cases).map(([k, v]) => [k, [v.rows.length, v.tot]])));
  await b.close(); fs.unlinkSync(tmp);
})();
