"""Prueba la pantalla de verdad con el simulador de Streamlit (sin Supabase ni navegador).
Uso, desde la carpeta del proyecto:  python tests/prueba_interfaz.py"""
import os
import random
import sys
from datetime import date, timedelta

from streamlit.testing.v1 import AppTest

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, ".."))
sys.path.insert(0, AQUI)
import fakecli  # noqa: E402
import planificador as P  # noqa: E402

fallos = []


def ok(nombre, condicion, detalle=""):
    print(("OK    " if condicion else "FALLA ") + nombre + (f" | {detalle}" if detalle else ""))
    if not condicion:
        fallos.append(nombre)


def sesion(script="app_test.py"):
    at = AppTest.from_file(os.path.join(AQUI, script), default_timeout=60)
    at.run()
    return at


def chips(at, key):
    return [b for b in at.get("button_group") if b.key == key][0]


def boton(at, **kw):
    return [b for b in at.button if all(getattr(b, k) == v for k, v in kw.items())][0]


# 1. plan de la próxima semana, con un día en casa
at = sesion()
ok("arranque", not at.exception)
ok("tres pestañas", [t.label for t in at.tabs] == ["Semana", "Adicional", "Ajustes"])
chips(at, "semana_sel").set_value("Próxima semana").run()
lun = date.today() - timedelta(days=date.today().weekday()) + timedelta(days=7)
for d in (0, 2, 4):
    at.checkbox(key=f"dia_{lun + timedelta(days=d)}").set_value(True).run()
at.selectbox(key=f"lugar_{lun + timedelta(days=2)}").set_value("Casa").run()
at.selectbox(key=f"tipo_{lun + timedelta(days=0)}").set_value("Pierna").run()  # el primer día lo elijo yo: pierna
boton(at, label="Planificar semana").click().run()
ok("planificar y guardar", not at.exception and len(at.code) == 3, f"{len(at.code)} días")
cabeceras = [c.value.split("\n")[0] for c in at.code]
ok("el día que elegí como Pierna sale de pierna", "PIERNA" in cabeceras[0], cabeceras[0][:40])
ok("los días en Auto no repiten pierna", all("PIERNA" not in c for c in cabeceras[1:]))

# 1b. no puedo hacer pierna ese día: los otros días se reacomodan solos
def tipos_semana(at):
    return [("PIERNA" if "PIERNA" in c.value.split("\n")[0] else "EMPUJE" if "EMPUJE" in c.value.split("\n")[0] else "TRACCIÓN") for c in at.code]


antes = tipos_semana(at)
at.selectbox(key="raz_0").set_value("No puedo hacer este tipo de día").run()
at.selectbox(key="nt_0").set_value("empuje").run()
boton(at, key="apl_0").click().run()
despues = tipos_semana(at)
ok("cambiar pierna por empuje: el primer día es empuje", not at.exception and despues[0] == "EMPUJE", f"{antes} -> {despues}")
ok("la semana sigue completa: una pierna, un empuje y una tracción", sorted(despues) == ["EMPUJE", "PIERNA", "TRACCIÓN"])
ok("el día que era empuje pasó a pierna", despues[antes.index("EMPUJE")] == "PIERNA")
ok("aparece el aviso del reacomodo", any("sigue completa" in i.value for i in at.info))

# 2. menú de cada día (arriba de la tarjeta)
at.selectbox(key="raz_1").set_value("Me falta un implemento").run()
at.multiselect(key="falt_1").set_value(["lastre", "paralelas"]).run()
boton(at, key="apl_1").click().run()
ok("no puedo hacer este día: falta implemento", not at.exception)
at.selectbox(key="raz_0").set_value("Cambiar a mi gusto").run()
at.selectbox(key="lug_0").set_value("Casa").run()
boton(at, key="apl_0").click().run()
ok("cambiar a mi gusto: el día pasa a casa", not at.exception and "(en casa)" in at.code[0].value.split("\n")[0])
at.selectbox(key="raz_1").set_value("Cambiar a mi gusto").run()
at.selectbox(key="lug_1").set_value("Casa").run()
at.selectbox(key="tip_1").set_value("tiron").run()  # el valor interno; "Tracción" es solo la etiqueta
boton(at, key="apl_1").click().run()
ok("cambiar a mi gusto: tracción en casa es gimnasio", not at.exception and "TRACCIÓN · GIMNASIO" in at.code[1].value.split("\n")[0], at.code[1].value.split("\n")[0][:50])
at.toggle(key="ver_tec").set_value(True).run()
ok("ver técnica y metas", any("Técnica:" in c.value for c in at.code))
boton(at, label="Rehacer plan").click().run()
ok("rehacer plan", not at.exception and len(at.checkbox) >= 7)

