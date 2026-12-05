import random
import re
from datetime import date, timedelta

import streamlit as st

DIAS = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"]
EQUIPO = ["barra", "paralelas", "trx", "mancuernas", "kettlebell", "maquina", "bandas", "cajon", "rueda", "cancha", "ancla", "agarre_neutro", "barra_olimpica", "rack", "lastre", "discos", "banco"]
ORDEN = ["tiron", "empuje", "pierna"]  # en empate gana el primero: tracción es la prioridad
TIPO_MAP = {"tiron": "tiron", "habilidades_empuje": "empuje", "piernas_velocidad": "pierna"}
CASA = {"mancuernas", "bandas", "cajon", "cancha", "trx", "rueda", "maquina", "kettlebell", "ancla", "barra_olimpica", "rack", "lastre", "discos", "banco"}
PLAZA = {"barra", "paralelas", "bandas", "agarre_neutro", "lastre", "cancha"}
EQ_TIPO = {"pierna": CASA, "empuje": PLAZA, "tiron": PLAZA}  # pierna en casa; empuje y tirón en la plaza
GYM = {"maquina", "mancuernas", "bandas", "rueda", "cajon", "barra_olimpica", "banco", "rack", "discos", "trx", "kettlebell", "lastre"}
ZONAS = {"Tren superior": {"empuje", "tiron", "hombro", "habilidad"}, "Piernas": {"piernas", "velocidad"}, "Core": {"core"}}
INF = ("sentadilla profunda", "tobillo", "estocada", "isquio", "apertura", "hip cars", "ankle cars", "90/90", "cossack hold", "tibial", "pancake")
SUP = ("escapular", "rotacion", "bear", "shoulder cars", "muneca")
POST = ("peso muerto", "puente", "curl femoral", "hip thrust", "buenos dias", "bisagra", "isquios", "nordic curl")
QUAD = ("sissy", "atg", "shrimp", "step down", "skater", "hindu", "wall sit", "sentadilla en pared", "cossack", "curl nordico inverso", "aterrizaje")
# Cadenas de progresión: cada ejercicio es una variante más difícil del anterior
CADENAS = {
    "dominada": ["Dominada negativa", "Dominada estricta", "Dominada pecho a barra", "Dominada explosiva", "Transicion muscle-up", "Muscle-up"],
    "fondo": ["Fondos entre sillas", "Fondo en paralelas", "Fondo en paralelas con lastre", "Fondo en barra recta"],
    "flexion": ["Flexion", "Flexion declinada", "Flexion diamante", "Flexion pseudo planche", "Flexion arquero", "Flexion explosiva"],
    "lsit": ["Elevacion de piernas sentado", "L-sit con rodillas flexionadas", "L-sit", "L-sit a tuck planche"],
    "unilateral": ["Step down con cajon", "ATG split squat", "Sentadilla bulgara con mancuernas", "Sentadilla bulgara con lastre", "Pistol asistida en TRX", "Pistol squat", "Shrimp squat"],
    "sentadilla": ["Sentadilla goblet con kettlebell", "Sentadilla frontal con barra", "Sentadilla trasera con barra"],
    "cadera": ["Peso muerto rumano con mancuernas", "Peso muerto rumano con barra", "Peso muerto con barra"],
    "bisagra": ["Buenos dias", "Puente de gluteo a una pierna", "Peso muerto rumano a una pierna", "Caminata de isquios (walkouts)", "Nordic curl"],
}
INICIO = {"dominada": "Dominada estricta", "fondo": "Fondo en paralelas", "flexion": "Flexion declinada",
          "lsit": "L-sit con rodillas flexionadas", "unilateral": "Sentadilla bulgara con mancuernas", "bisagra": "Puente de gluteo a una pierna",
          "sentadilla": "Sentadilla frontal con barra", "cadera": "Peso muerto rumano con barra"}
FUERZA = {"dominada", "fondo", "unilateral", "sentadilla", "cadera"}  # se tratan como ejercicio pesado: solo, 4 series, 90-120 s
FAM_DE = {n: f for f, ns in CADENAS.items() for n in ns}
PIERNA_B = [("piernas", None, 2, ("salto", "tiron alto")), ("velocidad", None, 1, ("en el lugar",)), ("@cadera",), ("@bisagra",),
            ("piernas", None, 1, ("extension",)), ("core", None, 1, None),
            ("piernas", False, 1, QUAD), ("core", None, 1, None), ("movilidad", None, 1, INF)]  # variante B (dominante de cadera)
PLANTILLAS = {
    # pierna de atleta, variante A (dominante de rodilla): pliometría, velocidad estática, sentadilla, unilateral, extensión y cadena posterior
    "pierna": [("piernas", None, 2, ("salto", "tiron alto")), ("velocidad", None, 1, ("en el lugar",)), ("@sentadilla",), ("@unilateral",),
               ("piernas", None, 1, ("extension",)), ("core", None, 1, None),
               ("@bisagra",), ("core", None, 1, None), ("movilidad", None, 1, INF)],
    "empuje": [("@fondo",), ("tiron", True, 1, ("dominada estricta",)),
               ("@flexion",), ("piernas", None, 1, ("sentadilla",)),
               ("empuje", False, 1, None), ("piernas", None, 1, ("sentadilla",)),
               ("core", None, 1, None), ("@lsit",), ("movilidad", None, 1, SUP)],
    "tiron": [("habilidad", None, 1, ("muscle", "transicion")), ("@dominada",),
              ("tiron", None, 1, ("remo",)), ("piernas", None, 1, ("sentadilla",)),
              ("tiron", False, 1, ("chin-up", "agarre")), ("piernas", None, 1, ("sentadilla",)),
              ("core", None, 1, None), ("movilidad", None, 1, SUP)],
}
TITULOS = {"pierna": "PIERNA + VELOCIDAD", "empuje": "EMPUJE + HABILIDADES", "tiron": "TRACCIÓN + HABILIDADES"}
LUGAR_DEFECTO = {"pierna": "casa", "empuje": "plaza", "tiron": "plaza"}
TITULOS_CASA = {"tiron": "TRACCIÓN · GIMNASIO", "empuje": "EMPUJE · GIMNASIO"}  # en casa el día es de gimnasio; en la plaza, de calistenia


# ---------- utilidades ----------
def elegir(ej, slot, equipo, nmax, rng, usados, sin_saltos=False, liviano=False):
    cat, fijo, n, kw = slot
    c = [e for e in ej if e["categoria"] == cat and set(e["equipo"]) <= equipo and e["nivel"] <= nmax and e["nombre"] not in usados]
    if fijo is not None:
        c = [e for e in c if e["es_fijo"] == fijo]
    if kw:
        c = [e for e in c if any(k in e["nombre"].lower() for k in kw)]
    if liviano:  # sentadilla de relleno en días de tren superior: sin cargas pesadas
        c = [e for e in c if not e["es_fijo"] and not any(k in e["nombre"].lower() for k in ("bulgara", "goblet", "con barra"))]
    if sin_saltos and not (kw and "salto" in kw):
        c = [e for e in c if "salto" not in e["nombre"].lower()]
    rng.shuffle(c)
    return c[:n]


def series_de(e):
    return max(2, _series_base(e) + e.get("_extra", 0))  # _extra: -1 suave, +1 fuerte


def _series_base(e):
    if e.get("_plio") or e.get("_liviana"):
        return 2
    c = e["categoria"]
    if c == "velocidad":
        return 4
    if c == "habilidad":
        return 6
    if c in ("movilidad", "recuperacion"):
        return 2
    return 4 if e["es_fijo"] else 3


