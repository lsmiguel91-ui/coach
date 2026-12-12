# -*- coding: utf-8 -*-
"""Ayuda para editar plan.json semana a semana.

  python3 tools/semana.py ver   plan.json 2026-11-09          -> muestra la semana (lunes dado)
  python3 tools/semana.py copiar plan.json 2026-11-09 2026-11-16 -> copia la semana del lunes origen al lunes destino
  python3 tools/semana.py validar plan.json                    -> revisa estructura de todas las sesiones

Luego se editan a mano (o con Python) los campos tit/obj/dur y los "d" de cada item.
"""
import json, sys, re, unicodedata, datetime as dt

TIPOS = {'trote','intervalos','ritmo','fondo','pecho','piernas','abd','descanso'}
D = lambda s: dt.date.fromisoformat(s)

def cargar(f): return json.load(open(f, encoding='utf-8'))
def guardar(f, p): json.dump(dict(sorted(p.items())), open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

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

def avisos(p):
    """Advertencias (no errores): el primer tip «Para subir de nivel…» y "nivel" van juntos (regla 12b)."""
    av = []
    for k, s in sorted(p.items()):
        if s.get('t') == 'descanso': continue
        tip = str((s.get('tips') or [''])[0]).strip().lower().startswith('para subir de nivel')
        if tip and not s.get('nivel'): av.append(f'AVISO {k}: el primer tip dice «Para subir de nivel…» pero la sesión no tiene "nivel"')
        if s.get('nivel') and not tip: av.append(f'AVISO {k}: tiene "nivel" pero el primer tip no empieza con «Para subir de nivel…»')
    return av

def validar(p):
    err = []
    for k, s in p.items():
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
        if a: print('\n'.join(a))
        print('OK' if not e else '\n'.join(e)); sys.exit(1 if e else 0)
