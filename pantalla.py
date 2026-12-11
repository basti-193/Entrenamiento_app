"""Pantalla de Planificar: tres pestañas (Semana, Adicional y Ajustes)."""
import random
import re
from datetime import date, timedelta
from types import SimpleNamespace

import streamlit as st

from datos import *  # noqa: F401,F403
from motor import *  # noqa: F401,F403

A_MI_GUSTO = "Cambiar a mi gusto"
CAMBIAR_TIPO = "No puedo hacer este tipo de día"
LUGARES = {"Automático": None, "Casa": "casa", "Plaza": "plaza"}
QUE_ENTRENAR = {"Auto": None, "Tracción": "tiron", "Empuje": "empuje", "Pierna": "pierna"}


def tab_planificar(ejercicios, cli):
    ejercicios = limpiar(ejercicios)
    hoy = date.today()
    _ajustes_guardados(cli)
    hist = cargar_hist(cli, hoy)
    dom = dominados(cargar_logs(cli, hoy), ejercicios)
    t_sem, t_ad, t_aj = st.tabs(["Semana", "Adicional", "Ajustes"])
    with t_aj:  # primero se leen los ajustes: las otras pestañas los usan
        cfg = _pestana_ajustes(ejercicios, cli, dom)
    ctx = SimpleNamespace(cli=cli, ejercicios=ejercicios, hoy=hoy, hist=hist, dom=dom, **cfg.__dict__)
    with t_sem:
        _pestana_semana(ctx)
    with t_ad:
        _pestana_adicional(ctx)


# ---------- ajustes ----------
def _ajustes_guardados(cli):
    """Los ajustes guardados se cargan una vez por sesión."""
    if st.session_state.get("ajustes_ok"):
        return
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


def _pestana_ajustes(ejercicios, cli, dom):
    with st.container(border=True):
        st.markdown("**Tu equipo**")
        equipo = st.multiselect("Equipo que tengo", EQUIPO, key="equipo_ms", label_visibility="collapsed",
                                help="Marca solo lo que realmente tienes. \"ancla\": dónde enganchar los pies (Nordic curl). \"agarre_neutro\": barra con agarres paralelos. \"rack\": soporte para sentadillas y press banca. \"discos\" y \"banco\": cuando los tengas")
    with st.container(border=True):
        st.markdown("**Cómo entrenas**")
        tope = st.select_slider("Duración por sesión (min)", options=[20, 30, 40], key="tope")
        nmax = st.slider("Dificultad máxima de ejercicios", 1, 6, key="nmax_sl", help="Empieza en 2 y súbela cuando domines los ejercicios")
        desc_max = st.select_slider("Descanso entre series (s)", options=[45, 60, 90, 120], key="desc_max", help="Con menos descanso caben más ejercicios en el mismo tiempo")
        desc_pesado = st.select_slider("Descanso en el ejercicio pesado (s)", options=[60, 90, 120], key="desc_pesado", help="Para fuerza máxima la evidencia favorece descansos más largos")
    with st.container(border=True):
        st.markdown("**Ejercicios que no quiero ver**")
        excl = st.multiselect("Ejercicios excluidos", sorted(e["nombre"] for e in ejercicios), key="excl_ms", label_visibility="collapsed", help="Escribe para buscar. No volverán a salir en tus planes")
    if st.button("Guardar mis ajustes", type="primary", use_container_width=True):
        if guardar_ajustes(cli, {k: st.session_state[k] for k in AJUSTES_DEF}):
            st.success("Ajustes guardados: se cargarán solos cada vez que abras la app")
    with st.expander("Tu progresión"):
        for fam in CADENAS:
            e = actual(fam, ejercicios, set(equipo), dom)
            if e:
                st.write(f"**{fam.capitalize()}**: {e['nombre']} → " + (f"siguiente: {e['_sig']}" if e.get("_sig") else "último nivel de la cadena"))
    ej_todos = [dict(e, seg_descanso=seg_efectivo(e, desc_max, desc_pesado)) for e in ejercicios]
    return SimpleNamespace(tope=tope, equipo=equipo, nmax=nmax, desc_max=desc_max, desc_pesado=desc_pesado, excl=excl,
                           ej_todos=ej_todos, ej_ef=[e for e in ej_todos if e["nombre"] not in excl])