def rango(e):
    """Reglas por objetivo: fuerza 4-8 reps, accesorio 8-15, habilidad 20-30 s, movilidad 30-60 s."""
    m = e["objetivo_max"] or 10
    seg = e["tipo_medida"] == "segundos"
    if e["tipo_medida"] == "metros":
        return f"{m} m"
    if e["categoria"] == "velocidad" and seg:
        return f"{m} s"
    if e.get("_liviana"):
        return "3-4 reps (deja 2 en reserva)"
    if e.get("_plio"):
        return f"{max(m - 2, 3)}-{m} reps"
    if e["categoria"] == "habilidad":
        if seg:
            hi = min(m, 30)
            return f"{max(hi - 10, 10)}-{hi} s"
        return f"{max(m - 2, 1)}-{m} reps"
    if e["categoria"] == "movilidad":
        return f"{max(m - 30, 30)}-{m} s" if seg else f"{m} reps"
    if e["es_fijo"] and not seg:
        hi = min(m, 8)
        return f"{min(4, hi)}-{hi} reps"
    if seg:
        return f"{max(m - 10, 10)}-{m} s"
    return f"8-{min(m, 15)} reps" if m >= 10 else f"{max(m - 3, 3)}-{m} reps"


def presc(e, s):
    if e["categoria"] == "habilidad" and e["tipo_medida"] == "segundos":
        return f"{s} intentos de {rango(e)}"
    return f"{s} x {rango(e)}"


def descanso(e):
    if e["categoria"] == "habilidad":
        return "30-60 s"
    return f"{e['seg_descanso']} s"


def minutos(e):
    d = 45 if e["categoria"] == "habilidad" else e["seg_descanso"]
    return series_de(e) * (e["seg_trabajo"] + d) / 60


def linea(i, e, s):
    meta = f"\n   Meta: 3 o más series de {techo(e)} en dos sesiones seguidas y pasas a {e['_sig']}" if e.get("_sig") else ""
    return f"{i}) {e['nombre']}: {presc(e, s)} · descanso {descanso(e)}\n   Técnica: {e['notas_tecnicas']}{meta}"


def ultimos(hist):
    ult = {}
    for h in hist:
        t = TIPO_MAP.get(h["tipo_dia"])
        f = date.fromisoformat(h["fecha"])
        if t and (t not in ult or f > ult[t]):
            ult[t] = f
    return ult


@st.cache_data(ttl=60)
def cargar_hist(_cli, hoy):
    desde = str(hoy - timedelta(days=14))
    return _cli.table("sesiones").select("fecha,tipo_dia").gte("fecha", desde).execute().data


# ---------- semana ----------
def asignar(fechas, hist):
    ult, res = ultimos(hist), {}
    for f in sorted(fechas):
        pri = {t: ((f - ult[t]).days if t in ult else 99) for t in ORDEN}
        t = max(ORDEN, key=lambda x: (pri[x], -ORDEN.index(x)))
        res[f] = (t, pri[t])
        ult[t] = f
    return res


def techo(e):
    """Tope del rango de repeticiones o segundos del ejercicio (lo que hay que lograr para subir de nivel)."""
    return int(re.findall(r"\d+", rango(e))[-1])


def actual(fam, ej, eq, dom):
    """Ejercicio en el que estás en esa cadena: parte del inicio y sube cuando dominas el actual."""
    por = {e["nombre"]: e for e in ej}
    nombres = CADENAS[fam]
    idx = nombres.index(INICIO[fam]) if INICIO[fam] in nombres else 0
    while idx + 1 < len(nombres) and nombres[idx] in dom:
        idx += 1
    while idx >= 0 and not (nombres[idx] in por and set(por[nombres[idx]]["equipo"]) <= eq):
        idx -= 1  # si falta el implemento o el ejercicio está excluido, baja un nivel; nunca sube por filtros
    if idx < 0:
        return None
    e = dict(por[nombres[idx]], es_fijo=True) if fam in FUERZA else dict(por[nombres[idx]])
    if idx + 1 < len(nombres) and nombres[idx + 1] in por:
        e["_sig"] = nombres[idx + 1]
    return e


def dominados(logs, ej):
    """Ejercicios dominados: en sus dos últimas sesiones, 3 o más series, todas en el tope del rango."""
    por_id = {e["id"]: e for e in ej}
    ses = {}
    for r in logs:
        v = r["segundos"] if r["segundos"] is not None else r["reps"]
        if v is not None:
            ses.setdefault(r["ejercicio_id"], {}).setdefault(r["sesion_id"], []).append(v)
    dom = set()
    for eid, por_ses in ses.items():
        e = por_id.get(eid)
        if not e or e["nombre"] not in FAM_DE:
            continue
        t = techo(dict(e, es_fijo=True) if FAM_DE[e["nombre"]] in FUERZA else e)
        ult = sorted(por_ses, reverse=True)[:2]
        if len(ult) == 2 and all(len(por_ses[x]) >= 3 and min(por_ses[x]) >= t for x in ult):
            dom.add(e["nombre"])
    return dom


@st.cache_data(ttl=60)
def cargar_logs(_cli, hoy):
    try:
        return _cli.table("series_log").select("ejercicio_id,reps,segundos,sesion_id").order("sesion_id", desc=True).limit(1500).execute().data
    except Exception:
        return []


def tiempo(lista):
    """Minutos reales de la sesión: 5 de calentamiento + bloques, con el descanso compartido en las biseries."""
    plio = [e for e in lista if e.get("_plio")]
    movs = [e for e in lista if e["categoria"] == "movilidad" and not e.get("_plio")]
    cuerpo = [e for e in lista if not e.get("_plio") and e["categoria"] != "movilidad"]
    t = 5 + sum(minutos(e) for e in plio + movs)
    i = 0
    while i < len(cuerpo):
        e = cuerpo[i]
        sig = cuerpo[i + 1] if i + 1 < len(cuerpo) else None
        if sig and puede_par(e) and puede_par(sig):
            t += min(series_de(e), series_de(sig)) * (e["seg_trabajo"] + sig["seg_trabajo"] + min(e["seg_descanso"], sig["seg_descanso"], 60)) / 60
            i += 2
        else:
            t += minutos(e)
            i += 1
    return t


CALENT = {
    "pierna": "Calentamiento (5 min): sentadilla profunda sostenida 1 min · movilidad de tobillo 10 por lado · Cossack squat 8 por lado · saltos suaves 30 s · balanceo de piernas 10 por lado",
    "empuje": "Calentamiento (5 min): rotaciones de hombros x10 · flexiones escapulares x10 · escapulares colgado en la barra x8 · colgarse 20 s",
    "tiron": "Calentamiento (5 min): rotaciones de hombros x10 · flexiones escapulares x10 · escapulares colgado en la barra x8 · colgarse 20 s",
}


EXTRAS = {
    "pierna": [("piernas", False, 1, QUAD), ("core", None, 1, None)],
    "empuje": [("empuje", False, 1, None), ("core", None, 1, None), ("hombro", None, 1, None)],
    "tiron": [("tiron", False, 1, None), ("hombro", None, 1, None), ("core", None, 1, None)],
}


def lugar_de(tipo, lugar):
    return lugar if lugar in ("casa", "plaza") else LUGAR_DEFECTO[tipo]


def armar_dia(ej, tipo, equipo, nmax, rng, tope, dom=frozenset(), lugar=None):
    lug = lugar_de(tipo, lugar)
    eq = set(equipo) & (CASA if lug == "casa" else PLAZA)
    usados, lista = set(), []
    slots = PIERNA_B if tipo == "pierna" and rng.random() < 0.5 else PLANTILLAS[tipo]
    for slot in slots:
        if tipo == "pierna" and lug == "plaza" and slot[0] == "velocidad":
            slot = ("velocidad", None, 1, ("sprint", "salida", "skipping"))  # en la plaza hay cancha: velocidad real
        if slot[0].startswith("@"):
            e = actual(slot[0][1:], ej, eq, dom)
            if e and e["nombre"] not in usados:
                usados.add(e["nombre"])
                lista.append(e)
            continue
        plio = tipo == "pierna" and bool(slot[3]) and "salto" in slot[3]
        liviana = tipo == "empuje" and slot[0] == "tiron"
        for e in elegir(ej, slot, eq, nmax, rng, usados, True, tipo != "pierna" and slot[0] == "piernas"):
            usados.add(e["nombre"])
            lista.append(dict(e, _plio=plio) if plio else (dict(e, _liviana=True) if liviana else e))
    def intocable(e):  # lo que no se recorta: fuerza principal, extensión de cuádriceps y, con tiempo, pliometría y habilidades
        return e["es_fijo"] or "extension" in e["nombre"].lower() or (tipo == "pierna" and e["categoria"] == "piernas" and any(k in e["nombre"].lower() for k in POST)) or (tope >= 30 and (e.get("_plio") or e["categoria"] in ("habilidad", "movilidad")))

    while tiempo(lista) > tope and len(lista) > 2:
        cand = [e for e in lista if not intocable(e)]
        if not cand:
            break
        lista.remove(cand[-1])
    for slot in EXTRAS[tipo] * 2:  # si sobra tiempo (descansos cortos), suma ejercicios
        if tope - tiempo(lista) < 4:
            break
        for e in elegir(ej, slot, eq, nmax, rng, usados, True):
            lista.append(e)
            if tiempo(lista) > tope:
                lista.pop()
            else:
                usados.add(e["nombre"])
    return lista, round(tiempo(lista))


