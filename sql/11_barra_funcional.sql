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
