-- INSTALACION COMPLETA PARA UNA BASE NUEVA (une los archivos 01 a 14 en orden).
-- Si tu base ya existe, NO uses este archivo: corre solo los archivos que te falten.

-- ===== 01_schema_base.sql =====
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

-- ===== 02_catalogo_ampliado.sql =====
-- CATALOGO AMPLIADO + TIEMPO ESTIMADO POR EJERCICIO
-- Correr en Supabase -> SQL Editor (despues del schema inicial)

alter table ejercicios add column if not exists seg_trabajo int not null default 40;
alter table ejercicios add column if not exists seg_descanso int not null default 60;

-- Ajustes de tiempo en ejercicios existentes
update ejercicios set seg_trabajo = 10, seg_descanso = 120 where nombre = 'Sprint 30 m';
update ejercicios set seg_trabajo = 15, seg_descanso = 60  where nombre = 'Salto horizontal';
update ejercicios set seg_trabajo = 12, seg_descanso = 90  where nombre = 'Dominada explosiva';
update ejercicios set seg_descanso = 90 where nombre in (
  'Dominada estricta','Dominada negativa','Dominada pecho a barra',
  'Fondo en paralelas','Sentadilla bulgara con mancuernas','Transicion muscle-up');

insert into ejercicios (nombre, categoria, equipo, nivel, es_fijo, tipo_medida, objetivo_max, notas_tecnicas, seg_trabajo, seg_descanso) values
-- Tiron y muscle-up
('Dominada con pausa arriba','tiron','{barra}',3,false,'reps',5,'Pausa de 2 s con la barbilla sobre la barra',45,90),
('Dominada arquero','tiron','{barra}',4,false,'reps',4,'Un brazo tira y el otro se extiende',45,90),
('Negativa de muscle-up','habilidad','{barra}',4,false,'reps',3,'Bajar lento pasando por la transicion',30,90),
('Muscle-up','habilidad','{barra}',6,true,'reps',3,'Tiron alto, transicion rapida y fondo',20,120),
('Fondo en barra recta','empuje','{barra}',3,false,'reps',8,'Apoyo sobre la barra con hombros adelante',35,90),
('Remo en TRX','tiron','{trx}',1,false,'reps',12,'Cuerpo recto, codos pegados al tronco',35,60),
('Remo con mancuerna a una mano','tiron','{mancuernas}',1,false,'reps',12,'Espalda neutra, sin rotar el tronco',40,60),
-- Empuje
('Flexion diamante','empuje','{}',2,false,'reps',12,'Manos juntas bajo el pecho',35,60),
('Flexion arquero','empuje','{}',3,false,'reps',6,'Un brazo flexiona y el otro queda estirado',40,60),
('Flexion pseudo planche','empuje','{}',3,false,'reps',8,'Manos junto a la cadera, hombros adelante',35,60),
('Flexion en TRX','empuje','{trx}',2,false,'reps',12,'Cuerpo en bloque, control en la bajada',35,60),
('Press militar con mancuernas','empuje','{mancuernas}',2,false,'reps',12,'Costillas abajo, sin arquear la espalda',40,60),
-- Habilidades
('Wall walk','habilidad','{}',1,false,'reps',5,'Caminar con los pies por la pared hasta el handstand',40,60),
('Handstand libre','habilidad','{}',3,true,'segundos',30,'Cuerpo en linea, controlar el balance con los dedos',30,60),
('Shoulder taps en plancha','habilidad','{}',1,false,'reps',20,'Cadera quieta al tocar el hombro',35,45),
('Planche lean','habilidad','{}',2,false,'segundos',20,'Hombros adelante de las manos, cuerpo rigido',20,60),
('Elevacion de piernas sentado','habilidad','{}',1,false,'segundos',30,'Sentado con piernas rectas, levantar los talones del suelo',20,45),
-- Core
('Elevacion de piernas colgado','core','{barra}',2,false,'reps',12,'Sin balanceo, piernas lo mas rectas posible',40,60),
('Toes to bar','core','{barra}',3,false,'reps',8,'Tocar la barra con los pies de forma controlada',40,60),
('Arch hold','core','{}',1,false,'segundos',30,'Boca abajo, levantar pecho y piernas',30,45),
('Farmer walk con mancuernas','core','{mancuernas}',1,false,'metros',40,'Postura erguida, hombros abajo',40,60),
('Kettlebell swing','piernas','{kettlebell}',2,false,'reps',15,'Bisagra de cadera, no sentadilla',35,60),
-- Piernas
('Sentadilla goblet con kettlebell','piernas','{kettlebell}',1,false,'reps',12,'Torso erguido, bajar con control',40,60),
('Pistol asistida en TRX','piernas','{trx}',2,false,'reps',6,'Usar el TRX solo para equilibrio',40,60),
('Pistol squat','piernas','{}',4,true,'reps',5,'Talon apoyado, rodilla alineada con el pie',40,90),
('Step-up con mancuernas','piernas','{mancuernas}',1,false,'reps',12,'Empujar con la pierna de arriba',40,60),
('Puente de gluteo con mancuerna','piernas','{mancuernas}',1,false,'reps',12,'Pausa arriba, costillas abajo',40,60),
('Curl femoral en TRX','piernas','{trx}',2,false,'reps',10,'Cadera alta durante todo el recorrido',35,60),
('Salto vertical','piernas','{}',2,false,'reps',5,'Aterrizaje suave, rodillas alineadas',15,60),
('Sentadilla con salto','piernas','{}',2,false,'reps',8,'Absorber el aterrizaje, sin hundir las rodillas',20,60),
-- Velocidad
('Sprint 50 m','velocidad','{cancha}',3,false,'metros',50,'Postura alta, brazos activos',8,180),
('Salida inclinada 10 m','velocidad','{cancha}',2,false,'metros',10,'Inclinacion del cuerpo y empuje potente',4,90),
('Skipping A','velocidad','{cancha}',1,false,'metros',20,'Rodilla alta, apoyo en la parte delantera del pie',15,30),
-- Movilidad
('Movilidad de tobillo en pared','movilidad','{}',1,false,'reps',10,'Rodilla hacia la pared sin levantar el talon',30,15),
('Estocada profunda (flexor de cadera)','movilidad','{}',1,false,'segundos',45,'Pelvis hacia adelante, gluteo contraido',45,15),
('Rotacion toracica','movilidad','{}',1,false,'reps',10,'Mover desde la espalda alta, cadera quieta',30,15),
('Apertura de piernas (pancake)','movilidad','{}',1,false,'segundos',60,'Espalda larga, sin forzar el rango',60,15)
on conflict (nombre) do nothing;