# 3. ajustes guardados entre sesiones
at.multiselect(key="equipo_ms").set_value(["mancuernas", "bandas", "trx", "barra", "paralelas"]).run()
boton(at, label="Guardar mis ajustes").click().run()
ok("guardar ajustes", not at.exception)
at2 = sesion()
ok("la sesión nueva recuerda el equipo", at2.multiselect(key="equipo_ms").value == ["mancuernas", "bandas", "trx", "barra", "paralelas"])

# 4. adicional guiado
def armar(at, foco, zonas=(), lugar="Casa", mins=25, exig="Moderada"):
    chips(at, "ad_foco").set_value(foco).run()
    chips(at, "ad_dolor").set_value(list(zonas)).run()
    chips(at, "ad_lugar").set_value(lugar).run()
    chips(at, "ad_tiempo").set_value(mins).run()
    chips(at, "ad_exig").set_value(exig).run()
    boton(at, label="Armar adicional").click().run()
    return [c.value for c in at.code][-1]


for foco, zonas in (("Recomiéndame", []), ("Pierna", []), ("Empuje", []), ("Tracción", []), ("Tren superior", []), ("Core y hombros", []),
                    ("Potencia", ["Piernas"]), ("Velocidad", ["Rodillas"]), ("Pino / habilidades", []), ("Flexibilidad", []), ("Movimiento", [])):
    t = armar(at2, foco, zonas)
    ok(f"adicional {foco}" + (f" con dolor en {zonas[0]}" if zonas else ""), not at2.exception and bool(t.strip()))
boton(at2, label="Otra versión").click().run()
ok("otra versión", not at2.exception)
boton(at2, label="Guardar en el plan de hoy").click().run()
ok("guardar el adicional en el plan", not at2.exception)

# 5. pendientes y recuperación (con fecha fija: viernes 2026-12-04)
efe = [dict(e, seg_descanso=P.seg_efectivo(e, 60, 60)) for e in P.limpiar(fakecli.ejercicios)]
eq = [x for x in P.EQUIPO if x not in ("ancla", "agarre_neutro", "rack", "discos", "banco")]
r = random.Random(3)
bloques = [P.bloque_dia(efe, date(2026, 11, 30), "tiron", "", eq, 2, 40, frozenset(), r),
           P.bloque_dia(efe, date(2026, 12, 2), "empuje", "", eq, 2, 40, frozenset(), r),
           P.bloque_dia(efe, date(2026, 12, 5), "tiron", "", eq, 2, 40, frozenset(), r)]
fakecli.cli.db.clear()
fakecli.cli.db["planes"] = [{"semana_inicio": "2026-11-30", "dias": [], "texto": "\n\n".join(bloques)}]
fakecli.cli.db["sesiones"] = [{"id": 1, "fecha": "2026-11-30", "tipo_dia": "tiron"}]
at3 = sesion("app_fecha.py")
ok("detecta el empuje pendiente", any("Empuje del miércoles" in w.value for w in at3.warning))
chips(at3, "rec_lug_1").set_value("Casa").run()
boton(at3, key="rec_btn_1").click().run()
ok("recuperar un día pendiente", not at3.exception and not at3.warning)

print("\n" + ("TODO BIEN" if not fallos else f"FALLARON {len(fallos)}: {fallos}"))
sys.exit(1 if fallos else 0)