# ---------- semana ----------
def _pestana_semana(ctx):
    cli, hoy = ctx.cli, ctx.hoy
    lunes = hoy - timedelta(days=hoy.weekday())
    top1, top2 = st.columns([3, 2], vertical_alignment="center")
    if top1.segmented_control("Semana", ["Esta semana", "Próxima semana"], default="Esta semana", key="semana_sel", label_visibility="collapsed") == "Próxima semana":
        lunes += timedelta(days=7)
    guardado = cargar_plan(cli, lunes)
    ctx.lunes, ctx.guardado = lunes, guardado
    mostrar_plan = bool(guardado) and not st.session_state.get("rehacer")
    if mostrar_plan and top2.button("Rehacer plan", use_container_width=True):
        st.session_state["rehacer"] = True
        st.session_state["variante"] = st.session_state.get("variante", 0) + 1
        st.rerun()

    if mostrar_plan:
        _plan_guardado(ctx)
    else:
        _planificar(ctx)
    _extras_semana(ctx)


def _planificar(ctx):
    cli, hoy, lunes = ctx.cli, ctx.hoy, ctx.lunes
    st.caption("1. Marca los días que puedes entrenar (máximo 3).")
    fechas = []
    for i, col in enumerate(st.columns(7)):
        f = lunes + timedelta(days=i)
        if col.checkbox(f"{DIAS[i][:3]} {f.day}", key=f"dia_{f}", disabled=f < hoy):
            fechas.append(f)
    tipos, lugares = {}, {}
    if fechas:
        st.caption("2. Elige qué haces cada día. En Auto, la app escoge lo que más tiempo llevas sin entrenar. Casa = gimnasio · Plaza = calistenia (en Auto: pierna en casa, tracción y empuje en la plaza).")
        for f in sorted(fechas):
            c0, c1, c2 = st.columns([2, 2, 2], vertical_alignment="bottom")
            c0.markdown(f"**{DIAS[f.weekday()]} {f.strftime('%d/%m')}**")
            tipos[f] = QUE_ENTRENAR[c1.selectbox("Qué entrenar", list(QUE_ENTRENAR), key=f"tipo_{f}")]
            lugares[f] = {"Auto": None, "Casa": "casa", "Plaza": "plaza"}[c2.selectbox("Dónde", ["Auto", "Casa", "Plaza"], key=f"lugar_{f}")]
    if len(fechas) > 3:
        st.warning("Marca máximo 3 días.")
    elif st.button("Planificar semana", type="primary", disabled=not fechas, use_container_width=True):
        iso = lunes.isocalendar()
        semilla = int(f"{iso.year}{iso.week:02d}") + st.session_state.get("variante", 0)
        texto = generar_plan(ctx.ej_ef, fechas, ctx.hist, ctx.equipo, ctx.nmax, semilla, ctx.tope, ctx.dom, lugares, tipos)
        try:
            cli.table("planes").upsert({"semana_inicio": str(lunes), "dias": [str(f) for f in fechas], "texto": texto}).execute()
            st.session_state["rehacer"] = False
            st.rerun()
        except Exception as e:
            st.error(f"No se pudo guardar el plan: {e}")
            st.code(texto, language=None)
    if ctx.guardado and st.button("Cancelar y volver al plan guardado"):
        st.session_state["rehacer"] = False
        st.rerun()


