"""Acceso a Supabase: leer y guardar planes, ajustes e historial."""
import streamlit as st
from datetime import date, timedelta

from motor import *  # noqa: F401,F403


@st.cache_data(ttl=60)
def cargar_hist(_cli, hoy):
    desde = str(hoy - timedelta(days=14))
    return _cli.table("sesiones").select("fecha,tipo_dia").gte("fecha", desde).execute().data


@st.cache_data(ttl=60)
def cargar_logs(_cli, hoy):
    try:
        return _cli.table("series_log").select("ejercicio_id,reps,segundos,sesion_id").order("sesion_id", desc=True).limit(1500).execute().data
    except Exception:
        return []


def semana_ciclo(cli):
    try:
        n = cli.table("sesiones").select("id", count="exact").eq("tipo_dia", "velocidad_100m").execute().count or 0
    except Exception:
        n = 0
    return n % 4 + 1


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
