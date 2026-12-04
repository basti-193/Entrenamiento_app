-- AJUSTES GUARDADOS: tu equipo, dificultad, descansos y ejercicios que no quieres ver
create table if not exists ajustes (
  id text primary key,
  datos jsonb not null default '{}',
  actualizado timestamptz default now()
);
grant all on ajustes to service_role;