def puede_par(e):
    return e["seg_descanso"] <= 60 and e["categoria"] != "habilidad" and not e["es_fijo"]


CALENT["gym"] = "Calentamiento (5 min): movilidad general de cadera y hombros + 2 series suaves del primer ejercicio"
CALENT_CASA_SUP = "Calentamiento (5 min): rotaciones de hombros x10 · flexiones escapulares x10 · círculos de muñecas · gato-vaca x8"


def texto_dia(titulo, tipo, lista, total, nota, lug="plaza"):
    cal = CALENT_CASA_SUP if tipo in ("empuje", "tiron") and lug == "casa" else CALENT[tipo]
    out = [f"{titulo} (≈ {total} min) {nota}", cal]
    plio = [e for e in lista if e.get("_plio")]
    movs = [e for e in lista if e["categoria"] == "movilidad" and not e.get("_plio")]
    lista = [e for e in lista if not e.get("_plio") and e["categoria"] != "movilidad"]
    if plio:
        out.append("Activación pliométrica (antes de lo pesado, máxima intención, sin llegar a cansarte):")
        out += [f"   - {e['nombre']}: {presc(e, 2)} · descanso {descanso(e)} · {e['notas_tecnicas']}" for e in plio]
    i, n = 0, 1
    while i < len(lista):
        e = lista[i]
        sig = lista[i + 1] if i + 1 < len(lista) else None
        if sig and puede_par(e) and puede_par(sig):
            s = min(series_de(e), series_de(sig))
            r = min(e["seg_descanso"], sig["seg_descanso"], 60)
            out.append(f"{n}) Biserie x{s}: {e['nombre']} ({rango(e)}) + {sig['nombre']} ({rango(sig)}) · descanso {r} s")
            out.append(f"   Técnica: {e['notas_tecnicas']} / {sig['notas_tecnicas']}")
            i += 2
        else:
            out.append(linea(n, e, series_de(e)))
            i += 1
        n += 1
    if movs:
        out.append("Movilidad final (3-5 min):")
        out += [f"   - {e['nombre']}: {presc(e, series_de(e))} · {e['notas_tecnicas']}" for e in movs]
    return "\n".join(out)


def bloque_dia(ej, f, tipo, nota, equipo, nmax, tope, dom, rng, lugar=None):
    lug = lugar_de(tipo, lugar)
    if lug == "casa" and tipo in ("tiron", "empuje"):  # en casa: día de gimnasio (máquina, barra, mancuernas, TRX, bandas)
        lista = armar_gym(ej, {"tiron": "Espalda y bíceps", "empuje": "Pecho y tríceps"}[tipo], tope, set(equipo) & CASA, nmax)
        titulo = f"{DIAS[f.weekday()].upper()} {f.strftime('%d/%m')} · {TITULOS_CASA[tipo]} (en casa)"
        t = texto_dia(titulo, "gym", lista, round(tiempo(lista)), nota, lug)
        if len(lista) < 4:
            t += "\nAviso: hay pocos ejercicios de gimnasio compatibles con tu equipo. Marca más implementos en tus ajustes."
        elif tope - tiempo(lista) >= 8:
            t += f"\nAviso: con tu equipo solo alcanzó para ≈{round(tiempo(lista))} min de los {tope}."
        return t
    lista, total = armar_dia(ej, tipo, equipo, nmax, rng, tope, dom, lug)
    titulo = f"{DIAS[f.weekday()].upper()} {f.strftime('%d/%m')} · {TITULOS[tipo]} ({'en casa' if lug == 'casa' else 'plaza'})"
    t = texto_dia(titulo, tipo, lista, total, nota, lug)
    if lug == "plaza" and tipo != "pierna" and tope - total >= 3:
        t += f"\nCancha: al terminar, corre en la cancha unos {tope - total} min (trote continuo o piques) hasta completar {tope} min."
    if len(lista) < 4:
        t += "\nAviso: hay pocos ejercicios compatibles con el equipo de este día. Marca más implementos o cambia el lugar."
    return t


def generar_plan(ej, fechas, hist, equipo, nmax, semilla, tope=40, dom=frozenset(), lugares=None):
    rng = random.Random(semilla)
    bloques = []
    for f, (tipo, dias) in asignar(fechas, hist).items():
        nota = f"· hace {dias} días que no lo trabajas" if dias < 99 else "· sin registros recientes de este día"
        bloques.append(bloque_dia(ej, f, tipo, nota, equipo, nmax, tope, dom, rng, (lugares or {}).get(f)))
    return "\n\n".join(bloques)


def info_bloque(b, lunes):
    """Saca la fecha y el tipo de día desde el encabezado del bloque guardado."""
    cab = b.split("\n", 1)[0]
    m = re.search(r"(\d{2})/(\d{2})", cab)
    tipo = next((t for d in (TITULOS, TITULOS_CASA) for t, tit in d.items() if tit in cab), None)
    if not m or not tipo:
        return None, None
    f = date(lunes.year, int(m.group(2)), int(m.group(1)))
    if (f - lunes).days < -3:  # semana que cruza de diciembre a enero
        f = f.replace(year=lunes.year + 1)
    return f, tipo


# ---------- adicional ----------
def carga_alta(hist, hoy, energia, dolor):
    recientes = [h for h in hist if (hoy - date.fromisoformat(h["fecha"])).days <= 3]
    return energia <= 2 or dolor >= 4 or len(recientes) >= 3


def pick(base, cats, n, rng, usados, solo_reps=False):
    c = [e for e in base if e["categoria"] in cats and e["nombre"] not in usados and (not solo_reps or e["tipo_medida"] == "reps")]
    rng.shuffle(c)
    sel = c[:n]
    usados.update(e["nombre"] for e in sel)
    return sel


ZONA_KW = {"tiron": ("dorsal", "antebrazo", "biceps", "colgado", "hombro"),
           "empuje": ("pecho", "triceps", "hombro", "muneca", "antebrazo"),
           "pierna": ("estocada", "paloma", "isquios", "cuadriceps", "gemelos", "aductores", "figura 4", "mariposa")}
ZONA_NOM = {"tiron": "espalda y brazos", "empuje": "pecho y hombros", "pierna": "piernas y cadera"}