-- Cadenas de progresion nuevas
update ejercicios set siguiente_id = (select id from ejercicios where nombre = 'Muscle-up') where nombre = 'Transicion muscle-up';
update ejercicios set siguiente_id = (select id from ejercicios where nombre = 'Handstand en pared') where nombre = 'Wall walk';
update ejercicios set siguiente_id = (select id from ejercicios where nombre = 'Handstand libre') where nombre = 'Handstand en pared';
update ejercicios set siguiente_id = (select id from ejercicios where nombre = 'Pistol squat') where nombre = 'Pistol asistida en TRX';
update ejercicios set siguiente_id = (select id from ejercicios where nombre = 'Toes to bar') where nombre = 'Elevacion de piernas colgado';

-- ===== 03_planes_y_gimnasio.sql =====
-- PLANIFICADOR SEMANAL: equipo nuevo, ejercicios de gimnasio y tabla de planes
alter table ejercicios drop constraint if exists ejercicios_categoria_check;
alter table ejercicios add constraint ejercicios_categoria_check
  check (categoria in ('tiron','empuje','piernas','core','habilidad','velocidad','movilidad','hombro','locomocion','recuperacion'));

-- Kettlebell de 4 kg es muy liviana: estos ejercicios pasan a mancuerna de 14 kg
update ejercicios set equipo = '{mancuernas}', notas_tecnicas = 'Con mancuerna de 14 kg a dos manos'
  where nombre in ('Kettlebell swing','Sentadilla goblet con kettlebell');

insert into ejercicios (nombre, categoria, equipo, nivel, es_fijo, tipo_medida, objetivo_max, notas_tecnicas, seg_trabajo, seg_descanso) values
('Jalon al pecho en maquina','tiron','{maquina}',1,false,'reps',12,'Llevar la barra al pecho, sin balancear',40,60),
('Remo sentado en maquina','tiron','{maquina}',1,false,'reps',12,'Escapulas juntas al final',40,60),
('Curl de biceps con mancuernas','tiron','{mancuernas}',1,false,'reps',12,'Codos pegados, bajada lenta',35,60),
('Curl de biceps con banda','tiron','{bandas}',1,false,'reps',15,'Tension constante',35,45),
('Press de pecho en maquina','empuje','{maquina}',1,false,'reps',12,'Hombros atras y abajo',40,60),
('Press en suelo con mancuernas','empuje','{mancuernas}',1,false,'reps',12,'Codos a 45 grados del tronco',40,60),
('Aperturas con banda','empuje','{bandas}',1,false,'reps',15,'Brazos casi estirados, apretar el pecho',35,45),
('Extension de triceps en polea','empuje','{maquina}',1,false,'reps',12,'Codos fijos al costado',35,60),
('Press de hombros en maquina','hombro','{maquina}',1,false,'reps',12,'Sin arquear la espalda',40,60),
('Elevaciones laterales con mancuernas','hombro','{mancuernas}',1,false,'reps',15,'Subir hasta la altura del hombro',35,45),
('Face pull con banda','hombro','{bandas}',1,false,'reps',15,'Codos altos, abrir hacia afuera',35,45),
('Pajaros con mancuernas','hombro','{mancuernas}',1,false,'reps',15,'Torso inclinado, espalda neutra',35,45),
('Rueda abdominal','core','{rueda}',2,false,'reps',10,'Desde las rodillas, sin hundir la zona lumbar',30,60),
('Crunch en polea','core','{maquina}',1,false,'reps',15,'Enrollar el tronco, no tirar con los brazos',35,45),
('Pallof press con banda','core','{bandas}',1,false,'reps',12,'Resistir la rotacion',35,45),
('Extension de cuadriceps en maquina','piernas','{maquina}',1,false,'reps',15,'Pausa arriba',40,60),
('Salto al cajon bajo','piernas','{cajon}',2,false,'reps',6,'Cajon de 20 cm, bajar caminando',15,60)
on conflict (nombre) do nothing;

