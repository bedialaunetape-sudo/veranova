# Estructura del artículo

## Esqueleto recomendado (1800–2200 palabras)

```
[Introducción]                       ~120-180 palabras   (sin H2)
<h2> Sección 1                       ~250-350 palabras
<h2> Sección 2                       ~250-350 palabras
  <h3> Subapartado opcional
  <h3> Subapartado opcional
<h2> Sección 3                       ~250-350 palabras
<h2> Sección 4 (a menudo "comparativa" o "tabla")  ~300 palabras + tabla
<h2> Sección 5 (opcional)            ~250 palabras
<h2> Preguntas frecuentes            ~250-350 palabras   (3-5 Q/A)
[Cierre / CTA suave]                 ~80-120 palabras    (sin H2 o con H2 corto)
```

Total: 4–6 H2 + FAQ + cierre. No abuses de H3: solo cuando una sección tenga
2 o más subtemas claros.

## Reglas duras

- **Nunca incluyas `<h1>`**. Shopify lo añade automáticamente desde el `title`.
- Empieza con un `<p>` introductorio, NO con un `<h2>`.
- Párrafos cortos: 2–4 frases máximo. La web no perdona los muros de texto.
- Listas (`<ul>`, `<ol>`) cuando enumeras 3+ ítems comparables.
- Una `<table>` simple si comparas atributos (familia, longevidad, ocasión, género).
- Negritas (`<strong>`) en términos técnicos clave la primera vez que aparecen y en frases-resumen de cada sección.
- Cursivas (`<em>`) para nombres de fragancias, marcas o conceptos extranjeros (*sillage*, *dry-down*).

## Tipos de artículo y plantilla mental

### 1. Guía / "Cómo elegir"
H2 sugeridos:
1. Qué es exactamente [tema] — definición clara
2. Los criterios que de verdad importan — 3-5 criterios
3. Errores comunes al elegir — anti-patrones
4. Recomendaciones por perfil — listas con enlaces a producto
5. Preguntas frecuentes

### 2. Comparativa / "X vs Y"
1. La pregunta real detrás de la comparación
2. Cómo se distinguen al oler — descripción olfativa
3. Tabla comparativa (familia, notas, longevidad, ocasión, precio aprox.)
4. Cuál elegir según tu perfil
5. Alternativas dentro de Veranova
6. FAQ

### 3. Lista / "Top X" o "Mejores Y para Z"
1. Qué hace que un perfume sea bueno para [Z]
2. La selección (3-7 ítems numerados como `<h3>` o como elementos de `<ol>`)
3. Cómo combinarlos / capa olfativa (si aplica)
4. Cómo elegir el tuyo
5. FAQ

### 4. Educativo / "Qué es X" (familia, nota, técnica)
1. Origen y definición
2. Cómo se reconoce al oler — 2-3 ejemplos memorables
3. Con qué se combina (acordes vecinos)
4. Cuándo y cómo llevarlo
5. Piezas de la tienda donde aparece
6. FAQ

### 5. Estacional / "Perfumes para [estación/ocasión]"
1. Qué cambia químicamente con el clima/contexto
2. Familias olfativas que funcionan
3. Recomendaciones concretas por intensidad
4. Cómo aplicarlos para que rindan más
5. Errores estacionales típicos
6. FAQ

## Estructura de un párrafo modelo

1. **Frase ancla**: idea principal en una línea.
2. **Desarrollo**: 1-2 frases que explican o ejemplifican.
3. **Detalle sensorial o dato**: aterriza con algo concreto (una nota, un porcentaje aproximado, una escena).
4. **Puente** (opcional): conecta con la siguiente idea.

Ejemplo:
> La longevidad no depende solo del precio. Una fórmula con 18-22% de
> concentración en *eau de parfum* puede rendir más que un *parfum* mal
> equilibrado, porque las notas de fondo son las que aguantan: ámbar, sándalo,
> almizcles blancos. Por eso muchos perfumes "potentes" son en realidad
> perfumes con un fondo bien construido.

## Bloque FAQ (formato)

```html
<h2>Preguntas frecuentes</h2>
<h3>¿Pregunta concreta del usuario?</h3>
<p>Respuesta directa de 2-4 frases. Empieza por la respuesta, no por
preámbulos. Si aporta, enlaza a un producto o sección.</p>
<h3>¿Otra pregunta?</h3>
<p>...</p>
```

3 a 5 preguntas. Las preguntas deben sonar a búsquedas reales en Google
(empieza por "¿cómo", "¿cuánto", "¿cuál", "¿qué", "¿se puede").

## Cierre

Una idea final + CTA suave. Sin "¡compra ya!". Ejemplo:
> Empezar por una sola pieza de la familia que más te resuene es mejor que
> intentar tener "el armario completo". Si te llamó algún perfil de los que
> recorrimos, [explora la colección completa](URL) y prueba uno; los demás
> esperarán.
