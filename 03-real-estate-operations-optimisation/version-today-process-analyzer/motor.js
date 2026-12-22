/* Motor del analizador de procesos.
 * Funciones puras, sin DOM: leer un registro de eventos de cualquier proceso,
 * evaluar la calidad del dato, aplicar la regla de alertas de 2026 generalizada,
 * medir tiempos entre etapas y variantes, y conciliar dos tablas por una clave.
 * Funciona en el navegador (window.Motor) y en Node (module.exports), para las pruebas.
 */
(function (root) {
  'use strict';

  const DIA = 86400000;

  // ---------- Lectura ----------
  function detectarSeparador(linea) {
    const c = { ',': 0, ';': 0, '\t': 0 };
    let q = false;
    for (const ch of linea) {
      if (ch === '"') q = !q;
      else if (!q && ch in c) c[ch]++;
    }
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

  // Devuelve {cabeceras, filas: [[string]], separador}
  function leerCSV(texto) {
    if (texto.charCodeAt(0) === 0xfeff) texto = texto.slice(1);
    const lineas = texto.split(/\r?\n/);
    while (lineas.length && !lineas[lineas.length - 1].trim()) lineas.pop();
    if (!lineas.length) return { cabeceras: [], filas: [], separador: ',' };
    const sep = detectarSeparador(lineas[0]);
    const cabeceras = partir(lineas[0], sep).map((s) => s.trim());
    const filas = [];
    for (let i = 1; i < lineas.length; i++) {
      if (!lineas[i].trim()) continue;
      const f = partir(lineas[i], sep).map((s) => s.trim());
      while (f.length < cabeceras.length) f.push('');
      filas.push(f);
    }
    return { cabeceras, filas, separador: sep };
  }

  // De una matriz (Excel leído con SheetJS) al mismo formato que leerCSV.
  function desdeMatriz(m) {
    const filas = m.filter((f) => f && f.some((v) => v !== null && v !== undefined && String(v).trim() !== ''));
    if (!filas.length) return { cabeceras: [], filas: [], separador: '' };
    const cabeceras = filas[0].map((v) => String(v === null || v === undefined ? '' : v).trim());
    const cuerpo = filas.slice(1).map((f) => cabeceras.map((_, j) => {
      const v = f[j];
      if (v === null || v === undefined) return '';
      if (v instanceof Date) return v.toISOString().slice(0, 10);
      return String(v).trim();
    }));
    return { cabeceras, filas: cuerpo, separador: '' };
  }

  // ---------- Columnas ----------
  const SINONIMOS = {
    caso: /^(case[ _:]?(id|concept:name)?|caso|id[ _]?caso|n[ºo°]?[ _]?(caso|c[oó]digo)|c[oó]digo|expediente|ticket|pedido|order[ _]?id|id)$/i,
    actividad: /^(activity|actividad|concept:name|estado|state|status|etapa|step|paso|evento|event)$/i,
    fecha: /^(date|fecha|time(stamp)?|time:timestamp|fecha[ _]?evento|datetime|start|inicio)$/i,
  };

  function sugerirColumnas(cabeceras) {
    const m = {};
    for (const k of Object.keys(SINONIMOS)) {
      const i = cabeceras.findIndex((h) => SINONIMOS[k].test(h.trim()));
      m[k] = i >= 0 ? i : -1;
    }
    return m;
  }

  // ---------- Fechas e importes ----------
  // orden: 'dmy' o 'mdy' para fechas con barra o guion que no son ISO.
  function leerFecha(v, orden) {
    if (v === null || v === undefined) return null;
    const s = String(v).trim();
    if (!s) return null;
    let m = /^(\d{4})-(\d{1,2})-(\d{1,2})(?:[T ](\d{1,2}):(\d{2})(?::(\d{2}))?)?/.exec(s);
    if (m) return Date.UTC(+m[1], +m[2] - 1, +m[3], +(m[4] || 0), +(m[5] || 0), +(m[6] || 0));
    m = /^(\d{1,2})[/.-](\d{1,2})[/.-](\d{2,4})(?:[ T](\d{1,2}):(\d{2})(?::(\d{2}))?)?$/.exec(s);
    if (m) {
      let a = +m[1], b = +m[2], y = +m[3];
      if (y < 100) y += 2000;
      const [d, mo] = orden === 'mdy' ? [b, a] : [a, b];
      if (mo < 1 || mo > 12 || d < 1 || d > 31) return null;
      const t = Date.UTC(y, mo - 1, d, +(m[4] || 0), +(m[5] || 0), +(m[6] || 0));
      return new Date(t).getUTCDate() === d ? t : null;
    }
    if (/^\d{5}(\.\d+)?$/.test(s)) { // número de serie de Excel
      const n = +s;
      if (n > 20000 && n < 80000) return Math.round((n - 25569) * DIA);
    }
    return null;
  }

  function leerImporte(v) {
    if (v === null || v === undefined) return null;
    let s = String(v).trim().replace(/[€$£\s\u00a0]/g, '');
    if (!s) return null;
    const coma = s.lastIndexOf(','), punto = s.lastIndexOf('.');
    if (coma > punto) s = s.replace(/\./g, '').replace(',', '.');
    else if (punto > coma && coma >= 0) s = s.replace(/,/g, '');
    if (!/^-?\d+(\.\d+)?$/.test(s)) return null;
    return Math.round(parseFloat(s) * 100); // céntimos
  }

  function isoDia(t) { return t === null ? '' : new Date(t).toISOString().slice(0, 10); }

  // ---------- Calidad del dato ----------
  // Cada control: id, filas afectadas y ejemplos (número de fila del archivo, contando la cabecera como 1).
  function calidad(tabla, cols, opciones) {
    const o = Object.assign({ orden: 'dmy', hoy: Date.now() }, opciones || {});
    const res = {
      Q01: { filas: [], }, // caso vacío
      Q02: { filas: [] }, // actividad vacía
      Q03: { filas: [] }, // fecha vacía o ilegible
      Q04: { filas: [] }, // fecha en el futuro (posterior a hoy)
      Q05: { filas: [] }, // fila repetida (mismo caso, actividad y fecha)
      Q06: { filas: [] }, // evento con fecha anterior al anterior del mismo caso, en el orden del archivo
    };
    const vistos = new Map();
    const ultimo = new Map();
    tabla.filas.forEach((f, i) => {
      const n = i + 2;
      const caso = cols.caso >= 0 ? f[cols.caso] : '';
      const act = cols.actividad >= 0 ? f[cols.actividad] : '';
      const fv = cols.fecha >= 0 ? f[cols.fecha] : '';
      const t = leerFecha(fv, o.orden);
      if (!caso) res.Q01.filas.push(n);
      if (!act) res.Q02.filas.push(n);
      if (t === null) res.Q03.filas.push(n);
      if (t !== null && t > o.hoy) res.Q04.filas.push(n);
      const clave = caso + '\u0000' + act + '\u0000' + fv;
      if (caso && act && t !== null) {
        if (vistos.has(clave)) res.Q05.filas.push(n); else vistos.set(clave, n);
        const u = ultimo.get(caso);
        if (u !== undefined && t < u) res.Q06.filas.push(n);
        if (u === undefined || t > u) ultimo.set(caso, t);
      }
    });
    const lista = Object.keys(res).map((id) => ({ id, filas: res[id].filas.length, ejemplos: res[id].filas.slice(0, 5) }));
    // Filas distintas con al menos un problema: una fila con dos problemas cuenta una vez.
    const unicas = new Set();
    for (const id of Object.keys(res)) for (const n of res[id].filas) unicas.add(n);
    lista.filasAfectadas = unicas.size;
    return lista;
  }

  // ---------- Casos ----------
  // Agrupa eventos válidos por caso, ordenados por fecha (y por orden del archivo si empatan).
  // Ignora los eventos posteriores a la fecha de corte.
  function construirCasos(tabla, cols, opciones) {
    const o = Object.assign({ orden: 'dmy', corte: null }, opciones || {});
    const casos = new Map();
    tabla.filas.forEach((f, i) => {
      const caso = f[cols.caso], act = f[cols.actividad];
      const t = leerFecha(f[cols.fecha], o.orden);
      if (!caso || !act || t === null) return;
      if (o.corte !== null && t > o.corte + DIA - 1) return;
      if (!casos.has(caso)) casos.set(caso, []);
      casos.get(caso).push({ act, t, i });
    });
    const out = [];
    for (const [id, ev] of casos) {
      ev.sort((a, b) => a.t - b.t || a.i - b.i);
      // Quita repeticiones exactas consecutivas (misma actividad y fecha).
      const limpio = ev.filter((e, k) => !(k > 0 && ev[k - 1].act === e.act && ev[k - 1].t === e.t));
      out.push({ id, eventos: limpio.map((e) => ({ act: e.act, t: e.t })) });
    }
    out.sort((a, b) => (a.id < b.id ? -1 : a.id > b.id ? 1 : 0));
    return out;
  }

  // Eventos válidos con fecha posterior al corte: no son errores, quedan fuera del análisis.
  function posterioresAlCorte(tabla, cols, corte, orden) {
    let n = 0;
    for (const f of tabla.filas) {
      const t = leerFecha(f[cols.fecha], orden);
      if (t !== null && t > corte + DIA - 1) n++;
    }
    return n;
  }

  function fechaMaxima(tabla, cols, orden) {
    let m = null;
    for (const f of tabla.filas) {
      const t = leerFecha(f[cols.fecha], orden);
      if (t !== null && (m === null || t > m)) m = t;
    }
    return m;
  }

  function actividades(casos) {
    const c = new Map();
    for (const k of casos) for (const e of k.eventos) c.set(e.act, (c.get(e.act) || 0) + 1);
    return [...c.entries()].sort((a, b) => b[1] - a[1]).map(([act, n]) => ({ act, n }));
  }

  // ---------- Regla de alertas (2026, generalizada) ----------
  // Su regla: primero los estados bloqueados y los cerrados; luego la urgencia por la
  // distancia al plazo de la etapa en curso; si no, seguimiento.
  // regla = { cerradas: [act], bloqueadas: [act], plazo: días, plazos: {act: días}, margen: días }
  const ALERTA = { URG: 'Urgente', BLQ: 'Bloqueado', SEG: 'Seguimiento', OK: 'OK' };
  const PRIORIDAD = { Urgente: 1, Bloqueado: 1, Seguimiento: 2, OK: 4 };

  function alertas(casos, corte, regla) {
    const r = Object.assign({ cerradas: [], bloqueadas: [], plazo: 30, plazos: {}, margen: 10 }, regla || {});
    const cer = new Set(r.cerradas), blq = new Set(r.bloqueadas);
    return casos.map((c) => {
      const u = c.eventos[c.eventos.length - 1];
      const dias = Math.floor((corte - u.t) / DIA);
      const total = Math.floor((corte - c.eventos[0].t) / DIA);
      let alerta, restante = null;
      // La etapa en curso es la del último evento hasta la fecha de corte.
      if (blq.has(u.act)) alerta = ALERTA.BLQ;
      else if (cer.has(u.act)) alerta = ALERTA.OK;
      else {
        const plazo = Object.prototype.hasOwnProperty.call(r.plazos, u.act) ? r.plazos[u.act] : r.plazo;
        restante = plazo - dias;
        alerta = restante <= r.margen ? ALERTA.URG : ALERTA.SEG;
      }
      return { id: c.id, etapa: u.act, desde: u.t, dias, total, eventos: c.eventos.length, restante, alerta, prioridad: PRIORIDAD[alerta] };
    }).sort((a, b) => a.prioridad - b.prioridad || (a.restante === null ? 1 : b.restante === null ? -1 : a.restante - b.restante) || b.dias - a.dias || (a.id < b.id ? -1 : 1));
  }

  function contarAlertas(filas) {
    const c = { Urgente: 0, Bloqueado: 0, Seguimiento: 0, OK: 0 };
    for (const f of filas) c[f.alerta]++;
    return c;
  }

  // ---------- Tiempos entre etapas y variantes ----------
  function percentil(ordenados, p) {
    if (!ordenados.length) return null;
    const x = (ordenados.length - 1) * p, i = Math.floor(x), d = x - i;
    return i + 1 < ordenados.length ? ordenados[i] + d * (ordenados[i + 1] - ordenados[i]) : ordenados[i];
  }

  // Cada paso directo A → B: veces, casos, mediana y percentil 90 en días.
  function transiciones(casos) {
    const m = new Map();
    for (const c of casos) {
      const vistos = new Set();
      for (let k = 1; k < c.eventos.length; k++) {
        const a = c.eventos[k - 1], b = c.eventos[k];
        const clave = a.act + ' → ' + b.act;
        if (!m.has(clave)) m.set(clave, { de: a.act, a: b.act, dias: [], casos: 0 });
        const x = m.get(clave);
        x.dias.push((b.t - a.t) / DIA);
        if (!vistos.has(clave)) { x.casos++; vistos.add(clave); }
      }
    }
    return [...m.values()].map((x) => {
      const s = x.dias.slice().sort((p, q) => p - q);
      const sum = s.reduce((p, q) => p + q, 0);
      return { de: x.de, a: x.a, veces: s.length, casos: x.casos, mediana: percentil(s, 0.5), p90: percentil(s, 0.9), diasTotales: sum };
    }).sort((p, q) => q.diasTotales - p.diasTotales || q.veces - p.veces);
  }

  function variantes(casos, maximo) {
    const m = new Map();
    for (const c of casos) {
      const k = c.eventos.map((e) => e.act).join(' → ');
      m.set(k, (m.get(k) || 0) + 1);
    }
    const lista = [...m.entries()].sort((a, b) => b[1] - a[1] || (a[0] < b[0] ? -1 : 1));
    const n = casos.length || 1;
    return { total: lista.length, top: lista.slice(0, maximo || 10).map(([camino, casos]) => ({ camino, casos, cuota: casos / n })) };
  }

  // ---------- Conciliación ----------
  // A: una fila por clave con un importe esperado. B: movimientos por clave, que se suman.
  // tolerancia en céntimos.
  function conciliar(tablaA, colsA, tablaB, colsB, tolerancia) {
    const tol = tolerancia || 0;
    const A = new Map(), dupA = [], malA = [];
    tablaA.filas.forEach((f, i) => {
      const k = f[colsA.clave];
      const v = leerImporte(f[colsA.importe]);
      if (!k || v === null) { malA.push(i + 2); return; }
      if (A.has(k)) { dupA.push(k); A.get(k).filas++; A.get(k).importe += v; } else A.set(k, { importe: v, filas: 1 });
    });
    const B = new Map(), malB = [];
    tablaB.filas.forEach((f, i) => {
      const k = f[colsB.clave];
      const v = leerImporte(f[colsB.importe]);
      if (!k || v === null) { malB.push(i + 2); return; }
      if (!B.has(k)) B.set(k, { importe: 0, filas: 0 });
      B.get(k).importe += v; B.get(k).filas++;
    });
    const filas = [];
    let cuadra = 0;
    for (const [k, a] of A) {
      const b = B.get(k);
      const sb = b ? b.importe : 0;
      if (a.filas > 1) filas.push({ clave: k, tipo: 'Duplicado en A', a: a.importe, b: sb });
      else if (Math.abs(a.importe - sb) > tol) filas.push({ clave: k, tipo: b ? 'Diferencia de importe' : 'Sin movimientos en B', a: a.importe, b: sb });
      else cuadra++;
    }
    for (const [k, b] of B) if (!A.has(k)) filas.push({ clave: k, tipo: 'Solo en B', a: null, b: b.importe });
    const orden = { 'Duplicado en A': 0, 'Diferencia de importe': 1, 'Sin movimientos en B': 2, 'Solo en B': 3 };
    filas.sort((p, q) => orden[p.tipo] - orden[q.tipo] || (p.clave < q.clave ? -1 : 1));
    return { claves: A.size, cuadra, filas, ilegiblesA: malA.length, ilegiblesB: malB.length };
  }

  // ---------- Exportación ----------
  function aCSV(cabeceras, filas) {
    const esc = (v) => {
      const s = v === null || v === undefined ? '' : String(v);
      return /[",;\n]/.test(s) ? '"' + s.replace(/"/g, '""') + '"' : s;
    };
    return [cabeceras, ...filas].map((f) => f.map(esc).join(',')).join('\n') + '\n';
  }

  const Motor = {
    DIA, ALERTA, PRIORIDAD,
    leerCSV, desdeMatriz, sugerirColumnas, leerFecha, leerImporte, isoDia,
    calidad, construirCasos, posterioresAlCorte, fechaMaxima, actividades,
    alertas, contarAlertas, transiciones, variantes, percentil,
    conciliar, aCSV,
  };
  if (typeof module !== 'undefined' && module.exports) module.exports = Motor;
  else root.Motor = Motor;
})(typeof self !== 'undefined' ? self : this);
