// Unit tests for the web analyzer's engine (version-today-analyzer/motor.js).
// Run: node --test tests/js   (tests/test_motor_js.py runs it under pytest)
'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const zlib = require('node:zlib');

const CASE = path.resolve(__dirname, '..', '..');
const M = require(path.join(CASE, 'version-today-analyzer', 'motor.js'));
const near = (a, b, tol, msg) => assert.ok(Math.abs(a - b) <= tol, `${msg}: ${a} vs ${b}`);

// Same steps as prepararColumnas() and ejecutar() in index.html.
function analyse(text, cfg) {
  const L = M.leerTexto(text);
  const esNum = L.columnas.map(c => M.esNumerica(c));
  const num = L.columnas.map((c, j) => (esNum[j] ? M.aNumeros(c) : null));
  const roles = M.detectarRoles(L.cabeceras, esNum.map((x, j) => x && !/fecha|time|date|hora/i.test(L.cabeceras[j])));
  const unidades = M.sugerirUnidades(L.cabeceras, roles, num);
  const formato = M.sugerirFormatoFecha(L.columnas[roles.t]);
  const t = M.aTiempo(L.columnas[roles.t], formato);
  const v = {};
  for (const k of M.VARS) if (roles[k] !== undefined && num[roles[k]]) v[k] = num[roles[k]];
  const res = M.analizar({ t, v, et: null }, Object.assign({
    minutos: 10, unidades, nBase: 3, coberturaMin: 80, ndpMin: 10,
    umbrales: { q: 10, sp: 10, dp: 15 },
  }, cfg || {}));
  return { L, roles, unidades, res };
}

const nrel = () => zlib.gunzipSync(fs.readFileSync(path.join(CASE, 'data', 'nrel_export.csv.gz'))).toString('utf8');
const eswrt = () => JSON.parse(fs.readFileSync(path.join(CASE, 'version-today-analyzer', 'eswrt.json'), 'utf8'));

test('temperature correction factor is 1 at 25 °C and falls with cold water', () => {
  near(M.tcf(25), 1, 1e-12, 'TCF(25)');
  assert.ok(M.tcf(15) < 1 && M.tcf(35) > 1);
});

test('osmotic pressure grows with conductivity and is near zero for fresh water', () => {
  assert.ok(M.osm(60000, 25) > M.osm(30000, 25));
  assert.ok(M.osm(50, 25) < 0.1);
});

test('median of odd and even lists', () => {
  assert.equal(M.mediana([3, 1, 2]), 2);
  assert.equal(M.mediana([4, 1, 3, 2]), 2.5);
});

test('reads comma and semicolon exports with decimal commas', () => {
  const a = M.leerTexto('fecha,tren,valor\n2026-01-01 00:00,A,1.5\n2026-01-01 00:10,A,2.5\n');
  const b = M.leerTexto('fecha;tren;valor\n01/01/2026 00:00;A;1,5\n01/01/2026 00:10;A;2,5\n');
  assert.deepEqual(Array.from(M.aNumeros(a.columnas[2])), [1.5, 2.5]);
  assert.deepEqual(Array.from(M.aNumeros(b.columnas[2])), [1.5, 2.5]);
});

test('reads one- and two-column files (cleaning log, single-train history)', () => {
  assert.deepEqual(M.leerTexto('fecha\n2026-01-03\n2026-02-10\n').cabeceras, ['fecha']);
  const long = 'fecha;dp\n' + Array.from({ length: 40 }, (_, i) => `2026-01-${String(i % 28 + 1).padStart(2, '0')};1,${i}`).join('\n');
  const L = M.leerTexto(long);
  assert.deepEqual(L.cabeceras, ['fecha', 'dp']);
  assert.equal(L.filas, 40);
  assert.equal(M.leerTexto('').filas, 0);
});

test('drops the preamble before a three-column header', () => {
  const a = M.leerTexto('Planta X\nExport\nfecha,valor,tren\n2026-01-01 00:00,1.5,A\n2026-01-01 00:10,2.5,A\n');
  assert.deepEqual(a.cabeceras, ['fecha', 'valor', 'tren']);
  assert.deepEqual(Array.from(M.aNumeros(a.columnas[1])), [1.5, 2.5]);
});

test('detects the roles of the English export, underscores included', () => {
  const head = nrel().split('\n', 1)[0].split(',');
  const roles = M.detectarRoles(head, head.map(h => h !== 'timestamp' && h !== 'run'));
  for (const [k, col] of Object.entries({ t: 'timestamp', qp: 'permeate_flow_l_min', pf: 'feed_pressure_bar', cp: 'permeate_conductivity_uscm', tf: 'feed_temperature_c' }))
    assert.equal(head[roles[k]], col, k);
});

test('NREL example gives the figures quoted in the case', () => {
  const { res } = analyse(nrel());
  const I = res.ind, val = I.filter(x => x.ok), last = val[val.length - 1];
  assert.equal(res.lecturas, 240041);
  assert.equal(I.length, 119);
  assert.equal(val.length, 88);
  assert.equal(I.filter(x => x.alertas.length).length, 15);
  near(last.dQ, 5.3, 0.05, 'dQ');
  near(last.dSP, 27.6, 0.05, 'dSP');
});

test('the same export with semicolons and decimal commas gives the same windows', () => {
  const txt = nrel().split('\n').slice(0, 20000).join('\n');
  const swapped = txt.replace(/,/g, ';').replace(/(\d)\.(\d)/g, '$1,$2');
  const a = analyse(txt).res.ind, b = analyse(swapped).res.ind;
  assert.equal(a.length, b.length);
  a.forEach((x, i) => { assert.equal(x.ok, b[i].ok); if (x.ok) near(x.dQ, b[i].dQ, 1e-9, 'dQ'); });
});

test('ESWRT cleaning rule at 15 %: 7 of 17 alerts end in a cleaning, 12 of 15 warned', () => {
  const E = eswrt();
  const m = M.medirRegla(E.daily, E.cip.map(c => [c[0], c[1]]), 0.15);
  assert.equal(m.episodios, 17);
  assert.equal(m.terminanEnLimpieza, 7);
  assert.equal(m.conDatos, 15);
  assert.equal(m.anticipadas, 12);
});

test('out-of-sample check: fixed 15 % rule beats chance in the test half', () => {
  const E = eswrt();
  const R = M.validarSPC(E.daily, E.cip.map(c => [c[0], c[1]]));
  assert.equal(R.nRangos, 60);
  near(R.sigma * 100, 1.92, 0.005, 'sigma in points');
  const t = R.metodos.fija15.test;
  assert.equal(t.limpiezas, 6);
  assert.equal(t.conAviso, 6);
  near(t.precision, 0.40, 0.005, 'precision');
  assert.ok(t.precision > t.azar);
});