def _plan_guardado(ctx):
    cli, hoy, lunes = ctx.cli, ctx.hoy, ctx.lunes
    bloques = ctx.guardado["texto"].split("\n\n")
    estados = estados_dias(bloques, lunes, hoy, ctx.hist)
    aviso = st.session_state.pop("aviso_cambio", None)
    if aviso:
        st.info(aviso)
    ver_tec = st.toggle("Ver técnica y metas", key="ver_tec", help="Muestra la técnica de cada ejercicio y lo que necesitas para subir de nivel")

    pend = pendientes(bloques, lunes, hoy, ctx.hist) if lunes <= hoy else []
    if pend:
        with st.container(border=True):
            st.warning("Te quedó pendiente: " + ", ".join(f"{NOMBRE_TIPO[t]} del {DIAS[f.weekday()].lower()}" for _, f, t in pend))
            for i, f, tipo in pend:
                with st.expander(f"Recuperar: {NOMBRE_TIPO[tipo]} del {DIAS[f.weekday()].lower()}"):
                    r1, r2 = st.columns(2)
                    lug_r = r1.segmented_control("Dónde", ["Casa", "Plaza"], default="Casa", key=f"rec_lug_{i}") or "Casa"
                    dia_r = r2.date_input("Cuándo", value=hoy, min_value=hoy, key=f"rec_dia_{i}")
                    if st.button("Armar para recuperarlo", key=f"rec_btn_{i}"):
                        bloques[i] = bloque_dia(ctx.ej_ef, dia_r, tipo, "· recuperación de lo pendiente", ctx.equipo, ctx.nmax, ctx.tope, ctx.dom, random.Random(), lug_r.lower())
                        if guardar_bloques(cli, lunes, bloques):
                            st.rerun()

    primero_abierto = next((i for i, e in estados.items() if e in ("hoy", "pendiente")), next((i for i, e in estados.items() if e == "próximo"), None))
    for i, b in enumerate(bloques):
        f, tipo = info_bloque(b, lunes)
        titulo, detalle = _titulo(b, f, tipo, estados.get(i, ""))
        with st.container(border=True):
            c1, c2 = st.columns([3, 2], vertical_alignment="center")
            c1.markdown(f"**{titulo}**  \n{detalle}")
            if tipo:
                with c2.popover("Cambiar", icon=":material/edit:", help="Cambiar este día", use_container_width=True):
                    _cambiar_dia(ctx, i, b, bloques, f, tipo)
            with st.expander("Ver ejercicios", expanded=(i == primero_abierto)):
                st.code(_filtrar_detalle(b, ver_tec), language=None)


def _titulo(b, f, tipo, estado):
    cab = b.split("\n", 1)[0]
    m = re.search(r"≈ (\d+) min", cab)
    mins = f"≈{m.group(1)} min" if m else ""
    marca = {"hecho": "Hecho", "pendiente": "Pendiente", "hoy": "Hoy"}.get(estado, "")
    if tipo:
        titulo = f"{DIAS[f.weekday()]} {f.strftime('%d/%m')} · {NOMBRE_TIPO[tipo]}"
        partes = ["Casa · gimnasio" if "(en casa)" in cab else "Plaza · calistenia", mins, marca]
    else:
        titulo = cab.split("(≈")[0].strip().title()
        partes = [mins, marca]
    return titulo.strip(" ·"), " · ".join(p for p in partes if p)


def _filtrar_detalle(b, ver):
    if ver:
        return b
    return "\n".join(l for l in b.split("\n") if not l.startswith("   Técnica:") and not l.startswith("   Meta:"))


