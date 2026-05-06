# Checklist SEO — Veranova

Aplica este checklist antes de cerrar el JSON final. Si fallas en algún punto,
corrige antes de entregar.

## 1. Keyword principal

- [ ] Está en el `title` (preferiblemente al inicio o primer tercio).
- [ ] Está en el primer párrafo (primeras 100 palabras).
- [ ] Está en al menos un `<h2>` (literal o variante cercana).
- [ ] Está en `meta_description`.
- [ ] Está en `image_alt`.
- [ ] Aparece de 4 a 8 veces en el cuerpo (incluyendo variantes morfológicas y semánticas). No fuerces.
- [ ] Hay 3-5 keywords secundarias distribuidas naturalmente.

**Densidad orientativa**: ~0.8-1.5%. Si pasa de 2% suena a spam; reescribe.

## 2. Title (`title`)

- [ ] 50-65 caracteres (no más de 70 con espacios).
- [ ] Promesa concreta + keyword + diferenciador (año, número, beneficio).
- [ ] Sin clickbait engañoso.
- [ ] Sin nombre de marca al final salvo que aporte ("| Veranova" se salta para ahorrar caracteres; Shopify ya lo añade en algunos themes).

Ejemplos:
- ✅ `Cómo elegir un perfume para boda: guía olfativa 2026`
- ✅ `Notas de salida, corazón y fondo: la pirámide olfativa explicada`
- ❌ `Los 10 mejores perfumes` (genérico, sin keyword potente)
- ❌ `EL MEJOR perfume del MUNDO que TIENES que probar!!!` (clickbait)

## 3. Meta description (`meta_description`)

- [ ] 140-160 caracteres.
- [ ] Empieza con un verbo o pregunta que dispare la curiosidad.
- [ ] Contiene la keyword principal una vez.
- [ ] Promete valor concreto (lo que aprenderás o resolverás).
- [ ] No es un resumen pasivo del artículo.

Ejemplo:
- ✅ `Aprende a leer la pirámide olfativa de un perfume: cómo cambian salida, corazón y fondo, y por qué eso decide si una fragancia es para ti.` (157 chars)

## 4. Summary / Excerpt (`summary`)

- [ ] ≤160 caracteres.
- [ ] Lectura humana, no SEO. Es lo que se ve en la grilla del blog.
- [ ] Distinto a la `meta_description` (puede ser más narrativo).

## 5. Tags (`tags`)

- [ ] Array de 6-10 strings.
- [ ] Todos en minúsculas, sin tildes patológicas (mantén las naturales del español: `nicho`, `árabes`).
- [ ] Mezcla: 1-2 amplios (`perfumería`, `fragancias`), 3-4 específicos del tema (`perfumes nicho`, `notas amaderadas`), 1-2 estacionales/contextuales si aplican (`primavera 2026`, `regalos`).
- [ ] Sin duplicados ni sinónimos casi idénticos (`perfume` y `perfumes` cuenta como uno).

## 6. Estructura HTML

- [ ] No hay `<h1>` en `body_html`.
- [ ] Empieza con `<p>` (no con `<h2>`).
- [ ] Hay 4-6 `<h2>` distribuidos.
- [ ] `<h3>` solo donde haya 2+ subapartados.
- [ ] Nunca saltas niveles (no aparece un `<h3>` antes de un `<h2>`).
- [ ] Sin atributos `style=""`, sin clases CSS, sin `<script>`, sin `<style>`.
- [ ] Enlaces con `<a href="https://...">` válidos (sin `href="#"` ni placeholders).

## 7. FAQ

- [ ] Sección final con `<h2>Preguntas frecuentes</h2>`.
- [ ] 3-5 preguntas como `<h3>`.
- [ ] Cada respuesta es un `<p>` de 2-4 frases.
- [ ] Las preguntas suenan a búsquedas reales (empiezan por "¿cómo / qué / cuál / cuánto / se puede / cuándo").

## 8. Enlaces

- [ ] 3-6 enlaces a productos reales de la tienda con `anchor text` natural.
- [ ] 1-2 enlaces a la home o a una colección.
- [ ] 0 enlaces externos (salvo que el usuario lo pida explícitamente).
- [ ] Distribución: ningún enlace en los primeros 80 palabras (no parece SEO crudo); ningún bloque "productos relacionados" al final.
- [ ] Cada enlace usa una frase descriptiva, no "click aquí" / "este producto".

Detalle profundo: ver `internal-linking.md`.

## 9. Imagen de portada

- [ ] `image_prompt` está en inglés, describe escena editorial, ilumina cinematográficamente, sin texto en imagen.
- [ ] `image_alt` está en español, contiene la keyword principal, describe la escena (no es solo la keyword repetida).

Detalle: ver `image-brief.md`.

## 10. Longitud y profundidad

- [ ] ≥1500 palabras de cuerpo (objetivo 1800-2200).
- [ ] Cada `<h2>` tiene al menos 200 palabras de desarrollo.
- [ ] No hay secciones-pegote (un párrafo solo + foto). Si una sección no tiene cuerpo, fusiónala con la siguiente.

## 11. E-E-A-T (señales de autoridad)

- [ ] Hay al menos un dato verificable o un detalle técnico concreto (porcentajes orientativos de concentración, familias olfativas, comportamiento típico de notas).
- [ ] Hay al menos un consejo aplicable inmediatamente (un truco, una manera de probar, una regla de combinación).
- [ ] Tono de experiencia de primera mano, no recolección genérica.
- [ ] Sin afirmaciones falsas, médicas o garantías irreales.

## 12. Snippets enriquecidos (opcional, recomendado)

Si el tema lo pide, considera incluir:
- **Tabla** comparativa (HTML `<table>` simple) — bueno para comparativas y "mejores X".
- **Lista numerada** (`<ol>`) — bueno para "pasos" o "top X".
- **FAQ** (ya obligatoria) — Google la usa para *People also ask*.

> No incluyas JSON-LD ni schema markup en `body_html` — Shopify y el theme se
> encargan o se añade aparte. Concéntrate en HTML semántico limpio.

## 13. Validación final

```bash
python .claude/skills/veranova-article/scripts/validate_article.py article.json
```

Si imprime `OK ✓`, entrega. Si reporta errores, arréglalos antes de cerrar.
