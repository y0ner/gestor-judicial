-- Esquema inicial de Gestor Judicial (acceso cerrado por lista de miembros).
-- Para autorizar a un usuario creado en Supabase Auth, ejecuta desde el SQL Editor:
--   insert into public.miembros (user_id) select id from auth.users where email = '...';

create schema if not exists private;

-- Tablas de datos en public (minúsculas y snake_case).

create table if not exists public.procesos (
    id bigint generated always as identity primary key,
    categoria text not null check (categoria in ('institucional', 'particular', 'poder')),
    archivado boolean not null default false,
    numero integer,
    caja integer,
    nombre text not null default '',
    tipo_proceso text not null default '',
    radicado text not null default '',
    estado_actual text not null default '',
    anotaciones text not null default '',
    id_poder text not null default '',
    fecha_ultima timestamptz,
    creado_en timestamptz not null default now()
);

create table if not exists public.llamadas (
    id bigint generated always as identity primary key,
    proceso_id bigint references public.procesos(id) on delete set null,
    fecha_llamada timestamptz not null,
    radicado text not null default '',
    nombre text not null default '',
    tipo_proceso text not null default '',
    numero integer,
    caja integer,
    detalles text not null default '',
    creado_en timestamptz not null default now()
);

create table if not exists public.tareas (
    id bigint generated always as identity primary key,
    texto text not null,
    estado text not null default 'Pendiente' check (estado in ('Pendiente', 'Completada')),
    creado_en timestamptz not null default now()
);

create table if not exists public.cajas (
    numero integer primary key check (numero > 0)
);

create table if not exists public.tipos_estado (
    id bigint generated always as identity primary key,
    estado text not null,
    color text not null default 'default',
    creado_en timestamptz not null default now()
);

create table if not exists public.historial (
    id bigint generated always as identity primary key,
    radicado text not null,
    juzgado text not null,
    archivo_origen text not null,
    fecha timestamptz not null default now(),
    unique (radicado, archivo_origen)
);

-- Lista de usuarios autorizados para operar la aplicación.
create table if not exists public.miembros (
    user_id uuid primary key references auth.users(id) on delete cascade,
    creado_en timestamptz not null default now()
);

-- Índices para consultas frecuentes y unicidad sin distinción de mayúsculas.
create index if not exists procesos_categoria_archivado_idx
    on public.procesos (categoria, archivado);
create index if not exists procesos_radicado_idx
    on public.procesos (radicado);
create index if not exists llamadas_proceso_id_idx
    on public.llamadas (proceso_id);
create unique index if not exists tipos_estado_estado_lower_idx
    on public.tipos_estado (lower(estado));
create index if not exists historial_fecha_id_idx
    on public.historial (fecha desc, id desc);

-- Función de verificación de membresía en esquema privado (no expuesto en la API).
create or replace function private.es_miembro()
returns boolean
language sql
stable
security definer
set search_path = ''
as $$
    select exists (
        select 1
        from public.miembros
        where user_id = (select auth.uid())
    );
$$;

revoke all on schema private from public, anon;
grant usage on schema private to authenticated;
revoke execute on function private.es_miembro() from public, anon;
grant execute on function private.es_miembro() to authenticated;

-- RLS activado en las 7 tablas de public.
alter table public.procesos enable row level security;
alter table public.llamadas enable row level security;
alter table public.tareas enable row level security;
alter table public.cajas enable row level security;
alter table public.tipos_estado enable row level security;
alter table public.historial enable row level security;
alter table public.miembros enable row level security;

-- Políticas por operación para miembros autenticados.
create policy "procesos_select_miembros" on public.procesos
    for select to authenticated using ((select private.es_miembro()));
create policy "procesos_insert_miembros" on public.procesos
    for insert to authenticated with check ((select private.es_miembro()));
create policy "procesos_update_miembros" on public.procesos
    for update to authenticated
    using ((select private.es_miembro()))
    with check ((select private.es_miembro()));
create policy "procesos_delete_miembros" on public.procesos
    for delete to authenticated using ((select private.es_miembro()));

create policy "llamadas_select_miembros" on public.llamadas
    for select to authenticated using ((select private.es_miembro()));
create policy "llamadas_insert_miembros" on public.llamadas
    for insert to authenticated with check ((select private.es_miembro()));
create policy "llamadas_update_miembros" on public.llamadas
    for update to authenticated
    using ((select private.es_miembro()))
    with check ((select private.es_miembro()));
create policy "llamadas_delete_miembros" on public.llamadas
    for delete to authenticated using ((select private.es_miembro()));

create policy "tareas_select_miembros" on public.tareas
    for select to authenticated using ((select private.es_miembro()));
create policy "tareas_insert_miembros" on public.tareas
    for insert to authenticated with check ((select private.es_miembro()));
create policy "tareas_update_miembros" on public.tareas
    for update to authenticated
    using ((select private.es_miembro()))
    with check ((select private.es_miembro()));
create policy "tareas_delete_miembros" on public.tareas
    for delete to authenticated using ((select private.es_miembro()));

create policy "cajas_select_miembros" on public.cajas
    for select to authenticated using ((select private.es_miembro()));
create policy "cajas_insert_miembros" on public.cajas
    for insert to authenticated with check ((select private.es_miembro()));
create policy "cajas_update_miembros" on public.cajas
    for update to authenticated
    using ((select private.es_miembro()))
    with check ((select private.es_miembro()));
create policy "cajas_delete_miembros" on public.cajas
    for delete to authenticated using ((select private.es_miembro()));

create policy "tipos_estado_select_miembros" on public.tipos_estado
    for select to authenticated using ((select private.es_miembro()));
create policy "tipos_estado_insert_miembros" on public.tipos_estado
    for insert to authenticated with check ((select private.es_miembro()));
create policy "tipos_estado_update_miembros" on public.tipos_estado
    for update to authenticated
    using ((select private.es_miembro()))
    with check ((select private.es_miembro()));
create policy "tipos_estado_delete_miembros" on public.tipos_estado
    for delete to authenticated using ((select private.es_miembro()));

create policy "historial_select_miembros" on public.historial
    for select to authenticated using ((select private.es_miembro()));
create policy "historial_insert_miembros" on public.historial
    for insert to authenticated with check ((select private.es_miembro()));
create policy "historial_update_miembros" on public.historial
    for update to authenticated
    using ((select private.es_miembro()))
    with check ((select private.es_miembro()));
create policy "historial_delete_miembros" on public.historial
    for delete to authenticated using ((select private.es_miembro()));

create policy "miembros_select_propio" on public.miembros
    for select to authenticated using (user_id = (select auth.uid()));

-- Privilegios: nada para el rol público anónimo; miembros autenticados sobre tablas de datos.
revoke all on table public.procesos from public, anon;
revoke all on table public.llamadas from public, anon;
revoke all on table public.tareas from public, anon;
revoke all on table public.cajas from public, anon;
revoke all on table public.tipos_estado from public, anon;
revoke all on table public.historial from public, anon;
revoke all on table public.miembros from public, anon;

grant select, insert, update, delete on table public.procesos to authenticated;
grant select, insert, update, delete on table public.llamadas to authenticated;
grant select, insert, update, delete on table public.tareas to authenticated;
grant select, insert, update, delete on table public.cajas to authenticated;
grant select, insert, update, delete on table public.tipos_estado to authenticated;
grant select, insert, update, delete on table public.historial to authenticated;
grant select on table public.miembros to authenticated;
