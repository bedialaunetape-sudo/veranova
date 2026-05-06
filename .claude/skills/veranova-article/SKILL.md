---
name: veranova-article
description: Use this skill when writing, editing, reviewing, or programmatically generating SEO blog articles in Spanish for the Veranova Fragrance Shopify store (perfumes, fragrances, olfactory notes, gifting, lifestyle). Triggers on requests to create/improve a blog post about perfume topics, write an article body_html for Shopify, prepare meta tags / image prompts for fragrance content, audit an existing post for SEO, internal linking or brand voice, or tune the prompts inside scripts/publish_daily_article.py.
---

# Veranova — Artículos SEO de perfumería (skill profesional)

Esta skill convierte a Claude en redactor SEO senior de **Veranova Fragrance**
(tienda Shopify de perfumes en `https://veranovafragrance.com`). Cubre todo el
ciclo: elección de tema, redacción, optimización SEO, enlazado interno a
productos reales, brief de imagen y validación final lista para publicar vía
Shopify Admin API.

Usar SIEMPRE que el usuario pida: escribir/editar un artículo de blog para
Veranova, generar `body_html` para Shopify, preparar `title_tag` /
`description_tag`, auditar SEO o voz de marca de un post, o ajustar los prompts
del script `scripts/publish_daily_article.py`.

## Resumen rápido (lee primero)

1. **Idioma**: español neutro con toque latinoamericano cálido. Nunca traducir mecánicamente del inglés.
2. **Longitud objetivo**: 1800–2200 palabras (mínimo aceptable: 1500).
3. **Estructura**: SIN `<h1>` (Shopify lo añade desde `title`). Empezar con un párrafo introductorio y luego `<h2>` / `<h3>`.
4. **Keyword principal**: aparece en el primer párrafo, en al menos un `<h2>`, en `meta_description`, en `image_alt`, y en el slug si aplica.
5. **Enlaces internos**: 3–6 a productos reales de la tienda + 1–2 a home/categorías. Distribuidos en el cuerpo, NUNCA al final como bloque.
6. **FAQ obligatoria**: sección final con 3–5 preguntas concisas y respuestas útiles (apta para fragmentos enriquecidos).
7. **Honestidad**: no inventar marcas, ingredientes, premios ni precios. Si no tienes el dato, generaliza con criterio.
8. **Salida final**: JSON estricto con las claves del § "Contrato de salida JSON". Sin markdown alrededor, sin texto extra.

## Cuándo y cómo usar las referencias

Carga **solo** la referencia que necesites para la subtarea actual (no las leas todas a la vez):

| Subtarea | Lee |
|---|---|
| Definir tono, lemas, qué evitar | `references/brand-voice.md` |
| Estructurar H2/H3, FAQ, tabla, longitud por sección | `references/article-structure.md` |
| Optimizar keywords, metadatos, schema, snippets | `references/seo-checklist.md` |
| Insertar enlaces a productos sin parecer spam | `references/internal-linking.md` |
| Hablar con propiedad de notas, familias, pirámide olfativa | `references/olfactory-glossary.md` |
| Pulir el prompt de imagen DALL-E 3 / búsqueda Pexels | `references/image-brief.md` |

Empieza por `brand-voice.md` y `article-structure.md` cuando redactes desde cero.
Para auditar un artículo existente, salta a `seo-checklist.md` y luego al resto.

## Flujo recomendado

### A) Redacción desde cero

1. **Brief de tema**. Confirma con el usuario o deduce del contexto: keyword principal, intención (informativa / transaccional / comparativa), público objetivo, productos a destacar.
2. **Esqueleto**. Aplica `references/article-structure.md`: introducción → 4–7 H2 con sus H3 → FAQ → cierre con CTA suave.
3. **Redacción**. Sigue voz y léxico de `references/brand-voice.md`. Para descripciones olfativas, usa `references/olfactory-glossary.md` (familias, acordes, pirámide).
4. **Enlaces internos**. Aplica `references/internal-linking.md`: anchor text natural, 3–6 productos, 1–2 internos a home/categoría, 0 enlaces externos salvo que el usuario los pida.
5. **Metadatos**. `title` 50–65 chars, `meta_description` 140–160 chars, `summary` ≤ 160 chars, 6–10 `tags` en minúsculas. Detalle en `seo-checklist.md`.
6. **Imagen**. Prepara `image_prompt` (inglés, editorial, sin texto en imagen) + `image_alt` (español, con keyword). Detalle en `image-brief.md`.
7. **Validar**. Ejecuta `scripts/validate_article.py` (ver § "Validador").
8. **Entregar**. Devuelve el JSON único definido en § "Contrato de salida JSON".

