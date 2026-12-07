"""Base de datos falsa en memoria + catálogo leído de los archivos SQL, para probar la app sin Supabase."""
import ast
import glob
import os
import re

AQUI = os.path.dirname(os.path.abspath(__file__))


class R:
    def __init__(self, data, count=None):
        self.data, self.count = data, count


class Q:
    def __init__(self, db, name):
        self.db, self.name, self.f, self.mode, self.row, self.o, self.lim, self.cnt = db, name, [], None, None, None, None, False

    def select(self, cols="*", count=None):
        self.mode, self.cnt = "select", bool(count)
        return self

    def eq(self, k, v): self.f.append(lambda r: r.get(k) == v); return self
    def lt(self, k, v): self.f.append(lambda r: str(r.get(k)) < str(v)); return self
    def gte(self, k, v): self.f.append(lambda r: str(r.get(k)) >= str(v)); return self
    def order(self, k, desc=False): self.o = (k, desc); return self
    def limit(self, n): self.lim = n; return self
    def upsert(self, row): self.mode, self.row = "upsert", row; return self

    def execute(self):
        rows = self.db.setdefault(self.name, [])
        if self.mode == "upsert":
            key = "semana_inicio" if self.name == "planes" else "id"
            for r in rows:
                if r.get(key) == self.row[key]:
                    r.update(self.row)
                    break
            else:
                rows.append(dict(self.row))
            return R([self.row])
        data = [r for r in rows if all(f(r) for f in self.f)]
        if self.o:
            data = sorted(data, key=lambda r: str(r.get(self.o[0])), reverse=self.o[1])
        if self.lim:
            data = data[:self.lim]
        return R(data, len(data) if self.cnt else None)


class Cli:
    def __init__(self):
        self.db = {}

    def table(self, name):
        return Q(self.db, name)


def cargar_catalogo():
    """Lee los INSERT y los UPDATE de equipo y descansos de sql/01 a sql/14, en orden."""
    ej, orden = {}, []
    archivos = sorted(f for f in glob.glob(os.path.join(AQUI, "..", "sql", "[0-9][0-9]_*.sql")) if not os.path.basename(f).startswith("00_"))
    for ruta in archivos:
        texto = open(ruta, encoding="utf-8").read()
        for linea in texto.split("\n"):
            if linea.startswith("('"):
                t = ast.literal_eval(linea.strip().rstrip(",;").replace("false", "False").replace("true", "True"))
                if len(t) == 8:
                    t = t + (40, 60)
                if t[0] not in ej:
                    orden.append(t[0])
                    ej[t[0]] = dict(id=len(orden), nombre=t[0], categoria=t[1], equipo=t[2].strip("{}").split(",") if t[2] != "{}" else [], nivel=t[3], es_fijo=t[4],
                                    tipo_medida=t[5], objetivo_max=t[6], notas_tecnicas=t[7], seg_trabajo=t[8], seg_descanso=t[9], activo=True)
        for m in re.finditer(r"update ejercicios set (.*?) where nombre (?:=|in) (.*?);", texto, re.S | re.I):
            cambios = dict(re.findall(r"(\w+)\s*=\s*('[^']*'|\d+)", m.group(1)))
            for nombre in re.findall(r"'([^']*)'", m.group(2)):
                if nombre in ej:
                    for k, v in cambios.items():
                        if k == "equipo":
                            ej[nombre]["equipo"] = v.strip("'{}").split(",") if v.strip("'") != "{}" else []
                        elif k in ("seg_trabajo", "seg_descanso"):
                            ej[nombre][k] = int(v)
                        elif k == "notas_tecnicas":
                            ej[nombre][k] = v.strip("'")
    return [ej[n] for n in orden]


cli = Cli()
ejercicios = cargar_catalogo()
