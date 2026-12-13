# -*- coding: utf-8 -*-
"""Ayuda para editar plan.json semana a semana.

  python3 tools/semana.py ver   plan.json 2026-11-09          -> muestra la semana (lunes dado)
  python3 tools/semana.py copiar plan.json 2026-11-09 2026-11-16 -> copia la semana del lunes origen al lunes destino
  python3 tools/semana.py validar plan.json                    -> revisa estructura de todas las sesiones
                                                                  y la ruta de velocidad (regla 12c)

Luego se editan a mano (o con Python) los campos tit/obj/dur y los "d" de cada item.
"""
import json, sys, re, unicodedata, datetime as dt

TIPOS = {'trote','intervalos','ritmo','fondo','pecho','piernas','abd','descanso'}
D = lambda s: dt.date.fromisoformat(s)

def cargar(f): return json.load(open(f, encoding='utf-8'))
def guardar(f, p): json.dump(dict(sorted(p.items())), open(f, 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, indent=1)

NIVEL_CLAVES = {'rpe', 'fcp', 'rod', 'series', 'reps', 'sube'}

def slug(t):
    """Igual que slug() de index.html: minúsculas, sin tildes, guiones, máx. 34."""
    t = unicodedata.normalize('NFD', str(t or '').lower())
    t = ''.join(c for c in t if unicodedata.category(c) != 'Mn')
    return re.sub(r'[^a-z0-9]+', '-', t).strip('-')[:34]

def es_num(v): return isinstance(v, (int, float)) and not isinstance(v, bool)

def validar_nivel(k, s):
    """Campo opcional "nivel": condición para subir de nivel (regla 12b)."""
    n = s.get('nivel'); err = []
    if n is None: return err
    if not isinstance(n, dict) or not n: return [f'{k}: nivel debe ser un objeto con al menos una condición']
    if s.get('t') == 'descanso': err.append(f'{k}: nivel en un día de descanso')
    for c in n:
        if c not in NIVEL_CLAVES: err.append(f'{k}: nivel.{c} no es una clave válida ({", ".join(sorted(NIVEL_CLAVES))})')
    for c, lo, hi in (('rpe', 1, 10), ('fcp', 60, 220), ('rod', 0, 10)):
        if c in n and not (es_num(n[c]) and lo <= n[c] <= hi): err.append(f'{k}: nivel.{c} debe ser un número entre {lo} y {hi}')
    if 'series' in n and n['series'] is not True: err.append(f'{k}: nivel.series solo puede ser true')
    if 'sube' in n and not (isinstance(n['sube'], str) and n['sube'].strip()): err.append(f'{k}: nivel.sube debe ser un texto')
    if 'reps' in n:
        reps = n['reps'] if isinstance(n['reps'], list) else [n['reps']]
        nombres, ids, i = [], [], 0
        for b in s.get('bloques', []):
            for it in b.get('items', []):
                nombres.append(slug(it.get('n'))); ids.append(f"{slug(it.get('n'))}-{i}"); i += 1
        for r in reps:
            if not isinstance(r, dict) or not isinstance(r.get('ej'), str) or not (es_num(r.get('min')) and r['min'] > 0):
                err.append(f'{k}: nivel.reps necesita {{"ej": "<ejercicio>", "min": <número>}}'); continue
            e = slug(r['ej'])
            if not e or not (r['ej'] in ids or any(e in x for x in nombres)):
                err.append(f'{k}: nivel.reps.ej "{r["ej"]}" no coincide con ningún ejercicio del día')
    if s.get('t') in ('pecho', 'abd', 'piernas') and 'fcp' in n: err.append(f'{k}: nivel.fcp en fuerza (ese día no se registra FC prom)')
    if s.get('t') == 'intervalos' and 'fcp' in n: err.append(f'{k}: nivel.fcp en intervalos (ya no se registra FC prom)')
    return err

RUTA = 'ruta_velocidad'
NOTAS_RUTA = {'sube si cumple', 'descarga, misma velocidad', 'mantiene', 'consolida, alarga series'}
SERIES_RE = re.compile(r'^(\d+)\s*[×x]\s*(\d+)\s*m$')

def es_fecha(k):
    try: D(k); return True
    except Exception: return False

def sesiones(p):
    """Solo las claves de fecha: plan.json también trae claves de nivel superior (ruta_velocidad)."""
    return {k: s for k, s in p.items() if k != RUTA}

def validar_ruta(p):
    """Campo opcional "ruta_velocidad" (regla 12c). Devuelve (errores, avisos)."""
    r = p.get(RUTA)
    if r is None: return [], [f'AVISO: falta "{RUTA}" (regla 12c); el tablero usará su cálculo de respaldo']
    if not isinstance(r, dict): return [f'{RUTA}: debe ser un objeto'], []
    err, av = [], []
    if not es_fecha(str(r.get('actualizada'))): err.append(f'{RUTA}.actualizada: fecha AAAA-MM-DD inválida')
    meta, act = r.get('meta_kmh'), r.get('kmh_actual')
    if not (es_num(meta) and 8 <= meta <= 20): err.append(f'{RUTA}.meta_kmh: número entre 8 y 20')
    if not (es_num(act) and 6 <= act <= 20): err.append(f'{RUTA}.kmh_actual: número entre 6 y 20')
    sem = r.get('semanas')
    if not isinstance(sem, list) or not sem: return err + [f'{RUTA}.semanas: lista con al menos una semana'], av
    ud = r.get('ultima_descarga')
    if ud is None: av.append(f'AVISO {RUTA}: falta "ultima_descarga" (regla 12c); no se puede revisar el ciclo de descarga')
    elif not es_fecha(str(ud)): err.append(f'{RUTA}.ultima_descarga: fecha AAAA-MM-DD inválida'); ud = None
    else:
        ud = D(ud)
        if ud.weekday() != 0: err.append(f'{RUTA}.ultima_descarga: {ud} no es lunes')
    cargadas = None   # semanas cargadas desde la última descarga dentro de la ruta (antes de la primera, desconocido)
    prev_f, prev_v, prev_d = None, act if es_num(act) else None, None
    for i, w in enumerate(sem):
        tag = f'{RUTA}.semanas[{i}]'
        if not isinstance(w, dict): err.append(f'{tag}: debe ser un objeto'); continue
        f, v, nota = w.get('lunes'), w.get('kmh'), w.get('nota')
        if not es_fecha(str(f)): err.append(f'{tag}.lunes: fecha inválida'); f = None
        else:
            f = D(f)
            if f.weekday() != 0: err.append(f'{tag}.lunes: {f} no es lunes')
            if prev_f and f <= prev_f: err.append(f'{tag}.lunes: {f} no va después de {prev_f}')
            elif prev_f and (f - prev_f).days != 7: av.append(f'AVISO {tag}: salta de {prev_f} a {f} (no es la semana siguiente)')
        if i == 0 and f and isinstance(ud, dt.date) and ud >= f: err.append(f'{tag}: la ruta empieza el {f}, no después de la última descarga {ud}')
        se = w.get('series')
        m = SERIES_RE.match(str(se).strip()) if se is not None else None
        if se is None: av.append(f'AVISO {tag}: falta "series" (p. ej. "5×400 m", regla 12c)')
        elif not m: err.append(f'{tag}.series: «{se}» no tiene la forma "5×400 m"')
        else:
            dist = int(m.group(2))
            if nota == 'consolida, alarga series' and prev_d is not None and dist <= prev_d:
                err.append(f'{tag}: dice «consolida, alarga series» pero la serie no es más larga que la anterior ({prev_d} m)')
            if nota != 'descarga, misma velocidad': prev_d = dist
        if nota == 'descarga, misma velocidad':
            if cargadas is not None and cargadas < 3: av.append(f'AVISO {tag}: descarga tras solo {cargadas} semanas cargadas (regla 10: cada 4.ª)')
            cargadas = 0
        elif cargadas is not None:
            cargadas += 1
            if cargadas > 3: av.append(f'AVISO {tag}: {cargadas} semanas cargadas seguidas sin descarga (regla 10)')
        if not (isinstance(nota, str) and nota.strip()): err.append(f'{tag}.nota: falta el texto')
        elif nota not in NOTAS_RUTA: av.append(f'AVISO {tag}: nota «{nota}» no es una de las estándar ({"; ".join(sorted(NOTAS_RUTA))})')
        if not (es_num(v) and 6 <= v <= 20): err.append(f'{tag}.kmh: número entre 6 y 20'); v = None
        elif prev_v is not None:
            d = round(v - prev_v, 2)
            if d > 0.3 + 1e-9: err.append(f'{tag}: salto de {d:g} km/h (máximo 0,3 por semana, regla 3)')
            if d < 0 and nota in NOTAS_RUTA: err.append(f'{tag}: baja la velocidad sin una nota que lo explique')
            if nota == 'sube si cumple' and d <= 0: err.append(f'{tag}: dice «sube si cumple» pero no sube')
            if nota in ('mantiene', 'descarga, misma velocidad', 'consolida, alarga series') and d != 0: err.append(f'{tag}: dice «{nota}» pero cambia la velocidad')
        prev_f = f or prev_f
        prev_v = v if v is not None else prev_v
    fp = r.get('fecha_prueba')
    if fp is not None:
        if not re.match(r'^\d{4}-\d{2}$', str(fp)): err.append(f'{RUTA}.fecha_prueba: debe ser AAAA-MM')
        elif prev_f and prev_f >= D(f'{fp}-01'): av.append(f'AVISO {RUTA}: llega a la meta el {prev_f}, no antes del mes de la prueba ({fp})')
    if es_num(meta) and prev_v is not None and prev_v < meta - 1e-9:
        err.append(f'{RUTA}: termina en {prev_v:g} km/h, no llega a la meta de {meta:g}')
    return err, av

def avisos(p):
    """Advertencias (no errores): el primer tip «Para subir de nivel…» y "nivel" van juntos (regla 12b)."""
    av = []
    for k, s in sorted(sesiones(p).items()):
        if s.get('t') == 'descanso': continue
        tip = str((s.get('tips') or [''])[0]).strip().lower().startswith('para subir de nivel')
        if tip and not s.get('nivel'): av.append(f'AVISO {k}: el primer tip dice «Para subir de nivel…» pero la sesión no tiene "nivel"')
        if s.get('nivel') and not tip: av.append(f'AVISO {k}: tiene "nivel" pero el primer tip no empieza con «Para subir de nivel…»')
    return av

def validar(p):
    err = []
    for k, s in sesiones(p).items():
        try: D(k)
        except Exception: err.append(f'{k}: fecha inválida')
        for c in ('t', 'ic', 'tit', 'dur', 'obj'):
            if c not in s: err.append(f'{k}: falta {c}')
        if s.get('t') not in TIPOS: err.append(f'{k}: tipo {s.get("t")} no válido')
        if s.get('t') != 'descanso' and not s.get('bloques'): err.append(f'{k}: sin bloques')
        for b in s.get('bloques', []):
            if 'f' not in b or 'items' not in b: err.append(f'{k}: bloque mal formado')
            for it in b.get('items', []):
                if 'n' not in it or 'd' not in it: err.append(f'{k}: item sin n/d')
        err += validar_nivel(k, s)
    return err

if __name__ == '__main__':
    cmd, f = sys.argv[1], sys.argv[2]; p = cargar(f)
    if cmd == 'ver':
        l = D(sys.argv[3])
        for i in range(7):
            k = (l + dt.timedelta(i)).isoformat(); s = p.get(k)
            print(k, '—' if not s else f"[{s['t']}] {s['tit']} · {s['obj']}")
            for b in (s or {}).get('bloques', []):
                for it in b['items']: print('     ', b['f'], '|', it['n'], '|', it['d'])
    elif cmd == 'copiar':
        o, d = D(sys.argv[3]), D(sys.argv[4])
        for i in range(7):
            ko = (o + dt.timedelta(i)).isoformat(); kd = (d + dt.timedelta(i)).isoformat()
            if ko in p: p[kd] = json.loads(json.dumps(p[ko]))
        guardar(f, p); print('copiada', o, '->', d)
    elif cmd == 'validar':
        e = validar(p); a = avisos(p)
        er, ar = validar_ruta(p); e += er; a += ar
        if a: print('\n'.join(a))
        print('OK' if not e else '\n'.join(e)); sys.exit(1 if e else 0)
