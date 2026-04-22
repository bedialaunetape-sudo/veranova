# Veranova — Publicación diaria automática de blog

Sistema que publica un artículo de blog **profesional, SEO y único cada día a las 7:00 AM**
en la tienda Shopify de [Veranova Fragrance](https://veranovafragrance.com). El objetivo
es aumentar tráfico orgánico, mejorar el posicionamiento en Google y ser citado por
motores de IA (ChatGPT, Perplexity, Gemini).

## ¿Qué hace exactamente?

Cada mañana, GitHub Actions ejecuta `scripts/publish_daily_article.py`, que:

1. **Lee el historial** (`data/published_topics.json`) y los títulos ya publicados
   en Shopify para evitar repetir cualquier tema.
2. **Investiga tendencias** de perfumería (vía SerpAPI Google Trends si hay clave;
   si no, usa el razonamiento de Claude con conocimiento actualizado).
3. **Pide a Claude** que elija un tema NUEVO en tendencia y escriba un artículo en
   español, ~1800-2200 palabras, optimizado SEO, con estructura H2/H3, FAQ y
   **3-6 enlaces internos a productos reales** de la tienda.
4. **Genera o busca una imagen de portada en alta resolución** (DALL-E 3 si está
   configurado, o Pexels/Unsplash como respaldo).
5. **Publica el artículo** en el blog de Shopify con título SEO, meta descripción,
   tags, autor e imagen de portada.
6. **Actualiza el historial** y lo commitea de vuelta al repo para no repetir nunca
   un tema.

## Configuración inicial (única vez)

### 1. Sube este repositorio a GitHub

Si todavía no está en GitHub, créalo (puede ser privado) y haz `git push`.

### 2. Configura los secretos en GitHub

Ve a **Settings → Secrets and variables → Actions → New repository secret** y
añade los siguientes:

| Nombre | Obligatorio | Descripción |
|---|---|---|
| `ANTHROPIC_API_KEY` | ✅ | Clave de la API de Claude. Obténla en https://console.anthropic.com |
| `SHOPIFY_ACCESS_TOKEN` | ✅ | El token que tienes en `shopify access token` (Admin API access token, empieza por `shpat_`). |
| `SHOPIFY_STORE_DOMAIN` | ✅ | Dominio `*.myshopify.com` de la tienda (ej. `veranovafragrance.myshopify.com`). |
| `OPENAI_API_KEY` | ⭐ recomendado | Para imágenes generadas con DALL-E 3 (alta calidad, hechas a medida). |
| `PEXELS_API_KEY` | opcional | Imágenes reales gratis. Alternativa a DALL-E. https://www.pexels.com/api/ |
| `UNSPLASH_ACCESS_KEY` | opcional | Otra alternativa de imágenes. https://unsplash.com/developers |
| `SERPAPI_KEY` | opcional | Si quieres datos reales de Google Trends. https://serpapi.com |

> Si no configuras ninguna fuente de imágenes, los artículos se publicarán sin
> portada. Recomiendo activar al menos `PEXELS_API_KEY` (gratis) o `OPENAI_API_KEY`.

### 3. Variables (opcionales) — `Settings → Variables → Actions`

| Nombre | Por defecto | Descripción |
|---|---|---|
| `SITE_URL` | `https://veranovafragrance.com` | URL pública usada para enlaces. |
| `ARTICLE_AUTHOR` | `Veranova Fragrance` | Autor mostrado en el artículo. |
| `SHOPIFY_BLOG_HANDLE` | (primer blog) | Handle del blog destino (ej. `news`). |
| `SHOPIFY_API_VERSION` | `2024-10` | Versión de la Admin API de Shopify. |
| `CLAUDE_MODEL` | `claude-sonnet-4-6` | Modelo. Usa `claude-opus-4-7` si quieres máxima calidad (más caro). |

### 4. Permisos necesarios del Access Token de Shopify

Asegúrate de que tu app privada / custom app tiene estos scopes:

- `read_products` — para enlazar productos en los artículos.
- `read_content`, `write_content` — para crear artículos y leer blogs existentes.

### 5. Zona horaria del cron

Por defecto el workflow corre a las **7:00 AM hora Colombia (UTC-5)**. Si tu zona
es distinta, edita `.github/workflows/daily-blog.yml` (hay ejemplos en los
comentarios para México, España, Argentina).

## Probar antes del primer día

Una vez configurados los secretos, ve a la pestaña **Actions** del repo, elige
"Publicar artículo diario en Veranova", pulsa **Run workflow** y marca
`dry_run = true`. Eso ejecuta TODO el flujo (incluyendo generación de artículo e
imagen) pero NO publica en Shopify; verás la previsualización en los logs.

Cuando estés conforme, vuelve a ejecutarlo con `dry_run = false` para publicar el
primer artículo de inmediato. A partir de ahí se ejecutará solo cada día.

## Cómo evita repetir artículos

Doble verificación:

1. **`data/published_topics.json`** se actualiza tras cada publicación exitosa y
   se commitea al repo. Claude recibe esta lista y tiene prohibido repetir.
2. Antes de generar, el script consulta los **títulos reales que ya existen en
   tu blog Shopify** (paginando hasta 2000) y también los pasa a Claude como
   "no repetir".

## Estructura del repo

```
.
├── .github/workflows/daily-blog.yml   # Cron + ejecución
├── scripts/
│   ├── publish_daily_article.py       # Lógica completa
│   └── requirements.txt
├── data/
│   └── published_topics.json          # Historial (lo actualiza el bot)
├── .gitignore
└── README.md
```

## Costos aproximados (por artículo / día)

- Claude Sonnet 4.6 (selección + redacción ~10k tokens): **~ USD 0.05 – 0.10**
- DALL-E 3 HD 1792×1024: **~ USD 0.12** (sólo si activas OpenAI)
- Pexels / Unsplash / SerpAPI tier gratis: **USD 0**
- GitHub Actions en repo público: **USD 0**

Total típico: **menos de USD 5 al mes** con configuración recomendada.

## Solución de problemas

- **"Falta la variable de entorno X"** → revisa que el secreto esté creado con el
  nombre exacto y vinculado al repo (no a un environment).
- **Shopify 401/403** → el token expiró o le faltan scopes (`write_content`).
- **Shopify 422** en `image.src` → la URL de imagen no es accesible públicamente
  o caducó. DALL-E entrega URLs válidas ~1 h, suficiente para que Shopify la
  ingiera. Si falla, el script reintenta con stock.
- **Artículo demasiado corto** → cambia `CLAUDE_MODEL` a `claude-opus-4-7`.
- **Quieres pausar las publicaciones** → desactiva el workflow desde Actions o
  comenta el bloque `schedule:` del YAML.

## Ejecutar localmente (desarrollo)

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r scripts/requirements.txt
export ANTHROPIC_API_KEY=...
export SHOPIFY_ACCESS_TOKEN=...
export SHOPIFY_STORE_DOMAIN=veranovafragrance.myshopify.com
export DRY_RUN=1   # para no publicar
python scripts/publish_daily_article.py
```
