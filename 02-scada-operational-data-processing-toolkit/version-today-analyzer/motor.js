/* Motor de cálculo del analizador SCADA de ósmosis inversa.
 * Funciones puras, sin DOM: leer un export, agrupar por ventana, normalizar (ASTM D4516),
 * evaluar la calidad del dato y medir una regla de limpieza contra limpiezas reales.
 * Mismo método que scripts/mejora.py y scripts/decision_eswrt.py del caso SCADA.
 */
(function (root) {
  'use strict';

  const R = 0.08314; // L·bar/(mol·K)
  const NACL = 58.44; // g/mol
  const G_POR_MS = 0.6638; // g/L por mS/cm, agua de NaCl

  // ---------- Lectura ----------
  function detectarSeparador(linea) {
    const c = { ',': 0, ';': 0, '\t': 0 };
    for (const ch of linea) if (ch in c) c[ch]++;
    return Object.keys(c).sort((a, b) => c[b] - c[a])[0];
  }

  function partir(linea, sep) {
    if (linea.indexOf('"') < 0) return linea.split(sep);
    const out = []; let cur = ''; let q = false;
    for (let i = 0; i < linea.length; i++) {
      const ch = linea[i];
      if (ch === '"') { if (q && linea[i + 1] === '"') { cur += '"'; i++; } else q = !q; }
      else if (ch === sep && !q) { out.push(cur); cur = ''; }
      else cur += ch;
    }
    out.push(cur);
    return out;
  }

  // Devuelve {cabeceras, columnas: [Array de strings], filas}
  function leerTexto(texto) {
    if (texto.charCodeAt(0) === 0xfeff) texto = texto.slice(1);
    const lineas = texto.split(/\r?\n/);
    while (lineas.length && !lineas[lineas.length - 1].trim()) lineas.pop();
    if (!lineas.length) return { cabeceras: [], columnas: [], filas: 0, separador: ',' };
    // salta líneas de preámbulo: la cabecera es la primera con al menos 3 campos
    let h = 0, sep = ',', hallada = false;
    for (; h < Math.min(lineas.length, 30); h++) {
      sep = detectarSeparador(lineas[h]);
      if (partir(lineas[h], sep).length >= 3) { hallada = true; break; }
    }
    // archivo de 1 o 2 columnas (historial de un tren, registro de limpiezas): la cabecera es la primera línea con texto
    if (!hallada) {
      h = 0;
      while (h < lineas.length - 1 && !lineas[h].trim()) h++;
      sep = detectarSeparador(lineas[h]);
    }
    const cabeceras = partir(lineas[h], sep).map(s => s.trim());
    const n = lineas.length - h - 1;
    const columnas = cabeceras.map(() => new Array(n));
    for (let i = 0; i < n; i++) {
      const p = partir(lineas[h + 1 + i], sep);
      for (let j = 0; j < cabeceras.length; j++) columnas[j][i] = p[j];
    }
    return { cabeceras, columnas, filas: n, separador: sep };
  }

  // Convierte una columna de texto a números. Acepta coma decimal.
  function aNumeros(col) {
    const out = new Float64Array(col.length);
    for (let i = 0; i < col.length; i++) {
      let s = col[i];
      if (s === undefined || s === null) { out[i] = NaN; continue; }
      if (typeof s === 'number') { out[i] = s; continue; }
      s = s.trim();
      if (s === '') { out[i] = NaN; continue; }
      if (s.indexOf(',') >= 0) s = s.indexOf('.') >= 0 ? s.replace(/,/g, '') : s.replace(',', '.');
      const v = +s;
      out[i] = Number.isFinite(v) ? v : NaN;
    }
    return out;
  }

  function esNumerica(col) {
    let n = 0, ok = 0;
    for (let i = 0; i < col.length && n < 200; i += Math.max(1, Math.floor(col.length / 200))) {
      const s = col[i];
      if (s === undefined || s === null || s === '') continue;
      n++;
      if (typeof s === 'number' || Number.isFinite(+String(s).trim().replace(',', '.'))) ok++;
    }
    return n > 0 && ok / n > 0.9;
  }

  // Fecha y hora a milisegundos, sin zona horaria (se lee y se muestra tal cual).
  const AMPM = '(?:\\s*([ap])\\.?\\s*m\\.?)?';
  const RE_ISO = new RegExp('^(\\d{4})[-/.](\\d{1,2})[-/.](\\d{1,2})(?:[ T](\\d{1,2}):(\\d{2})(?::(\\d{2})(?:[.,](\\d+))?)?' + AMPM + ')?', 'i');
  const RE_DMY = new RegExp('^(\\d{1,2})[-/.](\\d{1,2})[-/.](\\d{4})(?:[ T](\\d{1,2}):(\\d{2})(?::(\\d{2})(?:[.,](\\d+))?)?' + AMPM + ')?', 'i');
  const RE_HORA = new RegExp('^(\\d{1,2}):(\\d{2})(?::(\\d{2})(?:[.,](\\d+))?)?' + AMPM + '$', 'i');
  const hora24 = (h, ap) => { h = +(h || 0); if (!ap) return h; ap = ap.toLowerCase(); return (h % 12) + (ap === 'p' ? 12 : 0); };
  function aTiempo(col, formato) {
    const out = new Float64Array(col.length);
    const ms = f => (f ? +(f + '00').slice(0, 3) : 0);
    for (let i = 0; i < col.length; i++) {
      const s = typeof col[i] === 'string' ? col[i].trim() : col[i];
      if (typeof s === 'number') { out[i] = excelSerial(s); continue; }
      if (!s) { out[i] = NaN; continue; }
      let m = RE_ISO.exec(s);
      if (m) { out[i] = Date.UTC(+m[1], +m[2] - 1, +m[3], hora24(m[4], m[8]), +(m[5] || 0), +(m[6] || 0), ms(m[7])); continue; }
      m = RE_DMY.exec(s);
      if (m) {
        const a = +m[1], b = +m[2];
        const mdy = formato === 'mdy';
        out[i] = Date.UTC(+m[3], (mdy ? a : b) - 1, mdy ? b : a, hora24(m[4], m[8]), +(m[5] || 0), +(m[6] || 0), ms(m[7]));
        continue;
      }
      const v = +String(s).replace(',', '.');
      out[i] = Number.isFinite(v) && v > 20000 && v < 80000 ? excelSerial(v) : NaN;
    }
    return out;
  }
  function excelSerial(v) { return Math.round((v - 25569) * 86400000); }

  // ---------- Detección de columnas ----------
  const ROLES = [
    { id: 't', nombre: 'Fecha y hora', req: true },
    { id: 'h', nombre: 'Hora (si va en otra columna)' },
    { id: 'qf', nombre: 'Caudal de alimentación' },
    { id: 'pf', nombre: 'Presión de alimentación', req: true },
    { id: 'pr', nombre: 'Presión de rechazo' },
    { id: 'tf', nombre: 'Temperatura de alimentación', req: true },
    { id: 'cf', nombre: 'Conductividad de alimentación', req: true },
    { id: 'cp', nombre: 'Conductividad de permeado', req: true },
    { id: 'cr', nombre: 'Conductividad de rechazo' },
    { id: 'qp', nombre: 'Caudal de permeado', req: true },
    { id: 'qr', nombre: 'Caudal de rechazo' },
    { id: 'et', nombre: 'Etiqueta (lote, ensayo, tren)' },
  ];
  const sinAcento = s => String(s).normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase().trim();
  // Magnitud + posición, en cualquier orden. Incluye abreviaturas usuales de SCADA (P, Q, CE, EC).
  const MAG = {
    p: '(presion|pressure|press\\b|(^|[^a-z0-9])p(?=[^a-z]|$))',
    q: '(caudal|flujo|flowrate|flow\\b|(^|[^a-z0-9])q(?=[^a-z]|$))',
    c: '(conduct|cond\\b|cond\\.|(^|[^a-z0-9])(ec|ce)(?=[^a-z]|$)|us/cm|ms/cm)',
  };
  const POS = {
    f: '(alim|feed|entrada|agua de mar|agua mar|seawater|sea water|raw|intake|influent|afluente|hp pump|alta presion|high pressure)',
    p: '(perme|product|producto|(^|[^a-z0-9])perm(?=[^a-z]|$))',
    r: '(rechazo|concentrad|concentrate|reject|brine|salmuera|retentate|(^|[^a-z0-9])conc(?=[^a-z]|$))',
  };
  const par = (m, q) => new RegExp(`${MAG[m]}.*${POS[q]}|${POS[q]}.*${MAG[m]}`);
  const PATRONES = {
    t: [/^(fecha y hora|fecha hora|fecha_hora|fecha-hora|datetime|date ?time|timestamp|time ?stamp)$/, /fecha|time|date|timestamp|hora/],
    h: [/^(hora|time|hh:mm(:ss)?)$/],
    qf: [par('q', 'f')],
    pf: [par('p', 'f')],
    pr: [par('p', 'r')],
    tf: [new RegExp(`temp.*${POS.f}|${POS.f}.*temp`), /temp/],
    cf: [par('c', 'f')],
    cp: [par('c', 'p')],
    cr: [par('c', 'r')],
    qp: [par('q', 'p')],
    qr: [par('q', 'r')],
    et: [/ensayo|lote|batch|tren|train|test|run\b/],
  };
  // Columnas que nombran una consigna, una alarma o un cálculo, no una medición.
  const NO_MEDICION = /lmh|flux|tds|valvul|valve|setpoint|consigna|alarm|\bsp\b|\blim(ite)?\b|\bhi\b|\blo\b/;

  function detectarRoles(cabeceras, numericas) {
    const roles = {};
    const usadas = new Set();
    // El guion bajo separa palabras en cabeceras como permeate_flow_l_min.
    const H = cabeceras.map(h => sinAcento(h).replace(/_+/g, ' ').trim());
    // Fecha y hora en columnas separadas
    const jF = H.findIndex(h => /^(fecha|date|dia|day)$/.test(h));
    const jH = H.findIndex(h => /^(hora|time)$/.test(h));
    if (jF >= 0 && jH >= 0) { roles.t = jF; roles.h = jH; usadas.add(jF); usadas.add(jH); }
    for (const r of ROLES) {
      if (roles[r.id] !== undefined) continue;
      if (r.id === 'h') continue;
      const libre = r.id === 't' || r.id === 'et';
      for (const p of PATRONES[r.id]) {
        let j = -1;
        for (let k = 0; k < H.length; k++) {
          if (usadas.has(k)) continue;
          if (!libre && NO_MEDICION.test(H[k])) continue;
          if (r.id === 'et' && numericas[k]) continue;
          if (!libre && !numericas[k]) continue;
          if (p.test(H[k])) { j = k; break; }
        }
        if (j >= 0) { roles[r.id] = j; usadas.add(j); break; }
      }
    }
    return roles;
  }

  // Formato de fecha: si algún primer campo pasa de 12 es día-mes; si el segundo pasa de 12, mes-día.
  function sugerirFormatoFecha(col) {
    let dmy = 0, mdy = 0;
    for (let i = 0; i < col.length && i < 5000; i += 7) {
      const m = /^(\d{1,2})[-/.](\d{1,2})[-/.]\d{4}/.exec(typeof col[i] === 'string' ? col[i].trim() : '');
      if (!m) continue;
      if (+m[1] > 12) dmy++;
      if (+m[2] > 12) mdy++;
    }
    if (mdy !== dmy) return mdy > dmy ? 'mdy' : 'dmy';
    // Ambiguo: se elige el formato que da la serie más compacta y ordenada en el tiempo.
    const muestra = [];
    for (let i = 0; i < col.length && muestra.length < 2000; i += Math.max(1, Math.floor(col.length / 2000))) muestra.push(col[i]);
    const costo = f => {
      const t = Array.from(aTiempo(muestra, f)).filter(Number.isFinite);
      if (t.length < 2) return Infinity;
      let saltos = 0; for (let i = 1; i < t.length; i++) if (t[i] < t[i - 1]) saltos++;
      return saltos * 1e15 + (Math.max(...t) - Math.min(...t));
    };
    const cD = costo('dmy'), cM = costo('mdy');
    return cD === cM ? null : cM < cD ? 'mdy' : 'dmy';
  }

  // Une una columna de fecha y otra de hora (texto o fracción de día de Excel).
  function unirFechaHora(colF, colH, formato) {
    const f = aTiempo(colF.map(x => typeof x === 'number' ? Math.floor(x) : x), formato);
    const out = new Float64Array(colF.length);
    for (let i = 0; i < colF.length; i++) {
      const x = colH[i];
      let ms = NaN;
      if (typeof x === 'number') ms = x >= 0 && x < 1 ? Math.round(x * 86400000) : NaN;
      else if (x) {
        const m = RE_HORA.exec(String(x).trim());
        if (m) ms = hora24(m[1], m[5]) * 3600000 + +m[2] * 60000 + +(m[3] || 0) * 1000 + (m[4] ? +(m[4] + '00').slice(0, 3) : 0);
        else { const v = +String(x).replace(',', '.'); if (v >= 0 && v < 1) ms = Math.round(v * 86400000); }
      }
      out[i] = f[i] + ms;
    }
    return out;
  }

  // Unidades sugeridas a partir de la cabecera y la magnitud.
  function sugerirUnidades(cabeceras, roles, num) {
    const h = j => (j === undefined ? '' : sinAcento(cabeceras[j]));
    const u = { pres: 'bar', cond: 'uS', temp: 'C' };
    if (/psi/.test(h(roles.pf))) u.pres = 'psi';
    else if (/kpa/.test(h(roles.pf))) u.pres = 'kPa';
    else if (/mpa/.test(h(roles.pf))) u.pres = 'MPa';
    if (/ms\/cm/.test(h(roles.cf))) u.cond = 'mS';
    else if (roles.cf !== undefined && num[roles.cf]) {
      const med = mediana(Array.from(num[roles.cf].filter((_, i) => i % 97 === 0)));
      if (med > 0 && med < 200) u.cond = 'mS';
    }
    if (/\(f\)|°f|degf|fahr/.test(h(roles.tf))) u.temp = 'F';
    return u;
  }

  // ---------- Física ----------
  const tcf = t => Math.exp((t >= 25 ? 2640 : 3020) * (1 / 298 - 1 / (273 + t))); // DuPont FilmTec, ref. 25 °C
  const osm = (usCm, t) => (2 * (usCm / 1000 * G_POR_MS) / NACL) * R * (273.15 + t); // van 't Hoff, NaCl
  const FP = { bar: 1, psi: 0.0689476, kPa: 0.01, MPa: 10 };

  function mediana(a) {
    const b = a.filter(Number.isFinite).sort((x, y) => x - y);
    if (!b.length) return NaN;
    const m = b.length >> 1;
    return b.length % 2 ? b[m] : (b[m - 1] + b[m]) / 2;
  }

  // ---------- Análisis por ventana ----------
  const VARS = ['qf', 'pf', 'pr', 'tf', 'cf', 'cp', 'cr', 'qp', 'qr'];
  const RANGOS = { tf: [0, 45], pf: [0, 85], pr: [0, 85], qf: [0, Infinity], qp: [0, Infinity], qr: [0, Infinity], cf: [0, Infinity], cp: [0, Infinity], cr: [0, Infinity] };

  // datos: {t: Float64Array, v: {qf: Float64Array,...}, et: Array?}
  // cfg: {minutos, unidades, nBase, coberturaMin, ndpMin, umbrales:{q, sp, dp}}
  function analizar(datos, cfg) {
    const t0 = performance.now();
    const { t } = datos;
    const n = t.length;
    // orden temporal
    let ordenado = true;
    for (let i = 1; i < n; i++) if (t[i] < t[i - 1]) { ordenado = false; break; }
    let idx = null;
    if (!ordenado) { idx = Array.from({ length: n }, (_, i) => i).sort((a, b) => t[a] - t[b]); }
    const at = i => (idx ? idx[i] : i);

    // convierte unidades a bar, uS/cm, °C
    const u = cfg.unidades;
    const v = {};
    for (const k of VARS) {
      const src = datos.v[k];
      if (!src) continue;
      const a = new Float64Array(n);
      const f = k === 'pf' || k === 'pr' ? FP[u.pres] : (k === 'cf' || k === 'cp' || k === 'cr') && u.cond === 'mS' ? 1000 : 1;
      for (let i = 0; i < n; i++) {
        let x = src[at(i)];
        if (k === 'tf' && u.temp === 'F') x = (x - 32) * 5 / 9;
        a[i] = x * f;
      }
      v[k] = a;
    }
    const tt = new Float64Array(n);
    for (let i = 0; i < n; i++) tt[i] = t[at(i)];
    const et = datos.et ? Array.from({ length: n }, (_, i) => datos.et[at(i)]) : null;

    // paso de muestreo: mediana de diferencias positivas
    const difs = [];
    const paso = Math.max(1, Math.floor(n / 5000));
    for (let i = paso; i < n; i += paso) { const d = tt[i] - tt[i - 1]; if (d > 0) difs.push(d); }
    const dt = mediana(difs) || 1000;
    const W = cfg.minutos * 60000;
    const esperadas = W / dt;

    let primero = 0;
    while (primero < n && !Number.isFinite(tt[primero])) primero++;
    const tIni = Math.floor(tt[primero] / W) * W;
    const tFin = tt[n - 1];
    const nV = Math.floor((tFin - tIni) / W) + 1;
    if (nV > 200000) throw new Error('Demasiadas ventanas para el intervalo elegido: usa uno más largo.');

    const ac = () => ({ s: 0, n: 0, mn: Infinity, mx: -Infinity, ss: 0, fuera: 0, nan: 0 });
    const ventanas = [];
    for (let w = 0; w < nV; w++) {
      const o = { ini: tIni + w * W, lecturas: 0, var: {}, bS: 0, bN: 0, dpNeg: 0, dpN: 0, marca: null, etiquetas: new Set() };
      for (const k in v) o.var[k] = ac();
      ventanas.push(o);
    }
    const tienePr = !!v.pr, tieneCr = !!v.cr;
    const invalidas = Object.fromEntries(Object.keys(v).map(k => [k, 0]));
    for (let i = primero; i < n; i++) {
      const ti = tt[i];
      if (!Number.isFinite(ti)) continue;
      const w = Math.floor((ti - tIni) / W);
      const o = ventanas[w];
      o.lecturas++;
      if (et && et[i] !== undefined && et[i] !== '') o.etiquetas.add(String(et[i]));
      for (const k in v) {
        const x = v[k][i];
        const a = o.var[k];
        if (!Number.isFinite(x)) { a.nan++; invalidas[k]++; continue; }
        const r = RANGOS[k];
        if (x < r[0] || x > r[1]) { a.fuera++; invalidas[k]++; }
        a.s += x; a.n++; a.ss += x * x;
        if (x < a.mn) a.mn = x;
        if (x > a.mx) a.mx = x;
      }
      // marca exacta (método 2018): la lectura que cae justo en el inicio de la ventana
      if (o.marca === null && ti - o.ini < dt / 2 && v.qp) o.marca = v.qp[i];
      // permeabilidad de sal por lectura: B = Qp·Cp/(Cfc−Cp)/TCF
      const cp = v.cp[i], cf = v.cf[i];
      const cfc = tieneCr ? (cf + v.cr[i]) / 2 : cf;
      const b = v.qp[i] * cp / (cfc - cp) / tcf(v.tf[i]);
      if (Number.isFinite(b)) { o.bS += b; o.bN++; }
      if (tienePr) {
        const dp = v.pf[i] - v.pr[i];
        if (Number.isFinite(dp)) { o.dpN++; if (dp < 0) o.dpNeg++; }
      }
    }

    const media = (o, k) => (o.var[k] && o.var[k].n ? o.var[k].s / o.var[k].n : NaN);
    for (const o of ventanas) {
      o.cobertura = Math.min(100, (o.lecturas / esperadas) * 100);
      o.m = {};
      for (const k in v) o.m[k] = media(o, k);
      o.B = o.bN ? o.bS / o.bN : NaN;
      const a = o.var.pf;
      o.cvPf = a && a.n > 1 ? (Math.sqrt(Math.max(0, (a.ss - (a.s * a.s) / a.n) / (a.n - 1))) / (a.s / a.n)) * 100 : NaN;
      o.dpNegPct = o.dpN ? (o.dpNeg / o.dpN) * 100 : NaN;
      o.planos = Object.keys(v).filter(k => o.var[k].n >= 20 && o.var[k].mx === o.var[k].mn);
      o.fueraRango = Object.values(o.var).reduce((s, x) => s + x.fuera, 0);
      o.faltantes = Object.values(o.var).reduce((s, x) => s + x.nan, 0);
      o.etiqueta = [...o.etiquetas].join('; ');
      delete o.etiquetas;
    }

    const ind = indicadores(ventanas, cfg, { tienePr, tieneCr, tieneQ: !!(v.qf && v.qr) });
    const dpNegTotal = ventanas.reduce((s, o) => s + o.dpNeg, 0) / Math.max(1, ventanas.reduce((s, o) => s + o.dpN, 0)) * 100;
    return {
      ventanas, ind, dt, esperadas, lecturas: n, invalidas, dpNegTotal,
      vars: Object.keys(v), tienePr, tieneCr,
      ms: performance.now() - t0,
    };
  }

  function indicadores(V, cfg, f) {
    const out = V.map(o => {
      const T = o.m.tf;
      const cfc = f.tieneCr ? (o.m.cf + o.m.cr) / 2 : o.m.cf;
      const dp = f.tienePr ? o.m.pf - o.m.pr : NaN;
      const dpOk = f.tienePr && !(o.dpNegPct > 50);
      const ndp = o.m.pf - (Number.isFinite(dp) ? Math.max(dp, 0) : 0) / 2 - (osm(cfc, T) - osm(o.m.cp, T));
      return {
        ini: o.ini, TCF: tcf(T), NDP: ndp, Qp: o.m.qp, SP: (o.m.cp / cfc) * 100,
        DP: dp, dpOk, Qc: f.tieneQ ? o.m.qf + o.m.qr : NaN,
        ok: o.cobertura >= cfg.coberturaMin && ndp >= cfg.ndpMin && Number.isFinite(ndp) && Number.isFinite(o.m.qp),
        calidad: o.lecturas === 0 ? 'sin datos' : o.cobertura < cfg.coberturaMin ? 'cobertura baja' : !(ndp >= cfg.ndpMin) ? 'presión neta baja' : 'válida',
      };
    });
    const base = out.filter(r => r.ok).slice(0, cfg.nBase);
    const idxBase = new Set(base.map(r => r.ini));
    const mB = k => mediana(base.map(r => r[k]));
    const bNDP = mB('NDP'), bTCF = mB('TCF');
    const bB = mediana(V.filter(o => idxBase.has(o.ini)).map(o => o.B));
    const bSP = mB('SP');
    const bQc = mB('Qc');
    out.forEach((r, i) => {
      r.Qn = r.Qp * (bNDP / r.NDP) * (bTCF / r.TCF);
      r.SPn = bSP * V[i].B / bB;
      r.DPn = r.dpOk && Number.isFinite(bQc) ? r.DP * Math.pow(bQc / r.Qc, 1.5) : r.dpOk ? r.DP : NaN;
    });
    const bQn = mediana(base.map(r => r.Qn));
    const bSPn = mediana(base.map(r => r.SPn));
    const bDPn = mediana(base.map(r => r.DPn));
    const u = cfg.umbrales;
    out.forEach(r => {
      r.dQ = (r.Qn / bQn - 1) * 100;
      r.dSP = (r.SPn / bSPn - 1) * 100;
      r.dDP = Number.isFinite(bDPn) && bDPn > 0 ? (r.DPn / bDPn - 1) * 100 : NaN;
      r.base = idxBase.has(r.ini);
      r.alertas = [];
      if (r.ok) {
        if (r.dQ <= -u.q) r.alertas.push('q');
        if (r.dSP >= u.sp) r.alertas.push('sp');
        if (r.dDP >= u.dp) r.alertas.push('dp');
      }
    });
    out.base = { NDP: bNDP, TCF: bTCF, B: bB, SP: bSP, Qn: bQn, SPn: bSPn, DPn: bDPn, n: base.length };
    return out;
  }

  // ---------- Regla de limpieza contra limpiezas reales ----------
  // serie: {tren: [[dia, dp_frac], ...]} ordenada por día; limpiezas: [[tren, dia], ...]
  function medirRegla(serie, limpiezas, umbral, opc) {
    const o = Object.assign({ ventana: 7, minPer: 4, unir: 14, antes: 3, despues: 21, previos: 7 }, opc || {});
    let dias = 0, encendidos = 0, eps = 0, atendidos = 0;
    const episodios = [];
    for (const tr of Object.keys(serie).sort()) {
      const s = serie[tr];
      const limp = limpiezas.filter(c => c[0] === tr).map(c => c[1]);
      const ep = [];
      for (let i = 0; i < s.length; i++) {
        dias++;
        if (i + 1 < o.minPer) continue;
        const win = s.slice(Math.max(0, i - o.ventana + 1), i + 1).map(x => x[1]);
        if (mediana(win) >= umbral) {
          encendidos++;
          const x = s[i][0];
          if (ep.length && x - ep[ep.length - 1][1] <= o.unir) ep[ep.length - 1][1] = x;
          else ep.push([x, x]);
        }
      }
      for (const [a, b] of ep) {
        const ok = limp.some(c => a - o.antes <= c && c <= b + o.despues);
        eps++; if (ok) atendidos++;
        episodios.push({ tren: tr, ini: a, fin: b, ok });
      }
    }
    // anticipación: mediana de los días previos a cada limpieza
    let conDatos = 0, anticipadas = 0;
    const porLimpieza = limpiezas.map(([tr, dia]) => {
      const prev = (serie[tr] || []).filter(x => x[0] < dia && x[0] >= dia - o.previos).map(x => x[1]);
      const med = prev.length ? mediana(prev) : NaN;
      if (Number.isFinite(med)) { conDatos++; if (med >= umbral) anticipadas++; }
      return { tren: tr, dia, med, supera: Number.isFinite(med) ? med >= umbral : null };
    });
    return {
      umbral, diasEncendidaPct: dias ? (encendidos / dias) * 100 : NaN,
      episodios: eps, terminanEnLimpieza: atendidos,
      precisionPct: eps ? (atendidos / eps) * 100 : NaN,
      conDatos, anticipadas, porLimpieza, listaEpisodios: episodios,
    };
  }


  // ---------- Control estadístico de procesos y prueba fuera de muestra ----------
  // Gráficos de control sobre la DP normalizada diaria de cada tren. Tras cada limpieza el
  // nivel de referencia se recalcula con los primeros K días del ciclo; la sigma de corto
  // plazo sale del rango móvil medio / d2 (d2 = 1,128 para n = 2), solo con datos del tramo
  // de calibración. Shewhart (ISO 7870-2), EWMA (ISO 7870-6) y CUSUM (ISO 7870-4).
  const media = a => a.reduce((x, y) => x + y, 0) / a.length;
  function tramoContinuo(serie, hueco) {
    let ini = -Infinity, fin = -Infinity;
    for (const tr of Object.keys(serie)) {
      const s = serie[tr]; if (!s.length) continue;
      let a = s[0][0];
      for (let i = 1; i < s.length; i++) if (s[i][0] - s[i - 1][0] > hueco) a = s[i][0];
      ini = Math.max(ini, a); fin = Math.max(fin, s[s.length - 1][0]);
    }
    return [ini, fin];
  }
  function ciclos(s, limp) {
    const L = limp.slice().sort((a, b) => a - b); const cs = []; let cur = [], li = 0;
    for (const x of s) {
      while (li < L.length && x[0] > L[li]) { if (cur.length) cs.push(cur); cur = []; li++; }
      cur.push(x);
    }
    if (cur.length) cs.push(cur);
    return cs;
  }
  function senalSPC(s, limp, metodo, p, sig, K) {
    const on = new Map();
    if (metodo === 'fija') {
      for (let i = 0; i < s.length; i++) {
        const w = s.slice(Math.max(0, i - 6), i + 1).map(x => x[1]);
        on.set(s[i][0], w.length >= 4 && mediana(w) >= p.u);
      }
      return on;
    }
    for (const c of ciclos(s, limp)) {
      const mu = media(c.slice(0, K).map(x => x[1]));
      let z = mu, cp = 0;
      c.forEach((x, i) => {
        const v = x[1];
        if (i < K) { on.set(x[0], false); return; }
        if (metodo === 'shewhart') on.set(x[0], v > mu + p.L * sig);
        else if (metodo === 'ewma') { z = p.lam * v + (1 - p.lam) * z; on.set(x[0], z > mu + p.L * sig * Math.sqrt(p.lam / (2 - p.lam))); }
        else { cp = Math.max(0, cp + (v - mu) / sig - p.k); on.set(x[0], cp > p.h); }
      });
    }
    return on;
  }
  function evaluarSPC(S, limpiezas, metodo, p, sig, a, b, o) {
    let tp = 0, fp = 0, fn = 0, tn = 0, ncl = 0, rec = 0; const ant = [];
    for (const tr of Object.keys(S).sort()) {
      const limp = limpiezas.filter(c => c[0] === tr).map(c => c[1]).sort((x, y) => x - y);
      const on = senalSPC(S[tr], limp, metodo, p, sig, o.K);
      const dias = [...on.keys()].sort((x, y) => x - y);
      for (const d of dias) {
        if (d < a || d > b || limp.includes(d)) continue;
        const pos = limp.some(c => c - d > 0 && c - d <= o.horizonte);
        if (on.get(d)) { if (pos) tp++; else fp++; } else { if (pos) fn++; else tn++; }
      }
      for (const c of limp) {
        if (c < a || c > b) continue;
        ncl++;
        let hay = false; for (let d = c - o.previos; d < c; d++) if (on.get(d)) hay = true;
        if (hay) rec++;
        const prev = Math.max(o.ini - 1, ...limp.filter(l => l < c));
        const prim = dias.find(d => d > prev && d < c && on.get(d));
        ant.push(prim === undefined ? 0 : c - prim);
      }
    }
    const P = tp + fp ? tp / (tp + fp) : 0, R = tp + fn ? tp / (tp + fn) : 0, n = tp + fp + fn + tn;
    return { precision: P, sensibilidad: R, falsas: fp + tn ? fp / (fp + tn) : 0, F1: P + R ? 2 * P * R / (P + R) : 0,
      diasOn: n ? (tp + fp) / n : 0, azar: n ? (tp + fn) / n : 0, limpiezas: ncl, conAviso: rec,
      anticipacion: ant.length ? mediana(ant) : 0, dias: n };
  }
  const REJILLA = {
    fija: Array.from({ length: 36 }, (_, i) => ({ u: (i + 5) / 100 })),
    shewhart: [2, 2.5, 3, 3.5, 4, 5, 6, 8, 10].map(L => ({ L })),
    ewma: [0.1, 0.2, 0.3].flatMap(lam => [2.5, 3, 3.5, 4, 5, 6, 8, 10].map(L => ({ lam, L }))),
    cusum: [0.5, 1, 2].flatMap(k => [4, 5, 8, 12, 20, 40].map(h => ({ k, h }))),
  };
  function validarSPC(serie, limpiezas, opc) {
    const o = Object.assign({ K: 7, hueco: 30, horizonte: 21, previos: 7 }, opc || {});
    const [ini, fin] = tramoContinuo(serie, o.hueco);
    o.ini = ini; const corte = Math.floor((ini + fin) / 2);
    const S = {};
    for (const tr of Object.keys(serie)) S[tr] = serie[tr].filter(x => x[0] >= ini);
    const mrs = [];
    for (const tr of Object.keys(S).sort()) {
      const limp = limpiezas.filter(c => c[0] === tr).map(c => c[1]);
      for (const c of ciclos(S[tr], limp)) {
        const ref = c.slice(0, o.K).filter(x => x[0] <= corte).map(x => x[1]);
        for (let i = 1; i < ref.length; i++) mrs.push(Math.abs(ref[i] - ref[i - 1]));
      }
    }
    const sig = mrs.length ? media(mrs) / 1.128 : NaN;
    const ev = (m, p, a, b) => evaluarSPC(S, limpiezas, m, p, sig, a, b, o);
    const metodos = {};
    for (const m of Object.keys(REJILLA)) {
      let best = null, bf = -1;
      for (const p of REJILLA[m]) { const f = ev(m, p, ini, corte).F1; if (f > bf) { bf = f; best = p; } }
      metodos[m] = { p: best, cal: ev(m, best, ini, corte), test: ev(m, best, corte + 1, fin) };
    }
    metodos.fija15 = { p: { u: 0.15 }, cal: ev('fija', { u: 0.15 }, ini, corte), test: ev('fija', { u: 0.15 }, corte + 1, fin) };
    return { ini, fin, corte, sigma: sig, nRangos: mrs.length, opciones: o, metodos };
  }

  const Motor = { validarSPC, sugerirFormatoFecha, unirFechaHora, leerTexto, aNumeros, aTiempo, esNumerica, detectarRoles, sugerirUnidades, analizar, medirRegla, mediana, tcf, osm, ROLES, VARS };
  if (typeof module !== 'undefined' && module.exports) module.exports = Motor;
  else root.Motor = Motor;
})(typeof self !== 'undefined' ? self : this);