create table if not exists planes (
  semana_inicio date primary key,
  dias jsonb,
  texto text not null,
  creado timestamptz default now()
);
grant all on planes to service_role;

-- ===== 04_sentadillas.sql =====
-- SENTADILLAS DE PESO CORPORAL PARA LAS BISERIES DE LOS DIAS DE TIRON Y EMPUJE
insert into ejercicios (nombre, categoria, equipo, nivel, es_fijo, tipo_medida, objetivo_max, notas_tecnicas, seg_trabajo, seg_descanso) values
('Sentadilla normal','piernas','{}',1,false,'reps',15,'Talones apoyados, rodillas alineadas con los pies',40,60),
('Sentadilla con pausa abajo','piernas','{}',1,false,'reps',10,'Pausa de 2 s abajo, liviana',40,60),
('Sentadilla sumo','piernas','{}',1,false,'reps',15,'Pies abiertos, rodillas hacia afuera',40,60),
('Sentadilla isometrica','piernas','{}',1,false,'segundos',30,'Mantener la posicion a 90 grados',35,60)
on conflict (nombre) do nothing;

-- ===== 05_mejoras.sql =====
-- EJERCICIOS DE TUS RUTINAS QUE FALTABAN EN EL CATALOGO
insert into ejercicios (nombre, categoria, equipo, nivel, es_fijo, tipo_medida, objetivo_max, notas_tecnicas, seg_trabajo, seg_descanso) values
('Peso muerto unilateral con mancuerna','piernas','{mancuernas}',2,false,'reps',10,'Cadera hacia atras, espalda neutra',40,60),
('Elevacion de talones a una pierna','piernas','{}',2,false,'reps',15,'Rango completo, pausa arriba',40,60),
('Y raise en TRX','hombro','{trx}',1,false,'reps',10,'Brazos en Y, escapulas abajo',35,45),
('Face pull en TRX','hombro','{trx}',1,false,'reps',12,'Codos altos, abrir el pecho',35,45),
('Curl de biceps en TRX','tiron','{trx}',1,false,'reps',12,'Codos fijos, cuerpo recto',35,60),
('Fondos entre sillas','empuje','{}',1,false,'reps',12,'Codos hacia atras, hombros abajo',35,60),
('Bear crawl','movilidad','{}',1,false,'metros',20,'Rodillas cerca del suelo, cadera baja',30,30),
('Flexion escapular','movilidad','{}',1,false,'reps',10,'Solo mover las escapulas con los brazos estirados',30,15),
('Estiramiento de isquiotibiales','movilidad','{}',1,false,'segundos',45,'Espalda larga, sin rebotes',45,15)
on conflict (nombre) do nothing;

-- ===== 06_arreglo_remo_invertido.sql =====
-- El remo invertido exigia barra Y TRX a la vez; basta con una barra baja
update ejercicios set equipo = '{barra}', notas_tecnicas = 'Cuerpo recto bajo una barra baja, escapulas juntas'
  where nombre = 'Remo invertido';

-- ===== 07_ejercicios_funcionales.sql =====
-- LISTADO FUNCIONAL: tren inferior, locomocion, empuje, tiron, core, movilidad, potencia, habilidades y velocidad estatica
alter table ejercicios drop constraint if exists ejercicios_categoria_check;
alter table ejercicios add constraint ejercicios_categoria_check
  check (categoria in ('tiron','empuje','piernas','core','habilidad','velocidad','movilidad','hombro','locomocion','recuperacion'));