def _cambiar_dia(ctx, i, b, bloques, f, tipo):
    """Todo lo que se puede hacer con un día, arriba de su tarjeta."""
    razon = st.selectbox("¿Qué pasó?", RAZONES + [CAMBIAR_TIPO, A_MI_GUSTO], key=f"raz_{i}")
    faltan, tmin, nueva, lug_n, tipo_n, eq_n, quitar, fijo, reacomodar = [], ctx.tope, f, "Automático", tipo, ctx.equipo, [], False, True
    if razon == RAZONES[1]:
        faltan = st.multiselect("Implementos que no tengo hoy", EQUIPO, key=f"falt_{i}")
    elif razon == RAZONES[2]:
        tmin = st.segmented_control("Tiempo disponible (min)", [15, 20, 30, 40], default=20, key=f"tmin_{i}") or 20
    elif razon == RAZONES[3]:
        nueva = st.date_input("Nuevo día", value=max(ctx.hoy, f) + timedelta(days=1), key=f"mov_{i}")
    elif razon == CAMBIAR_TIPO:
        tipo_n = st.selectbox("¿Qué haces en su lugar?", [t for t in ORDEN if t != tipo], format_func=NOMBRE_TIPO.get, key=f"nt_{i}")
        lug_n = st.selectbox("Dónde", list(LUGARES), key=f"ntl_{i}")
        st.caption("Los otros días se reacomodan solos para que esta semana no se quede sin entrenar nada.")
    elif razon == A_MI_GUSTO:
        lug_n = st.selectbox("Lugar", list(LUGARES), key=f"lug_{i}")
        tipo_n = st.selectbox("Tipo de día", list(NOMBRE_TIPO), index=list(NOMBRE_TIPO).index(tipo), format_func=NOMBRE_TIPO.get, key=f"tip_{i}")
        eq_n = st.multiselect("Implementos de este día", EQUIPO, default=ctx.equipo, key=f"eq_{i}")
        quitar = st.multiselect("No tengo o no quiero estos ejercicios", nombres_en_bloque(b, ctx.ejercicios), key=f"quit_{i}")
        fijo = st.checkbox("Quitarlos también de los próximos planes", key=f"quitf_{i}") if quitar else False
        reacomodar = st.checkbox("Reacomodar los otros días si cambio el tipo", value=True, key=f"reac_{i}")
    if not st.button("Aplicar", key=f"apl_{i}", type="primary", use_container_width=True):
        return
    rng = random.Random()
    aviso = ""
    if razon == RAZONES[3]:
        bloques[i] = mover_bloque(b, nueva)
    elif razon in (CAMBIAR_TIPO, A_MI_GUSTO):
        j = pareja_de_intercambio(bloques, i, tipo_n, ctx.lunes, ctx.hoy, ctx.hist) if tipo_n != tipo and reacomodar else None
        ej_dia = [e for e in ctx.ej_ef if e["nombre"] not in quitar]
        bloques[i] = bloque_dia(ej_dia, f, tipo_n, "· rutina cambiada", eq_n, ctx.nmax, ctx.tope, ctx.dom, rng, LUGARES[lug_n])
        if tipo_n != tipo and reacomodar:
            if j is not None:  # el día que tenía ese tipo toma el que dejaste
                fj, _ = info_bloque(bloques[j], ctx.lunes)
                bloques[j] = bloque_dia(ctx.ej_ef, fj, tipo, "· reacomodado: tomó el tipo que dejaste libre", ctx.equipo, ctx.nmax, ctx.tope, ctx.dom, rng, None)
                aviso = f"{DIAS[f.weekday()]} ahora es {NOMBRE_TIPO[tipo_n]} y {DIAS[fj.weekday()].lower()} pasó a ser {NOMBRE_TIPO[tipo]}, así la semana sigue completa."
            else:
                aviso = f"Esta semana te queda sin {NOMBRE_TIPO[tipo].lower()}. Puedes sumarlo en el adicional o mover un día."
        if fijo:
            datos = {k: st.session_state[k] for k in AJUSTES_DEF}
            datos["excl_ms"] = sorted(set(datos["excl_ms"]) | set(quitar))
            if guardar_ajustes(ctx.cli, datos):
                st.session_state["ajustes_ok"] = False
    else:
        eq_d = [x for x in ctx.equipo if x not in faltan]
        lugar_act = "casa" if "(en casa)" in b.split("\n", 1)[0] else "plaza"  # conserva el lugar actual del día
        bloques[i] = bloque_dia(ctx.ej_ef, f, tipo, f"· ajustado: {razon.lower()}", eq_d, ctx.nmax, tmin, ctx.dom, rng, "casa" if razon == RAZONES[0] else lugar_act)
    if guardar_bloques(ctx.cli, ctx.lunes, bloques):
        if aviso:
            st.session_state["aviso_cambio"] = aviso
        st.rerun()


