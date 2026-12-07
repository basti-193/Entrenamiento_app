"""Igual que app_test.py, pero con 'hoy' fijo (viernes 2026-12-04) para probar pendientes y recuperación."""
import datetime as _dt
import os
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)
sys.path.insert(0, os.path.join(RAIZ, "tests"))
import datos  # noqa: E402
import motor  # noqa: E402
import pantalla  # noqa: E402


class FakeDate(_dt.date):
    @classmethod
    def today(cls):
        return cls(2026, 12, 4)


for m in (motor, datos, pantalla):
    m.date = FakeDate
from fakecli import cli, ejercicios  # noqa: E402

pantalla.tab_planificar(ejercicios, cli)