insert into ejercicios (nombre, categoria, equipo, nivel, es_fijo, tipo_medida, objetivo_max, notas_tecnicas, seg_trabajo, seg_descanso) values
-- Cuadriceps y rodillas
('Sissy squat','piernas','{}',3,false,'reps',10,'Rodillas adelante, torso inclinado hacia atras, con apoyo si hace falta',40,60),
('Curl nordico inverso','piernas','{}',2,false,'reps',8,'De rodillas, inclinar el torso hacia atras con control',40,60),
('ATG split squat','piernas','{}',2,false,'reps',10,'Rodilla adelante sobre el pie, rango completo',40,60),
('Shrimp squat','piernas','{}',4,false,'reps',5,'Pie trasero tomado, bajar la rodilla al suelo con control',40,90),
('Step down con cajon','piernas','{cajon}',1,false,'reps',12,'Bajar lento con una pierna, rodilla alineada',40,60),
('Skater squat','piernas','{}',3,false,'reps',8,'Bajar a una pierna con el otro pie atras',40,60),
('Hindu squat','piernas','{}',2,false,'reps',15,'Brazos en arco, ritmo fluido, talones se elevan',40,60),
('Sentadilla en pared (wall sit)','piernas','{}',1,false,'segundos',45,'Espalda a la pared, muslos a 90 grados',45,60),
-- Isquiotibiales y gluteos
('Nordic curl','piernas','{ancla}',4,false,'reps',5,'Bajar el torso con control, pies bien enganchados',40,90),
('Puente de gluteo a una pierna','piernas','{}',1,false,'reps',12,'Pausa arriba, cadera nivelada',40,60),
('Peso muerto rumano a una pierna','piernas','{}',2,false,'reps',10,'Bisagra de cadera, espalda neutra',40,60),
('Curl femoral deslizante','piernas','{}',2,false,'reps',10,'Talones sobre una toalla en piso liso, cadera arriba',35,60),
('Hip thrust a una pierna','piernas','{cajon}',2,false,'reps',10,'Espalda alta apoyada en el cajon, pausa arriba',40,60),
('Buenos dias','piernas','{}',1,false,'reps',12,'Manos tras la cabeza, bisagra con espalda neutra',35,60),
('Bisagra de cadera a una pierna','piernas','{}',1,false,'reps',10,'Pierna atras como contrapeso, cadera cuadrada',35,60),
('Caminata de isquios (walkouts)','piernas','{}',2,false,'reps',8,'Desde el puente, caminar los talones hacia afuera',35,60),
-- Potencia
('Salto tuck','piernas','{}',3,false,'reps',6,'Rodillas al pecho en el aire, aterrizaje suave',15,60),
('Salto skater (lateral)','piernas','{}',2,false,'reps',10,'Salto lateral a una pierna, aterrizaje controlado',20,60),
('Salto en split squat','piernas','{}',3,false,'reps',8,'Alternar piernas en el aire, aterrizaje suave',20,60),
('Salto pogo','piernas','{}',1,false,'reps',20,'Rebotes cortos con tobillos rigidos',20,45),
('Flexion explosiva','empuje','{}',3,false,'reps',6,'Empujar hasta despegar las manos',20,60),
('Flexion con palmada','empuje','{}',4,false,'reps',5,'Despegar y aplaudir, aterrizar con codos suaves',20,90),
-- Empuje
('Flexion hindu','empuje','{}',3,false,'reps',8,'Cadera arriba y pecho hacia adelante en un solo flujo',40,60),
('Flexion typewriter','empuje','{}',4,false,'reps',6,'Desplazarse de lado a lado con los brazos extendidos',40,60),
('Press de pecho en TRX','empuje','{trx}',2,false,'reps',12,'Cuerpo en bloque, codos a 45 grados',35,60),
('Extension de triceps en TRX','empuje','{trx}',2,false,'reps',12,'Codos fijos, cuerpo recto',35,60),
('Flexion en pino (handstand push-up)','empuje','{pared}',5,false,'reps',5,'En pared, bajar la cabeza con control',40,90),
-- Tiron
('Dominada typewriter','tiron','{barra}',5,false,'reps',4,'Desplazarse de lado a lado arriba de la barra',40,90),
('Dominada commando','tiron','{barra}',4,false,'reps',5,'Agarre lateral, cabeza alternando lados',40,90),
('T raise en TRX','hombro','{trx}',1,false,'reps',10,'Brazos en T, escapulas juntas',35,45),
-- Core
('Plancha lateral estrella','core','{}',3,false,'segundos',20,'Brazo y pierna arriba en plancha lateral',25,45),
('Bird dog','core','{}',1,false,'reps',10,'Brazo y pierna opuestos, cadera quieta',35,45),
('Body saw','core','{}',3,false,'reps',10,'Plancha balanceando adelante y atras, con toalla o deslizadores',35,60),
('Turkish get-up','core','{kettlebell}',2,false,'reps',5,'Lento y controlado, con la kettlebell de 4 kg',45,60),
('Bear plank','core','{}',1,false,'segundos',30,'Rodillas cerca del suelo, espalda plana',30,45),
('Elevacion de rodillas colgado','core','{barra}',1,false,'reps',12,'Sin balanceo',40,60),
('Dragon flag','core','{ancla}',5,false,'reps',4,'Cuerpo rigido, bajar con control',30,90),
('Limpiaparabrisas colgado','core','{barra}',5,false,'reps',6,'Piernas rectas, rotar desde el tronco',40,90),
-- Movilidad activa y fuerza articular
('Jefferson curl','movilidad','{}',3,false,'reps',8,'Sin carga, bajar vertebra a vertebra con piernas rectas',40,30),
('Pancake good morning','movilidad','{}',2,false,'reps',10,'Piernas abiertas, bisagra con espalda larga',40,30),
('Shoulder CARs','movilidad','{}',1,false,'reps',5,'Circulos lentos al maximo rango, por lado',40,15),
('Hip CARs','movilidad','{}',1,false,'reps',5,'Circulos lentos de cadera, por lado',40,15),
('Ankle CARs','movilidad','{}',1,false,'reps',10,'Circulos amplios de tobillo, por lado',30,15),
('90/90 hip switches','movilidad','{}',1,false,'reps',8,'Rotar las rodillas de un lado a otro sin usar las manos',40,15),
('Cossack hold','movilidad','{}',1,false,'segundos',30,'Posicion lateral profunda, talon apoyado',30,15),
('Wrist push-ups (muneca)','movilidad','{}',1,false,'reps',10,'Cargar peso en la muneca de forma progresiva, sin dolor',30,15),
('Elevacion de tibial (tibialis raise)','movilidad','{}',1,false,'reps',15,'Espalda a la pared, subir la punta de los pies',30,30),
('German hang','movilidad','{barra}',5,false,'segundos',15,'Progresion gradual, hombros activos, sin dolor',20,60),
('Skin the cat','movilidad','{barra}',5,false,'reps',3,'Progresion gradual y controlada',30,60),
('Puente (progresion)','movilidad','{}',3,false,'segundos',20,'Empujar con piernas y hombros, sin dolor lumbar',30,30),
-- Equilibrio y habilidades
('Crow pose','habilidad','{}',2,false,'segundos',20,'Rodillas sobre los triceps, mirada adelante',20,45),
('Frog stand','habilidad','{}',1,false,'segundos',20,'Rodillas sobre los codos, inclinar el peso adelante',20,45),
('Elbow lever','habilidad','{}',4,false,'segundos',10,'Cuerpo rigido sobre los codos',15,60),
('L-sit a tuck planche','habilidad','{paralelas}',5,false,'reps',3,'Transicion lenta con hombros adelante',25,90),
('Equilibrio a una pierna','habilidad','{}',1,false,'segundos',30,'Mirada fija, cadera nivelada',30,30),
('Pistol squat isometrico','habilidad','{}',4,false,'segundos',10,'Mantener abajo con el talon apoyado',15,60),
-- Locomocion
('Ape walk','locomocion','{}',1,false,'segundos',30,'Sentadilla profunda, mover manos y pies de forma alternada',30,30),
('Monkey walk','locomocion','{}',2,false,'segundos',30,'Caminar con el cuerpo bajo y las caderas altas',30,30),
('Crab walk','locomocion','{}',1,false,'segundos',30,'Pelvis arriba, avanzar con manos y pies',30,30),
('Lateral bear crawl','locomocion','{}',1,false,'segundos',30,'Rodillas bajas, desplazarse de lado',30,30),
('Duck walk','locomocion','{}',1,false,'segundos',30,'Sentadilla profunda, caminar manteniendo la altura',30,30),
('Beast reach','locomocion','{}',2,false,'segundos',30,'Desde la posicion de bestia, estirar un brazo al frente',30,30),
('Leopard crawl','locomocion','{}',2,false,'segundos',30,'Cuerpo pegado al suelo, avanzar con brazos y piernas',30,30),
('Inchworm','locomocion','{}',1,false,'segundos',30,'Caminar con las manos hasta la plancha y volver',30,30),
('Spiderman crawl','locomocion','{}',2,false,'segundos',30,'Llevar la rodilla al codo del mismo lado al avanzar',30,30),
('Ground flow','locomocion','{}',2,false,'segundos',30,'Encadenar posiciones en el suelo con fluidez',30,30),
('Sit through','locomocion','{}',2,false,'segundos',30,'Desde la plancha, pasar una pierna por debajo del cuerpo',30,30),
('Kick through','locomocion','{}',2,false,'segundos',30,'Desde cuadrupedia, pasar la pierna por delante con rotacion',30,30),
('Underswitch','locomocion','{}',3,false,'segundos',30,'Cambio de piernas por debajo con las manos apoyadas',30,30),
('Beast to crab','locomocion','{}',2,false,'segundos',30,'Transicion de cuadrupedia a cangrejo con rotacion',30,30),
-- Velocidad estatica para casa (sin espacio)
('Piques en el lugar','velocidad','{}',2,false,'segundos',30,'Maxima frecuencia de pies, brazos activos',30,60),
('Rodillas altas en el lugar','velocidad','{}',1,false,'segundos',30,'Rodillas a la altura de la cadera, ritmo rapido',30,60),
('Talones al gluteo en el lugar','velocidad','{}',1,false,'segundos',30,'Talones al gluteo, torso erguido',30,60),
('Skipping en el lugar','velocidad','{}',1,false,'segundos',30,'Skipping A, apoyo en la parte delantera del pie',30,60)
on conflict (nombre) do nothing;