def _extras_semana(ctx):
    cli, hoy, lunes, guardado = ctx.cli, ctx.hoy, ctx.lunes, ctx.guardado
    try:
        ant = cli.table("planes").select("semana_inicio,texto").lt("semana_inicio", str(lunes)).order("semana_inicio", desc=True).limit(12).execute().data
    except Exception:
        ant = []
    with st.expander("Armar un día a mi manera"):
        dia_p = st.date_input("Día", value=max(hoy, lunes), key="dia_propio")
        elegidos = st.multiselect("Ejercicios, en el orden que los harás", sorted(e["nombre"] for e in ctx.ejercicios), key="elegidos_propios", help="Escribe para buscar")
        if st.button("Guardar este día en el plan", disabled=not elegidos):
            if not lunes <= dia_p < lunes + timedelta(days=7):
                st.warning("Ese día no está en la semana seleccionada.")
            else:
                marca = f"{DIAS[dia_p.weekday()].upper()} {dia_p.strftime('%d/%m')} ·"
                previos = [x for x in (guardado["texto"].split("\n\n") if guardado else []) if not x.startswith(marca)]
                todos = sorted(previos + [bloque_propio(ctx.ej_todos, dia_p, elegidos)], key=clave_dia)
                try:
                    fila = {"semana_inicio": str(lunes), "texto": "\n\n".join(todos)}
                    if not guardado:
                        fila["dias"] = []
                    cli.table("planes").upsert(fila).execute()
                    st.session_state["rehacer"] = False
                    st.rerun()
                except Exception as e:
                    st.error(f"No se pudo guardar el día: {e}")
    if ant:
        with st.expander("Planes anteriores"):
            sel = st.selectbox("Semana", [x["semana_inicio"] for x in ant], key="plan_ant")
            st.code(next(x["texto"] for x in ant if x["semana_inicio"] == sel), language=None)


# ---------- adicional ----------
def _pestana_adicional(ctx):
    cli, hoy = ctx.cli, ctx.hoy
    foco = st.pills("¿Qué quieres trabajar?", FOCOS_AD, default="Recomiéndame", key="ad_foco") or "Recomiéndame"
    zonas = st.pills("¿Te duele alguna parte?", list(DOLOR), selection_mode="multi", key="ad_dolor") or []
    lugar = st.segmented_control("¿Dónde?", ["Casa", "Plaza"], default="Casa", key="ad_lugar", help="Casa = gimnasio en casa (máquina, barra, mancuernas). Plaza = calistenia.") or "Casa"
    mins = st.segmented_control("¿Cuánto tiempo? (min)", [15, 25, 40, 60], default=25, key="ad_tiempo") or 25
    exigencia = st.segmented_control("¿Qué exigencia?", ["Suave", "Moderada", "Fuerte"], default="Moderada", key="ad_exig") or "Moderada"
    with st.expander("Implementos de hoy y ejercicio a incluir"):
        eq_hoy = st.multiselect("Implementos de hoy", EQUIPO, default=ctx.equipo, key="ad_eq")
        incluir = st.selectbox("¿Quieres incluir un ejercicio en particular?", ["(ninguno)"] + sorted(e["nombre"] for e in ctx.ejercicios), key="ad_incluir")
    semana = 1
    if foco == "Velocidad":
        semana = st.selectbox("Semana del ciclo de velocidad", [1, 2, 3, 4], index=semana_ciclo(cli) - 1, key="ad_semana", help="Se calcula según tus sesiones registradas como velocidad_100m; puedes cambiarla")

    def armar():
        st.session_state["adicional"] = adicional_guiado(ctx.ej_ef, foco, zonas, lugar, eq_hoy, mins, exigencia, incluir, ctx.hist, hoy, ctx.nmax, ctx.dom, semana)

    if st.button("Armar adicional", type="primary", use_container_width=True):
        armar()
    if st.session_state.get("adicional"):
        with st.container(border=True):
            a1, a2 = st.columns(2)
            if a1.button("Otra versión", use_container_width=True):
                armar()
            if a2.button("Guardar en el plan de hoy", use_container_width=True):
                if guardar_bloque_en_plan(cli, hoy - timedelta(days=hoy.weekday()), hoy, st.session_state["adicional"]):
                    st.success("Guardado en el plan de esta semana")
            st.code(st.session_state["adicional"], language=None)
