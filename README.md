# Entrenador personal (Streamlit + Supabase)

## Mapa de archivos
```
entrenamiento_app/
├─ app.py                 <- tu app principal (registrar sesión, historial). NO viene en este paquete: se queda como la tienes.
├─ planificador.py        <- punto de entrada: app.py hace `from planificador import tab_planificar`
├─ motor.py               <- las reglas: catálogo de cadenas, generación de días, adicionales (sin Streamlit ni base de datos)
├─ datos.py               <- leer y guardar en Supabase (plan, ajustes, historial)
├─ pantalla.py            <- lo que ves: pestañas Semana, Adicional y Ajustes
├─ requirements.txt
├─ secrets.toml.example   <- plantilla; las claves reales van en los Secrets de Streamlit, nunca en GitHub
├─ .gitignore
├─ .streamlit/config.toml <- tema oscuro (tiene que estar DENTRO de la carpeta .streamlit)
├─ sql/                   <- scripts de Supabase, numerados en el orden en que se corren
└─ tests/                 <- prueba la pantalla sin Supabase: python tests/prueba_interfaz.py
```

## Base de datos (carpeta sql/)
- **Base nueva:** corre solo `00_instalacion_base_nueva.sql` en el SQL Editor de Supabase. Une del 01 al 14.
- **Base que ya tienes:** corre solo los archivos que te falten, en orden. Todos se pueden repetir sin problema, salvo `01`.
- Cada archivo agrega ejercicios o una tabla: 01 esquema base · 02 catálogo ampliado · 03 planes y gimnasio · 04 sentadillas · 05 mejoras · 06 arreglo del remo invertido · 07 ejercicios funcionales · 08 agarres de dominadas · 09 atleta y barra · 10 lastre · 11 barra funcional · 12 recuperación · 13 barra y gimnasio · 14 ajustes guardados.

## Actualizar la app
1. Reemplaza `planificador.py` y agrega `motor.py`, `datos.py` y `pantalla.py` junto a tu `app.py`.
2. `git add .` · `git commit -m "mensaje"` · `git push`.
3. En Streamlit: **Manage app → Reboot app**.

## Agregar un implemento nuevo
1. En `motor.py`, línea `EQUIPO = [...]`: agrega el nombre (minúsculas, sin espacios; con guion bajo si son dos palabras).
2. Agrégalo al conjunto `CASA` (gimnasio en casa) o `PLAZA` (calistenia), o a los dos.
3. Crea sus ejercicios en un SQL nuevo, con el implemento en `equipo`, por ejemplo `'{anillas}'`.
   Si un ejercicio lleva dos implementos, necesita los dos a la vez.
4. En la app: **Ajustes → Equipo que tengo** y **Guardar mis ajustes**.

## Agregar un ejercicio
Un `insert into ejercicios (...)` con: nombre, categoria (tiron, empuje, piernas, core, habilidad, velocidad, movilidad, hombro, locomocion, recuperacion), equipo, nivel (1 a 6), es_fijo, tipo_medida (reps, segundos, metros), objetivo_max, notas_tecnicas, seg_trabajo, seg_descanso. Usa `on conflict (nombre) do nothing`.

## Reglas del plan
- **Casa = gimnasio** (máquina, barra, mancuernas, TRX, bandas). **Plaza = calistenia.**
- Al planificar, marcas los días y eliges **qué entrenar** (Auto, Tracción, Empuje o Pierna) y **dónde** (Auto, Casa o Plaza) en cada uno. En Auto, la app escoge lo que más tiempo llevas sin trabajar y evita repetir lo que tú elegiste; pierna va en casa y tracción y empuje en la plaza.
- Después, cada día se puede cambiar con el botón **Cambiar** de su tarjeta. Si no puedes hacer un tipo de día (por ejemplo pierna el martes), elige "No puedo hacer este tipo de día" y qué haces en su lugar: el día que tenía ese tipo toma el que dejaste, y la semana sigue completa. Solo se reacomodan días que aún no hiciste.
- Los ejercicios con progresión (dominada, fondo, flexión, L-sit, pierna unilateral, cadera) suben de nivel cuando completas 3 o más series en el tope del rango, en dos sesiones seguidas. Para que cuente, registra tus series en **Registrar sesión**.

## Problemas comunes
- **ConnectError:** `SUPABASE_URL` mal escrita. Debe ser `https://TU-ID.supabase.co`, sin `/rest/v1/`.
- **permission denied for table:** corre `grant all on all tables in schema public to service_role;`.
- **Los ajustes no se recuerdan:** falta correr `14_ajustes_guardados.sql`.
- **El tema oscuro no aparece:** `config.toml` debe estar en `.streamlit/config.toml`.