-- ===== 08_agarres_dominadas.sql =====
-- VARIANTES DE AGARRE EN DOMINADAS
update ejercicios set notas_tecnicas = 'Agarre prono a la altura de los hombros, sin balanceo, barbilla sobre la barra'
  where nombre = 'Dominada estricta';
update ejercicios set notas_tecnicas = 'Agarre supino (palmas hacia ti), codos pegados, barbilla sobre la barra'
  where nombre = 'Chin-up';

insert into ejercicios (nombre, categoria, equipo, nivel, es_fijo, tipo_medida, objetivo_max, notas_tecnicas, seg_trabajo, seg_descanso) values
('Dominada agarre ancho','tiron','{barra}',3,false,'reps',6,'Manos mas anchas que los hombros, codos hacia abajo y atras',45,90),
('Dominada agarre neutro','tiron','{agarre_neutro}',2,false,'reps',8,'Palmas enfrentadas en agarres paralelos, codos pegados',45,90)
on conflict (nombre) do nothing;

-- ===== 09_atleta_barra.sql =====
-- RUTINA DE PIERNAS DE ATLETA: barra olimpica, potencia, cambio de direccion y prevencion (futbol)
insert into ejercicios (nombre, categoria, equipo, nivel, es_fijo, tipo_medida, objetivo_max, notas_tecnicas, seg_trabajo, seg_descanso) values
('Peso muerto rumano con barra','piernas','{barra_olimpica}',2,false,'reps',8,'Bisagra de cadera, barra pegada a las piernas, espalda neutra',45,60),
('Peso muerto con barra','piernas','{barra_olimpica}',3,false,'reps',6,'Barra desde el suelo, espalda neutra, empujar el suelo con las piernas',45,90),
('Sentadilla frontal con barra','piernas','{barra_olimpica,rack}',3,false,'reps',8,'Codos altos, torso erguido, profundidad con control',45,90),
('Sentadilla trasera con barra','piernas','{barra_olimpica,rack}',3,false,'reps',8,'Barra sobre la espalda alta, rodillas alineadas, torso firme',45,90),
('Clean colgado (hang power clean)','piernas','{barra_olimpica}',4,false,'reps',4,'Tecnica primero: empezar liviano, idealmente con discos de goma y un entrenador',30,90),
('Sentadilla bulgara con salto','piernas','{}',3,false,'reps',5,'Despegar con la pierna delantera, aterrizaje suave',20,60),
('Salto horizontal a una pierna','piernas','{}',3,false,'reps',4,'Aterrizar estable 2 s, rodilla alineada',20,60),
('Zancada lateral','piernas','{}',1,false,'reps',10,'Cadera atras, empujar con la pierna que flexiona',40,60),
('Zancada caminando con mancuernas','piernas','{mancuernas}',2,false,'reps',12,'Paso largo, torso erguido, rodilla trasera cerca del suelo',40,60),
('Aterrizaje controlado desde cajon','piernas','{cajon}',2,false,'reps',6,'Caer en media sentadilla y estabilizar 2 s, rodillas alineadas',20,45),
('Pasos laterales rapidos en el lugar','velocidad','{}',1,false,'segundos',30,'Pasos cortos y explosivos de lado a lado, peso adelante',30,60)
on conflict (nombre) do nothing;

