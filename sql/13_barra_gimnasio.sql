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
