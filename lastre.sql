-- EJERCICIOS CON LASTRE (chaleco o cinturon)
insert into ejercicios (nombre, categoria, equipo, nivel, es_fijo, tipo_medida, objetivo_max, notas_tecnicas, seg_trabajo, seg_descanso) values
('Fondo en paralelas con lastre','empuje','{paralelas,lastre}',3,false,'reps',8,'Mismo rango que sin lastre; sube 1-2 kg al completar todas las series en el tope',40,90),
('Dominada con lastre','tiron','{barra,lastre}',4,false,'reps',6,'Solo cuando domines 8-10 estrictas; sube 1-2 kg al completar todas las series en el tope',45,90),
('Flexion con lastre','empuje','{lastre}',2,false,'reps',12,'Chaleco bien ajustado, cuerpo en bloque',35,60),
('Sentadilla bulgara con lastre','piernas','{mancuernas,lastre}',3,false,'reps',8,'Mancuernas mas lastre, bajada de 3 s; sube 1-2 kg al completar todas las series',45,90),
('Sentadilla con lastre','piernas','{lastre}',2,false,'reps',12,'Lastre bien ajustado, talones apoyados, rodillas alineadas',40,60)
on conflict (nombre) do nothing;
