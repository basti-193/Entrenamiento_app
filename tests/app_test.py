import os
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)
sys.path.insert(0, os.path.join(RAIZ, "tests"))
import planificador as P  # noqa: E402
from fakecli import cli, ejercicios  # noqa: E402

P.tab_planificar(ejercicios, cli)