-- ===== 10_lastre.sql =====
-- EJERCICIOS CON LASTRE (chaleco o cinturon)
insert into ejercicios (nombre, categoria, equipo, nivel, es_fijo, tipo_medida, objetivo_max, notas_tecnicas, seg_trabajo, seg_descanso) values
('Fondo en paralelas con lastre','empuje','{paralelas,lastre}',3,false,'reps',8,'Mismo rango que sin lastre; sube 1-2 kg al completar todas las series en el tope',40,90),
('Dominada con lastre','tiron','{barra,lastre}',4,false,'reps',6,'Solo cuando domines 8-10 estrictas; sube 1-2 kg al completar todas las series en el tope',45,90),
('Flexion con lastre','empuje','{lastre}',2,false,'reps',12,'Chaleco bien ajustado, cuerpo en bloque',35,60),
('Sentadilla bulgara con lastre','piernas','{mancuernas,lastre}',3,false,'reps',8,'Mancuernas mas lastre, bajada de 3 s; sube 1-2 kg al completar todas las series',45,90),
('Sentadilla con lastre','piernas','{lastre}',2,false,'reps',12,'Lastre bien ajustado, talones apoyados, rodillas alineadas',40,60)
on conflict (nombre) do nothing;

-- ===== 11_barra_funcional.sql =====
-- BARRA OLIMPICA FUNCIONAL: potencia, rotacion (landmine), transferencia
-- Los ejercicios de carga pesada ahora exigen tambien "discos"; los de velocidad y tecnica sirven con la barra sola
update ejercicios set equipo = '{barra_olimpica,discos}' where nombre in ('Peso muerto rumano con barra','Peso muerto con barra');
update ejercicios set equipo = '{barra_olimpica,rack,discos}' where nombre in ('Sentadilla frontal con barra','Sentadilla trasera con barra');

