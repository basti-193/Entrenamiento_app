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
