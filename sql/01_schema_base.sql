-- ESQUEMA ENTRENADOR PERSONAL (Supabase / Postgres)

create table ejercicios (
  id bigint generated always as identity primary key,
  nombre text unique not null,
  categoria text not null check (categoria in ('tiron','empuje','piernas','core','habilidad','velocidad','movilidad')),
  equipo text[] not null default '{}',          -- ej: {'barra'}, {'paralelas'}, {'mancuernas'}
  nivel int not null default 1,                  -- dificultad dentro de su cadena
  es_fijo boolean not null default false,        -- true = marcador de progreso, no rota
  tipo_medida text not null default 'reps' check (tipo_medida in ('reps','segundos','metros')),
  objetivo_max int,                              -- tope del rango (para decidir cuando subir)
  siguiente_id bigint references ejercicios(id), -- variante mas dificil
  notas_tecnicas text,
  activo boolean not null default true
);

create table ciclos (
  id bigint generated always as identity primary key,
  nombre text not null,                          -- 'A', 'B', 'C'
  formato text,                                  -- 'biseries', 'amrap', 'emom'
  inicio date not null,
  fin date,
  es_descarga boolean not null default false
);

create table sesiones (
  id bigint generated always as identity primary key,
  fecha date not null default current_date,
  tipo_dia text not null,                        -- 'tiron', 'habilidades_empuje', 'piernas_velocidad'
  ciclo_id bigint references ciclos(id),
  energia smallint check (energia between 1 and 5),
  dolor_muscular smallint check (dolor_muscular between 1 and 5),
  sensacion_final smallint check (sensacion_final between 1 and 5),
  notas text
);

create table series_log (
  id bigint generated always as identity primary key,
  sesion_id bigint not null references sesiones(id) on delete cascade,
  ejercicio_id bigint not null references ejercicios(id),
  serie_n smallint not null,
  reps int,
  segundos int,
  lastre_kg numeric(5,1) default 0,
  costo smallint check (costo between 1 and 5),  -- 1 facil, 5 al limite
  notas text
);

-- Ultimo rendimiento por ejercicio (alimenta el generador)
create view ultimo_rendimiento as
select distinct on (sl.ejercicio_id)
  sl.ejercicio_id, e.nombre, s.fecha,
  max(sl.reps) over (partition by sl.sesion_id, sl.ejercicio_id) as mejor_serie_reps,
  max(sl.segundos) over (partition by sl.sesion_id, sl.ejercicio_id) as mejor_serie_seg
from series_log sl
join sesiones s on s.id = sl.sesion_id
join ejercicios e on e.id = sl.ejercicio_id
order by sl.ejercicio_id, s.fecha desc;

-- SEMILLA DE EJERCICIOS
insert into ejercicios (nombre, categoria, equipo, nivel, es_fijo, tipo_medida, objetivo_max, notas_tecnicas) values
-- Tiron
('Dominada negativa', 'tiron', '{barra}', 1, false, 'reps', 5, 'Subir con salto, bajar en 4-5 s'),
('Dominada estricta', 'tiron', '{barra}', 2, true, 'reps', 8, 'Sin balanceo, barbilla sobre la barra'),
('Dominada pecho a barra', 'tiron', '{barra}', 3, true, 'reps', 6, 'Llevar el pecho a la barra'),
('Dominada explosiva', 'tiron', '{barra}', 4, false, 'reps', 5, 'Tirar rapido y alto'),
('Transicion muscle-up', 'habilidad', '{barra}', 5, true, 'reps', 3, 'Pasar la barra bajo el pecho'),
('Chin-up', 'tiron', '{barra}', 2, false, 'reps', 8, 'Agarre supino'),
('Remo invertido', 'tiron', '{barra,trx}', 1, false, 'reps', 12, 'Cuerpo recto, escapulas juntas'),
('Dead hang', 'tiron', '{barra}', 1, false, 'segundos', 60, 'Hombros activos'),
-- Empuje
('Flexion', 'empuje', '{}', 1, false, 'reps', 15, 'Cuerpo en bloque'),
('Fondo en paralelas', 'empuje', '{paralelas}', 2, true, 'reps', 12, 'Bajar hasta 90 grados de codo'),
('Pike push-up', 'empuje', '{}', 2, false, 'reps', 10, 'Cadera alta, cabeza hacia adelante'),
('Flexion declinada', 'empuje', '{}', 2, false, 'reps', 12, 'Pies elevados'),
-- Habilidades
('Handstand en pared', 'habilidad', '{}', 2, true, 'segundos', 45, 'Pecho a la pared, cuerpo en linea'),
('L-sit con rodillas flexionadas', 'habilidad', '{paralelas}', 1, false, 'segundos', 20, 'Hombros deprimidos'),
('L-sit', 'habilidad', '{paralelas}', 2, true, 'segundos', 20, 'Piernas rectas'),
-- Core
('Hollow body hold', 'core', '{}', 1, false, 'segundos', 40, 'Zona lumbar pegada al suelo'),
('Plancha lateral', 'core', '{}', 1, false, 'segundos', 40, 'Cadera arriba'),
('Rodillas al pecho en paralelas', 'core', '{paralelas}', 1, false, 'reps', 15, 'Sin balanceo'),
('Dead bug', 'core', '{}', 1, false, 'reps', 10, 'Espalda baja pegada'),
-- Piernas
('Sentadilla bulgara con mancuernas', 'piernas', '{mancuernas}', 2, true, 'reps', 10, 'Bajada de 3 s'),
('Peso muerto rumano con mancuernas', 'piernas', '{mancuernas}', 1, false, 'reps', 12, 'Espalda neutra'),
('Cossack squat', 'piernas', '{}', 2, false, 'reps', 8, 'Talon apoyado'),
('Elevacion de talones', 'piernas', '{mancuernas}', 1, false, 'reps', 15, 'Pausa arriba'),
('Salto horizontal', 'piernas', '{}', 2, false, 'reps', 5, 'Aterrizaje controlado'),
-- Velocidad
('Sprint 30 m', 'velocidad', '{cancha}', 2, false, 'metros', 30, '95%, descanso completo'),
-- Movilidad
('Sentadilla profunda sostenida', 'movilidad', '{}', 1, false, 'segundos', 60, 'Talones en el suelo'),
('Escapulares colgado', 'movilidad', '{barra}', 1, false, 'reps', 10, 'Solo mover escapulas');

-- Cadena de progresion (dominada)
update ejercicios set siguiente_id = (select id from ejercicios where nombre = 'Dominada estricta') where nombre = 'Dominada negativa';
update ejercicios set siguiente_id = (select id from ejercicios where nombre = 'Dominada pecho a barra') where nombre = 'Dominada estricta';
update ejercicios set siguiente_id = (select id from ejercicios where nombre = 'Dominada explosiva') where nombre = 'Dominada pecho a barra';
update ejercicios set siguiente_id = (select id from ejercicios where nombre = 'Transicion muscle-up') where nombre = 'Dominada explosiva';
update ejercicios set siguiente_id = (select id from ejercicios where nombre = 'L-sit') where nombre = 'L-sit con rodillas flexionadas';