insert into ejercicios (nombre, categoria, equipo, nivel, es_fijo, tipo_medida, objetivo_max, notas_tecnicas, seg_trabajo, seg_descanso) values
('Salto con encogimiento con barra (jump shrug)','piernas','{barra_olimpica}',3,false,'reps',5,'Extension triple de cadera, rodilla y tobillo; barra pegada al cuerpo, maxima velocidad',15,90),
('Tiron alto con barra (high pull)','piernas','{barra_olimpica}',3,false,'reps',5,'Cadera potente, codos altos y hacia afuera, barra pegada al cuerpo',15,90),
('Push press con barra','empuje','{barra_olimpica}',3,false,'reps',6,'Impulso de piernas y empuje sobre la cabeza; lleva la barra a los hombros antes de empezar',20,90),
('Rotacion con barra en landmine','core','{barra_olimpica}',2,false,'reps',10,'Extremo de la barra en una esquina con una toalla; girar desde las caderas con brazos extendidos, por lado',35,45),
('Golpe con barra en landmine','core','{barra_olimpica}',3,false,'reps',8,'Empujar la barra con un brazo rotando cadera y torso, como un golpe; por lado',20,60),
('Press en landmine a una mano','empuje','{barra_olimpica}',2,false,'reps',10,'Ligera rotacion del torso hacia la barra, por lado',35,60),
('Remo en landmine a una mano','tiron','{barra_olimpica}',2,false,'reps',10,'Espalda neutra, tirar el codo hacia la cadera, por lado',35,60),
('Zancada con rotacion en landmine','piernas','{barra_olimpica}',3,false,'reps',8,'Zancada con giro de torso hacia la pierna delantera, por lado',40,60),
('Peso muerto rumano a una pierna con barra','piernas','{barra_olimpica}',3,false,'reps',8,'Barra liviana, bisagra de cadera con equilibrio, por pierna',40,60)
on conflict (nombre) do nothing;

-- ===== 12_recuperacion.sql =====
-- RECUPERACION: yoga, flexibilidad y estiramientos para dias de carga acumulada
alter table ejercicios drop constraint if exists ejercicios_categoria_check;
alter table ejercicios add constraint ejercicios_categoria_check
  check (categoria in ('tiron','empuje','piernas','core','habilidad','velocidad','movilidad','hombro','locomocion','recuperacion'));

insert into ejercicios (nombre, categoria, equipo, nivel, es_fijo, tipo_medida, objetivo_max, notas_tecnicas, seg_trabajo, seg_descanso) values
('Respiracion diafragmatica','recuperacion','{}',1,false,'segundos',90,'Acostado, inhalar 4 s por la nariz y exhalar 6 s con las manos sobre el abdomen',90,0),
('Gato-vaca','recuperacion','{}',1,false,'reps',10,'Movimiento lento coordinado con la respiracion',40,10),
('Postura del nino','recuperacion','{}',1,false,'segundos',45,'Cadera hacia los talones, frente apoyada, respirar hacia la espalda',45,10),
('Perro boca abajo','recuperacion','{}',1,false,'segundos',45,'Cadera alta, talones hacia el suelo sin forzar',45,10),
('Cobra suave (esfinge)','recuperacion','{}',1,false,'segundos',40,'Antebrazos apoyados, pecho abierto, sin comprimir la zona lumbar',40,10),
('Torsion supina','recuperacion','{}',1,false,'segundos',45,'Rodillas hacia un lado, hombros pegados al suelo; por lado',45,10),
('Estocada baja (flexor de cadera)','recuperacion','{}',1,false,'segundos',45,'Pelvis hacia adelante, gluteo contraido; por lado',45,10),
('Paloma (gluteo)','recuperacion','{}',1,false,'segundos',45,'Tibia adelante, torso hacia el suelo sin dolor; por lado',45,10),
('Figura 4 (gluteo)','recuperacion','{}',1,false,'segundos',45,'Acostado, tobillo sobre la rodilla contraria; por lado',45,10),
('Mariposa','recuperacion','{}',1,false,'segundos',45,'Plantas juntas, rodillas hacia abajo sin forzar',45,10),
('Aductores en rana','recuperacion','{}',1,false,'segundos',45,'En cuadrupedia, rodillas abiertas, cadera hacia atras',45,10),
('Isquios sentado','recuperacion','{}',1,false,'segundos',45,'Espalda larga, inclinarse desde la cadera; por lado',45,10),
('Cuadriceps acostado de lado','recuperacion','{}',1,false,'segundos',45,'Talon hacia el gluteo, cadera neutra; por lado',45,10),
('Gemelos en pared','recuperacion','{}',1,false,'segundos',45,'Talon apoyado, rodilla extendida; por lado',45,10),
('Estiramiento de pecho en marco de puerta','recuperacion','{}',1,false,'segundos',40,'Antebrazo apoyado, avanzar el cuerpo con suavidad; por lado',40,10),
('Estiramiento de dorsal en pared','recuperacion','{}',1,false,'segundos',40,'Manos en la pared, cadera atras, pecho hacia el suelo',40,10),
('Estiramiento de biceps en pared','recuperacion','{}',1,false,'segundos',30,'Palma en la pared, girar el cuerpo con suavidad; por lado',30,10),
('Estiramiento de antebrazos','recuperacion','{}',1,false,'segundos',30,'Palmas hacia arriba y hacia abajo sobre el suelo, con poco peso',30,10),
('Estiramiento de triceps','recuperacion','{}',1,false,'segundos',30,'Codo arriba, mano detras de la cabeza; por lado',30,10),
('Estiramiento de hombro posterior','recuperacion','{}',1,false,'segundos',30,'Brazo cruzado sobre el pecho; por lado',30,10),
('Estiramiento de muneca','recuperacion','{}',1,false,'segundos',30,'Apoyo suave sobre las palmas, sin dolor',30,10),
('Colgado pasivo relajado','recuperacion','{barra}',1,false,'segundos',30,'Colgarse relajado dejando que los hombros se estiren',30,15),
('Piernas en la pared','recuperacion','{}',1,false,'segundos',120,'Acostado con las piernas apoyadas en la pared, respiracion lenta',120,0),
('Savasana','recuperacion','{}',1,false,'segundos',120,'Boca arriba, relajar todo el cuerpo y respirar lento',120,0)
on conflict (nombre) do nothing;