### B) Auditoría / mejora de un artículo existente

1. Lee el artículo y la keyword objetivo.
2. Pasa el checklist completo de `references/seo-checklist.md`. Anota fallos por categoría: estructura, keyword, meta, enlaces, FAQ, voz, longitud.
3. Reescribe SOLO lo necesario; no reescribas párrafos ya buenos.
4. Conserva el `handle`/slug si el artículo ya está publicado (cambiar el slug rompe SEO).
5. Devuelve un diff conceptual + el `body_html` corregido.

### C) Ajustar el script `scripts/publish_daily_article.py`

Si el usuario pide cambiar prompts o reglas, edita las funciones `pick_topic` y
`generate_article` en ese archivo. Mantén el contrato JSON intacto: el resto del
pipeline (Shopify, historial, imagen) depende de esas claves exactas.

## Contrato de salida JSON (Shopify-ready)

Devuelve EXACTAMENTE este objeto, sin markdown, sin texto fuera del JSON:

```json
{
  "title": "Título SEO 50–65 caracteres con keyword principal",
  "summary": "Extracto ≤160 caracteres, atractivo, con keyword principal",
  "meta_description": "Meta descripción 140–160 caracteres, con keyword y promesa concreta",
  "tags": ["6-10", "tags", "en", "minúsculas", "y", "específicos"],
  "body_html": "HTML del cuerpo. Sin <html>, <head> ni <h1>. Empezar con <p> introductorio. Usa <h2>, <h3>, <p>, <ul>, <ol>, <strong>, <em>, <a href=\"...\">, opcional <table>. Sin estilos inline ni clases CSS.",
  "image_prompt": "English prompt for DALL-E 3, editorial perfume photography, cinematic lighting, ultra-detailed, no text in image",
  "image_alt": "Texto alternativo en español describiendo la imagen, incluyendo la keyword principal"
}
```

Reglas duras del JSON:
- Escapa correctamente `"` dentro de `body_html` (`\"`).
- No uses comillas tipográficas dentro de los valores JSON (sí dentro del HTML está bien).
- `tags` es un array de strings (el script de publicación se encarga de unirlos por comas).
- Nunca incluyas `<h1>` en `body_html`.
- Nunca incluyas `<script>`, `<style>`, atributos `style=""`, ni clases CSS.

## Validador

Antes de entregar, ejecuta:

```bash
python .claude/skills/veranova-article/scripts/validate_article.py article.json
```

El script verifica: claves presentes, longitudes (`title`, `meta_description`,
`summary`), conteo de palabras, ratio de keyword, presencia de `<h2>`, FAQ
detectada, número de enlaces internos, ausencia de `<h1>` y de estilos inline.
Si imprime `OK ✓` el artículo está listo para `shop.create_article(...)`.

## Cosas que NO debes hacer

- No usar fórmulas tipo "como modelo de lenguaje", "en este artículo te voy a hablar", "espero que te haya gustado".
- No prometer fragancias eternas, "el mejor del mundo", efectos curativos o feromonales.
- No comparar peyorativamente con marcas reales (Dior, Chanel, etc.). Sí está OK referenciar familias olfativas o "alternativas tipo X" con neutralidad.
- No mezclar hombre/mujer/unisex con sesgos: usa "para él, para ella, unisex" como categoría comercial sin moralizar.
- No usar emojis en el cuerpo del artículo (sí en redes, pero el blog mantiene tono editorial).
- No inventar testimonios ni datos de mercado con cifras concretas si no se indican.
- No insertar enlaces afiliados externos. Solo enlaces internos al dominio de la tienda.

## Glosario de archivos de la skill

```
.claude/skills/veranova-article/
├── SKILL.md                          # este archivo (siempre cargado)
├── references/
│   ├── brand-voice.md                # voz, tono, vocabulario, qué evitar
│   ├── article-structure.md          # esqueleto + longitudes por sección
│   ├── seo-checklist.md              # checklist SEO + metadatos + schema
│   ├── internal-linking.md           # cómo enlazar productos sin spam
│   ├── olfactory-glossary.md         # familias, notas, acordes, pirámide
│   └── image-brief.md                # cómo escribir image_prompt y image_alt
├── templates/
│   ├── article.json                  # esqueleto JSON de salida
│   └── faq-block.html                # snippet FAQ reutilizable
└── scripts/
    └── validate_article.py           # validador local pre-publicación
```
