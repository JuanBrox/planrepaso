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

## Versión 2.0
Sube también practice.py junto a app.py. Conserva los Secrets y la tabla existentes. El menú Practicar incluye nueve contenidos, explicaciones, ejemplos, rondas de cinco preguntas y resultados guardados en el mismo JSON de Supabase. Las fichas reales del colegio se introducen manualmente. Descarga una copia antes de actualizar.

## Versión 3
Sube los cinco archivos al mismo repositorio. Conserva Secrets y tabla existentes. Haz una copia JSON antes. Las fichas se comprimen y se guardan en el JSON de Supabase (límite agregado 8 MB de base64); no requiere bucket. Evita editar desde dos dispositivos a la vez. Dictados usan voz del navegador. La dificultad cambia las operaciones matemáticas, no las preguntas de Lengua. Las fichas de profesora se visualizan y descargan, sin OCR ni corrección automática. El temporizador funciona mientras la sesión está abierta. No se ha probado el despliegue remoto.

Versión 3.2: fichas ilustradas en color y selector de dificultad para matemáticas. Sustituir extras.py; sin cambios en Supabase.
