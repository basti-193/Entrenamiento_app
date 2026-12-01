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