def recuperacion(ej, mins, hist, hoy, equipo):
    """Yoga y estiramientos para soltar: respiración, flujo de columna, foco en lo último que entrenaste y relajación final."""
    rng = random.Random()
    base = [e for e in ej if e["categoria"] == "recuperacion" and set(e["equipo"]) <= set(equipo)]
    if not base:
        return "No hay ejercicios de recuperación en el catálogo."

    def por(claves):
        c = [e for e in base if any(k in e["nombre"].lower() for k in claves)]
        rng.shuffle(c)
        return c

    ult = ultimos(hist)
    zona = min(ult, key=lambda t: hoy - ult[t]) if ult else None
    n = max(3, min(12, (mins - 4) // 2))  # cada estiramiento bilateral ronda los 1,7 min
    foco = por(ZONA_KW[zona]) if zona else []
    gen = por(("perro boca abajo", "torsion", "cobra", "mariposa", "figura 4", "paloma", "estocada"))
    cuerpo = foco[:max(n - 2, 1)]
    cuerpo += [e for e in gen if e not in cuerpo][:n - len(cuerpo)]
    inicio = por(("respiracion",))[:1] + por(("gato-vaca",))[:1] + por(("nino",))[:1]
    cierre = por(("piernas en la pared", "savasana"))[:1]
    lista = inicio + cuerpo + cierre
    out = [f"ADICIONAL RECUPERACIÓN · {mins} min · foco: {ZONA_NOM[zona] if zona else 'cuerpo completo'}",
           "Respira lento y estira hasta una tensión moderada, sin dolor. Si el ejercicio dice \"por lado\", haz el tiempo en cada lado."]
    out += [f"{i}) {e['nombre']}: {presc(e, series_de(e)) if e['tipo_medida'] == 'reps' else rango(e)}\n   {e['notas_tecnicas']}" for i, e in enumerate(lista, 1)]
    return "\n".join(out)


def recomendar(ej, mins, energia, dolor, zonas, hist, equipo, hoy, modo="auto"):
    rng, usados = random.Random(), set()
    excl = set().union(*[ZONAS[z] for z in zonas]) if zonas else set()
    base = [e for e in ej if e["categoria"] not in excl and set(e["equipo"]) <= set(equipo) and e["nivel"] <= 2]
    if modo == "pino":
        por = {e["nombre"]: e for e in base}
        lista = [por[n] for n in ("Shoulder taps en plancha", "Wall walk", "Handstand en pared") if n in por]
        if not lista:
            return "No encontré ejercicios de parada de manos compatibles con tu equipo y tus molestias."
        cuerpo = ["Calentamiento (3 min): círculos de muñecas, apoyos de palma, hombros y flexiones escapulares x10",
                  "Necesitas una pared libre. Si pierdes la técnica, termina el bloque."]
        cuerpo += [linea(i, e, 4) for i, e in enumerate(lista, 1)]
        return "ADICIONAL PARADA DE MANOS · ≈ 15 min (en casa, junto a una pared)\n" + "\n".join(cuerpo)
    if carga_alta(hist, hoy, energia, dolor):
        return recuperacion(ej, 15, hist, hoy, equipo)
    elif mins <= 25:
        lista = pick(base, ["piernas"], 1, rng, usados, True) + pick(base, ["empuje", "tiron"], 1, rng, usados, True) + pick(base, ["core"], 1, rng, usados, True)
        dur = 15 if mins < 20 else 20
        rp = lambda e: max(round((e["objetivo_max"] or 10) * 0.6), 5)
        if rng.random() < 0.5:
            titulo = f"ADICIONAL EMOM · {dur} min"
            cuerpo = ["Cada minuto empiezas una serie; lo que sobre del minuto es descanso."]
            cuerpo += [f"Min {i}: {e['nombre']} x {rp(e)}" for i, e in enumerate(lista, 1)]
            cuerpo.append(f"Repite el ciclo de {len(lista)} minutos hasta completar {dur} min.")
        else:
            titulo = f"ADICIONAL AMRAP · {dur} min"
            cuerpo = [f"Tantas rondas como puedas en {dur} min, sin descanso fijo:"]
            cuerpo += [f"- {e['nombre']} x {rp(e)}" for e in lista]
            cuerpo.append("Anota cuántas rondas hiciste para superarlas la próxima vez.")
        cuerpo += [f"Técnica {e['nombre']}: {e['notas_tecnicas']}" for e in lista]
    else:
        ult = ultimos(hist)
        tipo = max(ORDEN, key=lambda t: ((hoy - ult[t]).days if t in ult else 99, -ORDEN.index(t)))
        focos = {"tiron": (["tiron"], ["hombro"], "espalda y bíceps"), "empuje": (["empuje"], ["hombro"], "pecho y tríceps"), "pierna": (["piernas"], ["core"], "pierna")}
        main, sec, nombre = focos[tipo]
        gbase = [e for e in base if e["equipo"] and set(e["equipo"]) <= GYM]
        pref = [e for e in gbase if "barra_olimpica" in e["equipo"]]  # con barra disponible, se prefieren los levantamientos con barra

        def elegir_gym(cats, k):
            sel = pick(pref, cats, k, rng, usados)
            return sel + pick(gbase, cats, k - len(sel), rng, usados)

        lista = elegir_gym(main, 2) + elegir_gym(sec, 1)
        s = 4 if mins >= 40 else 3
        titulo = f"ADICIONAL GIMNASIO · {mins} min · foco: {nombre} (es lo que más tiempo lleva sin trabajarse)"
        cuerpo = [linea(i, e, s) for i, e in enumerate(lista, 1)]
    if not lista:
        return "No encontré ejercicios compatibles con tu equipo y tus molestias."
    return titulo + "\n" + "\n".join(cuerpo)


def velocidad_100(semana):
    acel, vmax = {1: ("3 x 30 m", "3 x 50 m"), 2: ("3 x 30 m", "3 x 50 m"), 3: ("3 x 30 m", "3 x 60 m"), 4: ("2 x 30 m", "2 x 40 m")}[semana]
    nota = " (semana de descarga)" if semana == 4 else ""
    return "\n".join([
        f"ADICIONAL VELOCIDAD 100 m · semana {semana} de 4{nota} · en la cancha, 35-45 min, intensidad 90-95%",
        "1) Calentamiento (10 min): trote suave 3 min · movilidad de tobillos 10 por lado · movilidad de cadera 10 por lado · balanceo de piernas 10 por lado · skipping A 2 x 20 m · talones al glúteo 2 x 20 m",
        "2) Técnica de carrera (5 min): salidas inclinadas 3 x 10 m · desplazamientos laterales 2 x 15 m · descanso 30-45 s",
        f"3) Aceleración: {acel} · descanso 2 min · potencia en los primeros metros",
        f"4) Velocidad máxima: {vmax} · descanso 3 min · frecuencia, coordinación y zancada",
        "5) Potencia de piernas (biserie, 3 rondas, descanso 60-90 s): saltos horizontales x4 + sentadilla búlgara con salto 5 por pierna",
        "6) Vuelta a la calma (3 min): caminata suave, flexores de cadera, tobillos, isquios y gemelos",
        "Máximo 1 vez por semana. Si vienes cargado de piernas, mejor déjalo para otro día."])


def semana_ciclo(cli):
    try:
        n = cli.table("sesiones").select("id", count="exact").eq("tipo_dia", "velocidad_100m").execute().count or 0
    except Exception:
        n = 0
    return n % 4 + 1


def flow(ej, equipo):
    rng = random.Random()
    loco = [e for e in ej if e["categoria"] == "locomocion" and e["nivel"] <= 2]
    mov = [e for e in ej if e["categoria"] == "movilidad" and e["nivel"] <= 2 and e["tipo_medida"] != "metros" and set(e["equipo"]) <= set(equipo)]
    if len(loco) < 4:
        return "No hay suficientes ejercicios de locomoción en el catálogo."
    out = ["ADICIONAL MOVIMIENTO · ≈ 15-20 min (en casa, bastan 2-3 m: en el lugar o ida y vuelta)",
           "Calentamiento (3 min): círculos lentos de muñecas, hombros y cadera",
           "Flow: 3 rondas encadenando estos 4 movimientos, 30 s cada uno, descanso 1 min entre rondas:"]
    out += [f"- {e['nombre']}: {e['notas_tecnicas']}" for e in rng.sample(loco, 4)]
    out.append("Movilidad final (3 min):")
    out += [f"- {e['nombre']}: {presc(e, 2)} · {e['notas_tecnicas']}" for e in rng.sample(mov, min(2, len(mov)))]
    return "\n".join(out)


def barra_potencia(ej, equipo, nmax=2):
    if "barra_olimpica" not in equipo:
        return 'Marca "barra_olimpica" en "Equipo que tengo" (dentro de los ajustes) para usar este adicional.'
    rng = random.Random()
    base = [e for e in ej if "barra_olimpica" in e["equipo"] and set(e["equipo"]) <= set(equipo) and e["nivel"] <= max(3, nmax)]

    def en(claves, n=1):
        c = [e for e in base if any(k in e["nombre"].lower() for k in claves)]
        rng.shuffle(c)
        return c[:n]

    pot = en(("jump shrug", "high pull", "push press", "power clean", "push jerk", "jerk con split", "power snatch"))
    rot = en(("rotacion con barra", "golpe con barra", "press en landmine"), 2)
    tra = en(("peso muerto rumano a una pierna", "zancada con rotacion", "remo en landmine"))
    if not (pot or rot or tra):
        return "No encontré ejercicios con barra compatibles con tu equipo."
    out = ["ADICIONAL POTENCIA CON BARRA · ≈ 30 min (en casa)",
           "Calentamiento (5 min): movilidad de cadera y hombros, 2 series suaves de cada ejercicio con la barra sola",
           "Sin discos la barra sirve para técnica y velocidad: muévela lo más rápido que puedas y nunca hasta el fallo."]
    n = 1
    for e in pot:
        out.append(linea(n, e, 4))
        n += 1
    if len(rot) == 2:
        a, b = rot
        out.append(f"{n}) Biserie x3: {a['nombre']} ({rango(a)}) + {b['nombre']} ({rango(b)}) · descanso 60 s")
        out.append(f"   Técnica: {a['notas_tecnicas']} / {b['notas_tecnicas']}")
        n += 1
    else:
        for e in rot:
            out.append(linea(n, e, 3))
            n += 1
    for e in tra:
        out.append(linea(n, e, 3))
        n += 1
    if "bandas" in equipo:
        out.append(f"{n}) Pallof press con banda: 3 x 12 por lado · antirrotación, descanso 45 s")
    out.append("Cierre (3 min): movilidad de cadera y columna torácica")
    return "\n".join(out)


PRESS_KW = ("press de pecho", "press en suelo", "press banca", "press inclinado", "press en landmine", "flexion", "fondo")
GYM_PLANTILLAS = {
    # empuje: 2 compuestos de pecho + 1 tríceps + hombro (press y laterales) + core
    "Pecho y tríceps": [("empuje", None, 2, PRESS_KW), ("empuje", None, 1, ("triceps", "press cerrado")),
                        ("hombro", None, 1, ("press", "elevaciones laterales")), ("core", None, 1, None)],
    # tracción: 2 compuestos de espalda + 1 bíceps + hombro posterior + core
    "Espalda y bíceps": [("tiron", None, 2, ("jalon", "remo")), ("tiron", None, 1, ("curl",)),
                         ("hombro", None, 1, ("face pull", "pajaros", "t raise", "y raise")), ("core", None, 1, None)],
    # un solo día de tren superior: biseries antagonistas empuje + tracción
    "Tren superior completo": [("empuje", None, 1, PRESS_KW), ("tiron", None, 1, ("jalon", "remo")),
                               ("empuje", None, 1, ("press", "fondo", "triceps")), ("tiron", None, 1, ("jalon", "remo", "curl")),
                               ("hombro", None, 1, None), ("core", None, 1, None)],
    "Pierna (gimnasio)": [("piernas", None, 3, None), ("core", None, 1, None)],
    "Core y hombros": [("core", None, 3, None), ("hombro", None, 2, None)],
}


def armar_gym(ej, foco, mins, equipo, nmax, corporal=False):
    """Lista de ejercicios de un día de gimnasio con máquina, barra, mancuernas, TRX y bandas; prefiere la barra cuando la hay."""
    rng, usados = random.Random(), set()
    base = [e for e in ej if (e["equipo"] or corporal) and set(e["equipo"]) <= (set(equipo) & GYM) and e["nivel"] <= max(2, nmax)]
    lista = []
    for cat, _, n, kw in GYM_PLANTILLAS[foco]:
        c = [e for e in base if e["categoria"] == cat and e["nombre"] not in usados]
        if kw:
            c = [e for e in c if any(k in e["nombre"].lower() for k in kw)] or c  # si no hay, usa cualquiera de la categoría
        rng.shuffle(c)
        barra = [e for e in c if "barra_olimpica" in e["equipo"]]
        otros = [e for e in c if "barra_olimpica" not in e["equipo"]]
        sel = (barra[:n - 1] + otros)[:n] if n > 1 else (otros or barra)[:1]
        usados.update(e["nombre"] for e in sel)
        lista += sel
    while tiempo(lista) > mins and len(lista) > 2:
        lista.pop()
    plan = GYM_PLANTILLAS[foco]
    sumar = (0, 1) if foco == "Tren superior completo" else (0,)  # si sobra tiempo, solo se suman ejercicios compuestos
    for idx in sumar * 2:
        if mins - tiempo(lista) < 4 or len(lista) >= 7:
            break
        cat, _, _n, kw = plan[idx]
        libres = [e for e in base if e["categoria"] == cat and e["nombre"] not in usados]
        if kw:
            libres = [e for e in libres if any(k in e["nombre"].lower() for k in kw)] or libres
        if not libres:
            continue
        e = rng.choice(libres)
        lista.append(e)
        if tiempo(lista) > mins:
            lista.pop()
            break
        usados.add(e["nombre"])
    return lista


def gym_dia(ej, foco, mins, equipo, nmax, corporal=False):
    lista = armar_gym(ej, foco, mins, equipo, nmax, corporal)
    if not lista:
        return "No encontré ejercicios de gimnasio compatibles con tu equipo."
    t = texto_dia(f"DÍA DE GIMNASIO · {foco.upper()}", "gym", lista, round(tiempo(lista)), "· adicional")
    if mins - tiempo(lista) >= 8:
        t += f"\nAviso: con tu equipo y tus molestias solo alcanzó para ≈{round(tiempo(lista))} min de los {mins}. Marca más implementos o elige otro foco."
    return t


FOCOS_AD = ["Recomiéndame", "Pierna", "Empuje", "Tracción", "Tren superior", "Core y hombros", "Potencia", "Velocidad", "Pino / habilidades", "Flexibilidad", "Movimiento"]
DOLOR = {  # zona -> (categorías que se excluyen, palabras clave de ejercicios que se excluyen)
    "Piernas": ({"piernas", "velocidad", "locomocion"}, ("push press", "thruster", "clean", "jerk", "snatch", "arranque", "salto", "jump", "swing", "tiron alto", "farmer", "burpee")),
    "Rodillas": (set(), ("sentadilla", "salto", "zancada", "bulgara", "pistol", "step", "sissy", "shrimp", "skater", "wall sit", "cossack", "extension de cuadriceps", "thruster", "atg", "sprint", "hindu", "clean", "jump", "tiron alto", "snatch", "arranque")),
    "Espalda baja": (set(), ("peso muerto", "buenos dias", "remo con barra", "clean", "arranque", "snatch", "jerk", "jefferson", "hip thrust", "rumano", "bisagra", "dragon", "swing", "push press", "walkouts")),
    "Hombros": ({"hombro"}, ("press", "dominada", "chin", "fondo", "flexion", "pino", "handstand", "planche", "jerk", "snatch", "arranque", "remo", "wall walk", "shoulder", "landmine", "l-sit")),
    "Codos/muñecas": (set(), ("curl", "dominada", "chin", "fondo", "flexion", "triceps", "press", "handstand", "pino", "planche", "muneca", "wall walk", "crow", "frog", "elbow", "remo", "colgado", "dead hang", "landmine")),
    "Core": ({"core"}, ("plancha", "hollow", "l-sit", "toes", "dragon", "body saw", "rueda", "limpiaparabrisas", "rodillas al pecho", "elevacion de piernas")),
}


def filtrar_dolor(ej, zonas):
    """Quita los ejercicios que cargan las zonas con molestia. Es una guía general, no un diagnóstico."""
    cats, kws = set(), []
    for z in zonas:
        c, k = DOLOR[z]
        cats |= c
        kws += k
    ok = [e for e in ej if e["categoria"] not in cats and not any(k in e["nombre"].lower() for k in kws)]
    return ok, len(ej) - len(ok)


def adicional_guiado(ej, foco, zonas, lugar, equipo, mins, exigencia, incluir, hist, hoy, nmax, dom, semana):
    """Un solo punto de entrada: qué trabajar, qué duele, dónde, cuánto tiempo y qué exigencia."""
    rng = random.Random()
    extra = {"Suave": -1, "Moderada": 0, "Fuerte": 1}[exigencia]
    nm = {"Suave": 1, "Moderada": max(2, nmax), "Fuerte": max(3, nmax)}[exigencia]
    base, quitados = filtrar_dolor([dict(e, _extra=extra) for e in ej], zonas)
    lugar = "Casa" if lugar == "Gimnasio" else lugar
    permitido = {"Casa": CASA, "Plaza": PLAZA}[lugar]
    eq = [x for x in equipo if x in permitido]
    ult = ultimos(hist)

    if foco == "Recomiéndame":
        if exigencia == "Suave":
            foco = "Flexibilidad"
        elif mins > 25:  # con tiempo, lo que más llevas sin trabajar
            t = max(ORDEN, key=lambda x: ((hoy - ult[x]).days if x in ult else 99, -ORDEN.index(x)))
            foco = {"tiron": "Tracción", "empuje": "Empuje", "pierna": "Pierna"}[t]
    if foco == "Recomiéndame":  # poco tiempo: algo corto e intenso
        texto = recomendar(base, mins, 3, 1, [], hist, eq, hoy)
    elif foco in ("Pierna", "Empuje", "Tracción"):
        tipo = {"Pierna": "pierna", "Empuje": "empuje", "Tracción": "tiron"}[foco]
        texto = bloque_dia(base, hoy, tipo, "· adicional", eq, nm, mins, dom, rng, "casa" if lugar == "Casa" else "plaza")
    elif foco == "Tren superior":
        if lugar == "Plaza":
            texto = "En la plaza el tren superior va por separado: elige Empuje o Tracción (calistenia). El día completo es para casa."
        else:
            texto = gym_dia(base, "Tren superior completo", mins, eq, nm)
    elif foco == "Core y hombros":
        texto = gym_dia(base, "Core y hombros", mins, eq, nm, True)
    elif foco == "Potencia":
        if "barra_olimpica" in eq:
            texto = barra_potencia(base, eq, nm)
        else:
            texto = "No tienes la barra olímpica marcada para hoy, así que armé potencia con tu cuerpo.\n" + recomendar(base, min(mins, 25), 3, 1, [], hist, eq, hoy)
    elif foco == "Velocidad":
        if set(zonas) & {"Piernas", "Rodillas"}:
            texto = "Hoy no: la velocidad exige mucho a las piernas y las rodillas. Prueba Flexibilidad o un foco de tren superior."
        else:
            texto = velocidad_100(semana)
    elif foco == "Pino / habilidades":
        if set(zonas) & {"Hombros", "Codos/muñecas"}:
            texto = "Hoy no: el pino carga hombros, codos y muñecas. Prueba Flexibilidad o un foco de piernas."
        else:
            texto = recomendar(base, mins, 3, 1, [], hist, eq, hoy, "pino")
    elif foco == "Flexibilidad":
        texto = recuperacion(base, mins, hist, hoy, eq)
    else:
        texto = flow(base, eq)

    objetivo = {"Pierna": "piernas", "Empuje": "empuje", "Tracción": "tiron"}.get(foco)
    if objetivo and texto and not any(e["categoria"] == objetivo for e in base if e["nombre"] in nombres_en_bloque(texto, base)):
        texto += f"\nAviso: con esa molestia o ese equipo no quedaron ejercicios de {foco.lower()}; el día se completó con otros. Prueba Flexibilidad o cambia el foco."
    if incluir and incluir != "(ninguno)" and incluir not in texto:
        por = {e["nombre"]: e for e in base if set(e["equipo"]) <= set(eq)}
        if incluir in por:
            texto += "\nIncluido por ti:\n" + linea("+", por[incluir], series_de(por[incluir]))
        else:
            texto += f"\nNo pude incluir {incluir}: tu equipo, el lugar o tu molestia lo excluyen."
    if not texto or not texto.strip():
        texto = "No encontré nada para esa combinación. Prueba otro foco, más implementos o Flexibilidad."
    if zonas:
        texto = f"Molestia en: {', '.join(zonas)}. Excluí los ejercicios que cargan esa zona. Si el dolor es agudo, mejor descansa o consulta a un profesional.\n" + texto
    return texto


def guardar_bloque_en_plan(cli, lunes, f, texto):
    """Agrega el adicional al plan de esa semana sin pisar el día planificado."""
    marca = f"{DIAS[f.weekday()].upper()} {f.strftime('%d/%m')} · ADICIONAL"
    previo = cargar_plan(cli, lunes)
    bloques = [x for x in (previo["texto"].split("\n\n") if previo else []) if not x.startswith(marca)]
    bloques.append(f"{marca}\n{texto}")
    fila = {"semana_inicio": str(lunes), "texto": "\n\n".join(sorted(bloques, key=clave_dia))}
    if not previo:
        fila["dias"] = []
    try:
        cli.table("planes").upsert(fila).execute()
        return True
    except Exception as e:
        st.error(f"No se pudo guardar: {e}")
        return False


# ---------- pantalla ----------
def seg_efectivo(e, desc_max, desc_pesado):
    if e["categoria"] == "velocidad" and e["tipo_medida"] == "metros":
        return e["seg_descanso"]
    if e["es_fijo"] or FAM_DE.get(e["nombre"]) in FUERZA:
        return desc_pesado
    return min(e["seg_descanso"], desc_max)


AJUSTES_DEF = {"tope": 40, "desc_max": 60, "desc_pesado": 60, "nmax_sl": 2, "excl_ms": [],
               "equipo_ms": [e for e in EQUIPO if e not in ("ancla", "agarre_neutro", "rack", "discos", "banco")]}


def limpiar(ej):
    """Evita errores por datos incompletos en el catálogo."""
    out = []
    for e in ej:
        e = dict(e)
        e["notas_tecnicas"] = e.get("notas_tecnicas") or ""
        e["equipo"] = e.get("equipo") or []
        for k, v in (("seg_trabajo", 40), ("seg_descanso", 60), ("nivel", 1)):
            if e.get(k) is None:
                e[k] = v
        out.append(e)
    return out


def cargar_ajustes(cli):
    try:
        r = cli.table("ajustes").select("datos").eq("id", "principal").execute().data
        return r[0]["datos"] if r else {}
    except Exception:
        return {}


def guardar_ajustes(cli, datos):
    try:
        cli.table("ajustes").upsert({"id": "principal", "datos": datos}).execute()
        return True
    except Exception as e:
        st.error(f"No se pudieron guardar los ajustes: {e}")
        return False


def nombres_en_bloque(b, ej):
    """Ejercicios que aparecen en el texto de un día, para poder quitarlos."""
    cat = {e["nombre"] for e in ej}
    hallados = []
    for l in b.split("\n"):
        m = re.match(r"^\d+\) (.*)", l)
        if m:
            resto = m.group(1)
            if resto.startswith("Biserie"):
                cuerpo = resto.split(": ", 1)[1].split(" · ")[0]
                hallados += [p.rsplit(" (", 1)[0] for p in cuerpo.split(" + ")]
            else:
                hallados.append(resto.split(": ", 1)[0])
        elif l.startswith("   - "):
            hallados.append(l[5:].split(": ", 1)[0])
    return [n for n in dict.fromkeys(hallados) if n in cat]


def bloque_propio(ej, f, nombres):
    por = {e["nombre"]: e for e in ej}
    lista = [por[n] for n in nombres if n in por]
    return texto_dia(f"{DIAS[f.weekday()].upper()} {f.strftime('%d/%m')} · MI RUTINA", "gym", lista, round(tiempo(lista)), "· armada por mí")


def clave_dia(b):
    m = re.search(r"(\d{2})/(\d{2})", b.split("\n", 1)[0])
    return (int(m.group(2)), int(m.group(1))) if m else (99, 99)


NOMBRE_TIPO = {"tiron": "Tracción", "empuje": "Empuje", "pierna": "Pierna"}
TIPO_DIA = {"tiron": "tiron", "empuje": "habilidades_empuje", "pierna": "piernas_velocidad"}
RAZONES = ["No puedo ir a la plaza", "Me falta un implemento", "Tengo poco tiempo", "Mover a otro día"]


def pendientes(bloques, lunes, hoy, hist):
    """Días planificados anteriores a hoy que no tienen una sesión registrada del mismo tipo."""
    sesiones = [(j, h) for j, h in enumerate(hist) if h["fecha"] >= str(lunes)]
    usadas, pend = set(), []
    for i, b in enumerate(bloques):
        f, tipo = info_bloque(b, lunes)
        if not tipo or f >= hoy:
            continue
        hecha = next((j for j, h in sesiones if j not in usadas and h["tipo_dia"] == TIPO_DIA[tipo]), None)
        if hecha is None:
            pend.append((i, f, tipo))
        else:
            usadas.add(hecha)
    return pend


def mover_bloque(b, f):
    return re.sub(r"^[A-ZÁÉÍÓÚ]+ \d{2}/\d{2}", f"{DIAS[f.weekday()].upper()} {f.strftime('%d/%m')}", b, count=1)


def guardar_bloques(cli, lunes, bloques):
    try:
        cli.table("planes").upsert({"semana_inicio": str(lunes), "texto": "\n\n".join(sorted(bloques, key=clave_dia))}).execute()
        return True
    except Exception as e:
        st.error(f"No se pudo guardar el cambio: {e}")
        return False


def cargar_plan(cli, lunes):
    try:
        r = cli.table("planes").select("texto,dias").eq("semana_inicio", str(lunes)).execute().data
        return r[0] if r else None
    except Exception:
        return None


def tab_planificar(ejercicios, cli):
    ejercicios = limpiar(ejercicios)
    hoy = date.today()
    lunes = hoy - timedelta(days=hoy.weekday())
    if st.radio("Semana", ["Esta semana", "Próxima semana"], horizontal=True, key="semana_sel") == "Próxima semana":
        lunes += timedelta(days=7)
    hist = cargar_hist(cli, hoy)
    guardado = cargar_plan(cli, lunes)
    dom = dominados(cargar_logs(cli, hoy), ejercicios)

    if not st.session_state.get("ajustes_ok"):  # los ajustes guardados se cargan una vez por sesión
        guard = cargar_ajustes(cli)
        for k, v in AJUSTES_DEF.items():
            st.session_state[k] = guard.get(k, v)
        st.session_state["equipo_ms"] = [x for x in st.session_state["equipo_ms"] if x in EQUIPO]
        for k, opciones in (("tope", [20, 30, 40]), ("desc_max", [45, 60, 90, 120]), ("desc_pesado", [60, 90, 120])):
            if st.session_state[k] not in opciones:
                st.session_state[k] = AJUSTES_DEF[k]
        if not isinstance(st.session_state["nmax_sl"], int) or not 1 <= st.session_state["nmax_sl"] <= 6:
            st.session_state["nmax_sl"] = 2
        st.session_state["ajustes_ok"] = True

    with st.expander("Duración, equipo, dificultad y ejercicios que no quiero ver"):
        tope = st.select_slider("Duración por sesión (min)", options=[20, 30, 40], key="tope")
        equipo = st.multiselect("Equipo que tengo", EQUIPO, key="equipo_ms", help="Marca solo lo que realmente tienes. \"ancla\": dónde enganchar los pies (Nordic curl). \"agarre_neutro\": barra con agarres paralelos. \"rack\": soporte para sentadillas y press banca. \"discos\" y \"banco\": cuando los tengas")
        nmax = st.slider("Dificultad máxima de ejercicios", 1, 6, key="nmax_sl", help="Empieza en 2 y súbela cuando domines los ejercicios")
        desc_max = st.select_slider("Descanso máximo entre series (s)", options=[45, 60, 90, 120], key="desc_max", help="Con menos descanso caben más ejercicios en el mismo tiempo")
        desc_pesado = st.select_slider("Descanso en el ejercicio pesado (s)", options=[60, 90, 120], key="desc_pesado", help="Para fuerza máxima la evidencia favorece descansos más largos")
        excl = st.multiselect("Ejercicios que no quiero ver", sorted(e["nombre"] for e in ejercicios), key="excl_ms", help="Escribe para buscar. No volverán a salir en tus planes")
        if st.button("Guardar mis ajustes"):
            if guardar_ajustes(cli, {k: st.session_state[k] for k in AJUSTES_DEF}):
                st.success("Ajustes guardados: se cargarán solos cada vez que abras la app")
    ej_todos = [dict(e, seg_descanso=seg_efectivo(e, desc_max, desc_pesado)) for e in ejercicios]
    ej_ef = [e for e in ej_todos if e["nombre"] not in excl]

    st.subheader(f"Semana del {lunes.strftime('%d/%m')}")
    if guardado and not st.session_state.get("rehacer"):
        st.caption("Plan guardado de esta semana")
        bloques = guardado["texto"].split("\n\n")
        pend = pendientes(bloques, lunes, hoy, hist) if lunes <= hoy else []
        if pend:
            st.warning("Te quedó pendiente: " + ", ".join(f"{NOMBRE_TIPO[t]} del {DIAS[f.weekday()].lower()}" for _, f, t in pend))
            for i, f, tipo in pend:
                with st.expander(f"Recuperar: {NOMBRE_TIPO[tipo]} del {DIAS[f.weekday()].lower()}"):
                    r1, r2 = st.columns(2)
                    lug_r = r1.segmented_control("Dónde", ["Casa", "Plaza"], default="Casa", key=f"rec_lug_{i}") or "Casa"
                    dia_r = r2.date_input("Cuándo", value=hoy, min_value=hoy, key=f"rec_dia_{i}")
                    if st.button("Armar para recuperarlo", key=f"rec_btn_{i}"):
                        bloques[i] = bloque_dia(ej_ef, dia_r, tipo, "· recuperación de lo pendiente", equipo, nmax, tope, dom, random.Random(), lug_r.lower())
                        if guardar_bloques(cli, lunes, bloques):
                            st.rerun()
        for i, b in enumerate(bloques):
            st.code(b, language=None)
            f, tipo = info_bloque(b, lunes)
            if tipo:
                with st.expander("No puedo hacer este día"):
                    razon = st.selectbox("¿Qué pasó?", RAZONES, key=f"raz_{i}")
                    faltan, tmin, nueva = [], tope, f
                    if razon == RAZONES[1]:
                        faltan = st.multiselect("Implementos que no tengo hoy", EQUIPO, key=f"falt_{i}")
                    elif razon == RAZONES[2]:
                        tmin = st.segmented_control("Tiempo disponible (min)", [15, 20, 30, 40], default=20, key=f"tmin_{i}") or 20
                    elif razon == RAZONES[3]:
                        nueva = st.date_input("Nuevo día", value=max(hoy, f) + timedelta(days=1), key=f"mov_{i}")
                    if st.button("Aplicar", key=f"apl_{i}"):
                        if razon == RAZONES[3]:
                            bloques[i] = mover_bloque(b, nueva)
                        else:
                            eq_d = [x for x in equipo if x not in faltan]
                            lugar_act = "casa" if "(en casa)" in b.split("\n", 1)[0] else "plaza"  # conserva el lugar actual del día
                            bloques[i] = bloque_dia(ej_ef, f, tipo, f"· ajustado: {razon.lower()}", eq_d, nmax, tmin, dom, random.Random(), "casa" if razon == RAZONES[0] else lugar_act)
                        if guardar_bloques(cli, lunes, bloques):
                            st.rerun()
                with st.expander("Cambiar este día (lugar, tipo, implementos y ejercicios)"):
                    etiquetas = {"tiron": "Tracción", "empuje": "Empuje", "pierna": "Pierna"}
                    c1, c2 = st.columns(2)
                    lug_n = c1.selectbox("Lugar", ["Automático", "Casa", "Plaza"], key=f"lug_{i}")
                    tipo_n = c2.selectbox("Tipo de día", list(etiquetas), index=list(etiquetas).index(tipo), format_func=etiquetas.get, key=f"tip_{i}")
                    eq_n = st.multiselect("Implementos de este día", EQUIPO, default=equipo, key=f"eq_{i}")
                    quitar = st.multiselect("No tengo o no quiero estos ejercicios", nombres_en_bloque(b, ejercicios), key=f"quit_{i}")
                    fijo = st.checkbox("Quitarlos también de los próximos planes", key=f"quitf_{i}") if quitar else False
                    if st.button("Regenerar este día", key=f"cambiar_{i}"):
                        ej_dia = [e for e in ej_ef if e["nombre"] not in quitar]
                        bloques[i] = bloque_dia(ej_dia, f, tipo_n, "· rutina cambiada", eq_n, nmax, tope, dom, random.Random(), {"Automático": None, "Casa": "casa", "Plaza": "plaza"}[lug_n])
                        try:
                            if fijo:
                                datos = {k: st.session_state[k] for k in AJUSTES_DEF}
                                datos["excl_ms"] = sorted(set(datos["excl_ms"]) | set(quitar))
                                if guardar_ajustes(cli, datos):
                                    st.session_state["ajustes_ok"] = False
                            cli.table("planes").upsert({"semana_inicio": str(lunes), "texto": "\n\n".join(bloques)}).execute()
                            st.rerun()
                        except Exception as e:
                            st.error(f"No se pudo guardar el cambio: {e}")
        if st.button("Rehacer plan"):
            st.session_state["rehacer"] = True
            st.session_state["variante"] = st.session_state.get("variante", 0) + 1
            st.rerun()
    else:
        st.caption("Marca los días que puedes entrenar (máximo 3). Casa = gimnasio (máquina, barra, mancuernas) · Plaza = calistenia. Auto: pierna en casa, tracción y empuje en la plaza.")
        fechas, lugares = [], {}
        for i, col in enumerate(st.columns(7)):
            f = lunes + timedelta(days=i)
            if col.checkbox(f"{DIAS[i][:3]} {f.day}", key=f"dia_{f}", disabled=f < hoy):
                fechas.append(f)
                lugares[f] = {"Auto": None, "Casa": "casa", "Plaza": "plaza"}[col.selectbox("Lugar", ["Auto", "Casa", "Plaza"], key=f"lugar_{f}", label_visibility="collapsed")]
        if len(fechas) > 3:
            st.warning("Marca máximo 3 días.")
        elif st.button("Planificar semana", type="primary", disabled=not fechas):
            iso = lunes.isocalendar()
            semilla = int(f"{iso.year}{iso.week:02d}") + st.session_state.get("variante", 0)
            texto = generar_plan(ej_ef, fechas, hist, equipo, nmax, semilla, tope, dom, lugares)
            try:
                cli.table("planes").upsert({"semana_inicio": str(lunes), "dias": [str(f) for f in fechas], "texto": texto}).execute()
                st.session_state["rehacer"] = False
                st.rerun()
            except Exception as e:
                st.error(f"No se pudo guardar el plan: {e}")
                st.code(texto, language=None)
        if guardado and st.button("Cancelar y volver al plan guardado"):
            st.session_state["rehacer"] = False
            st.rerun()

    try:
        ant = cli.table("planes").select("semana_inicio,texto").lt("semana_inicio", str(lunes)).order("semana_inicio", desc=True).limit(12).execute().data
    except Exception:
        ant = []
    if ant:
        with st.expander("Planes anteriores"):
            sel = st.selectbox("Semana", [x["semana_inicio"] for x in ant], key="plan_ant")
            st.code(next(x["texto"] for x in ant if x["semana_inicio"] == sel), language=None)

    with st.expander("Armar un día a mi manera"):
        dia_p = st.date_input("Día", value=max(hoy, lunes), key="dia_propio")
        elegidos = st.multiselect("Ejercicios, en el orden que los harás", sorted(e["nombre"] for e in ejercicios), key="elegidos_propios", help="Escribe para buscar")
        if st.button("Guardar este día en el plan", disabled=not elegidos):
            if not lunes <= dia_p < lunes + timedelta(days=7):
                st.warning("Ese día no está en la semana seleccionada.")
            else:
                marca = f"{DIAS[dia_p.weekday()].upper()} {dia_p.strftime('%d/%m')} ·"
                previos = [x for x in (guardado["texto"].split("\n\n") if guardado else []) if not x.startswith(marca)]
                todos = sorted(previos + [bloque_propio(ej_todos, dia_p, elegidos)], key=clave_dia)
                try:
                    cli.table("planes").upsert({"semana_inicio": str(lunes), "dias": [], "texto": "\n\n".join(todos)} if not guardado else {"semana_inicio": str(lunes), "texto": "\n\n".join(todos)}).execute()
                    st.session_state["rehacer"] = False
                    st.rerun()
                except Exception as e:
                    st.error(f"No se pudo guardar el día: {e}")

    with st.expander("Tu progresión"):
        for fam in CADENAS:
            e = actual(fam, ejercicios, set(equipo), dom)
            if e:
                st.write(f"**{fam.capitalize()}**: {e['nombre']} → " + (f"siguiente: {e['_sig']}" if e.get("_sig") else "último nivel de la cadena"))

    st.divider()
    st.subheader("Adicional de hoy")
    foco = st.pills("¿Qué quieres trabajar?", FOCOS_AD, default="Recomiéndame", key="ad_foco") or "Recomiéndame"
    zonas = st.pills("¿Te duele alguna parte?", list(DOLOR), selection_mode="multi", key="ad_dolor") or []
    lugar = st.segmented_control("¿Dónde?", ["Casa", "Plaza"], default="Casa", key="ad_lugar", help="Casa = gimnasio en casa (máquina, barra, mancuernas). Plaza = calistenia.") or "Casa"
    mins = st.segmented_control("¿Cuánto tiempo? (min)", [15, 25, 40, 60], default=25, key="ad_tiempo") or 25
    exigencia = st.segmented_control("¿Qué exigencia?", ["Suave", "Moderada", "Fuerte"], default="Moderada", key="ad_exig") or "Moderada"
    with st.expander("Implementos de hoy y ejercicio a incluir"):
        eq_hoy = st.multiselect("Implementos de hoy", EQUIPO, default=equipo, key="ad_eq")
        incluir = st.selectbox("¿Quieres incluir un ejercicio en particular?", ["(ninguno)"] + sorted(e["nombre"] for e in ejercicios), key="ad_incluir")
    semana = 1
    if foco == "Velocidad":
        semana = st.selectbox("Semana del ciclo de velocidad", [1, 2, 3, 4], index=semana_ciclo(cli) - 1, key="ad_semana", help="Se calcula según tus sesiones registradas como velocidad_100m; puedes cambiarla")

    def armar():
        st.session_state["adicional"] = adicional_guiado(ej_ef, foco, zonas, lugar, eq_hoy, mins, exigencia, incluir, hist, hoy, nmax, dom, semana)

    b1, b2 = st.columns(2)
    if b1.button("Armar adicional", type="primary", use_container_width=True):
        armar()
    if st.session_state.get("adicional"):
        if b2.button("Otra versión", use_container_width=True):
            armar()
        st.code(st.session_state["adicional"], language=None)
        if st.button("Guardar en el plan de hoy"):
            if guardar_bloque_en_plan(cli, hoy - timedelta(days=hoy.weekday()), hoy, st.session_state["adicional"]):
                st.success("Guardado en el plan de esta semana")