-- ===== 13_barra_gimnasio.sql =====
-- GIMNASIO TRADICIONAL CON BARRA + LEVANTAMIENTOS OLIMPICOS (clean, jerk, arranque)
-- Equipo nuevo: "banco". Los de carga pesada exigen tambien "discos"; con barra sola solo practicas tecnica
insert into ejercicios (nombre, categoria, equipo, nivel, es_fijo, tipo_medida, objetivo_max, notas_tecnicas, seg_trabajo, seg_descanso) values
-- Empuje y hombro
('Press de hombros de pie con barra','hombro','{barra_olimpica}',2,false,'reps',8,'Barra a los hombros con un clean desde el suelo; costillas abajo, gluteos firmes',40,60),
('Press banca con barra','empuje','{barra_olimpica,banco,rack,discos}',2,false,'reps',8,'Escapulas atras y abajo, pies firmes; solo con rack o ayudante',40,90),
('Press inclinado con barra','empuje','{barra_olimpica,banco,rack,discos}',3,false,'reps',8,'Banco a 30-45 grados, codos a 45 grados del tronco; solo con rack o ayudante',40,90),
('Press cerrado con barra','empuje','{barra_olimpica,banco,rack,discos}',3,false,'reps',10,'Manos al ancho de los hombros, codos cerca del cuerpo; solo con rack o ayudante',40,60),
('Thruster con barra','piernas','{barra_olimpica}',3,false,'reps',8,'Sentadilla frontal y press en un solo movimiento; empezar liviano',40,60),
-- Espalda y biceps
('Remo con barra (inclinado)','tiron','{barra_olimpica,discos}',2,false,'reps',8,'Torso a 45 grados, espalda neutra, tirar hacia el abdomen',40,60),
('Curl de biceps con barra','tiron','{barra_olimpica}',1,false,'reps',10,'Codos pegados al cuerpo, sin balancear',35,60),
-- Piernas y cadera
('Hip thrust con barra','piernas','{barra_olimpica,banco,discos}',2,false,'reps',10,'Espalda alta apoyada en el banco, pausa arriba, mentón hacia el pecho',40,60),
('Buenos dias con barra','piernas','{barra_olimpica,rack,discos}',3,false,'reps',8,'Barra sobre la espalda alta, bisagra de cadera con espalda neutra',40,60),
('Zancada con barra','piernas','{barra_olimpica,rack,discos}',3,false,'reps',8,'Paso largo, torso erguido, rodilla trasera cerca del suelo',40,60),
-- Levantamientos olimpicos (aprender con un entrenador; ocultos hasta subir la dificultad a 4)
('Clean desde el suelo (power clean)','piernas','{barra_olimpica}',4,false,'reps',3,'Barra pegada al cuerpo, triple extension, recibir en cuarto de sentadilla; tecnica primero',20,90),
('Clean completo (squat clean)','piernas','{barra_olimpica}',5,false,'reps',2,'Recibir la barra en sentadilla frontal completa; solo con tecnica dominada',20,120),
('Push jerk','empuje','{barra_olimpica}',4,false,'reps',3,'Desde los hombros: flexion corta de piernas, empujar la barra y recibirla con brazos bloqueados',20,90),
('Jerk con split','empuje','{barra_olimpica}',4,false,'reps',3,'Impulso de piernas y recibir en tijera con brazos bloqueados y torso firme',20,90),
('Clean y jerk','piernas','{barra_olimpica}',5,false,'reps',2,'Clean a los hombros y jerk sobre la cabeza; tecnica de cada parte por separado primero',20,120),
('Arranque de potencia (power snatch)','piernas','{barra_olimpica}',5,false,'reps',2,'Agarre ancho, de piso a sobre la cabeza en un solo movimiento; con entrenador',20,120)
on conflict (nombre) do nothing;

-- ===== 14_ajustes_guardados.sql =====
-- AJUSTES GUARDADOS: tu equipo, dificultad, descansos y ejercicios que no quieres ver
create table if not exists ajustes (
  id text primary key,
  datos jsonb not null default '{}',
  actualizado timestamptz default now()
);
grant all on ajustes to service_role;
