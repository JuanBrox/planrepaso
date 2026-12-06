# Misión Súper Repaso
1. Crea un repositorio privado en GitHub y sube app.py y requirements.txt.
2. En https://share.streamlit.io/ crea una app, selecciona el repositorio y app.py.
3. En Advanced settings > Secrets añade la contraseña familiar (recomendado) y opcionalmente el almacenamiento.

```toml
[auth]
password = "CAMBIA_ESTA_CONTRASEÑA"
```

Sin almacenamiento, los datos viven en la sesión: descarga JSON en Copias y restáuralo al volver. No publiques datos escolares de menores en repositorios públicos. Mantén la app privada.

## Guardado permanente opcional
Crea un proyecto Supabase. En SQL Editor ejecuta:
```sql
create table public.repaso (id text primary key, data jsonb not null);
alter table public.repaso enable row level security;
revoke all on public.repaso from anon, authenticated;
grant select, update on public.repaso to service_role;
insert into public.repaso values ('carla', '{}');
```
Antes de activar el almacenamiento, reemplaza el JSON vacío por una copia JSON descargada de la app (desde Table Editor, columna data). Añade en Secrets, además de auth:
```toml
[storage]
url = "https://TU-PROYECTO.supabase.co"
key = "TU_SERVICE_ROLE_KEY_LEGACY"
```
Nunca subas las claves a GitHub. La clave service_role tiene privilegios elevados; usa un proyecto exclusivo para esta app. No admite edición simultánea segura: el último guardado prevalece. No hay integración automática con correo; introduce las tareas manualmente.
