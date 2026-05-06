# Enlazado interno — productos y colecciones

## Reglas duras

- **3 a 6** enlaces a productos reales de la tienda.
- **1 a 2** enlaces a la home o a una colección/categoría.
- **0** enlaces externos (salvo petición explícita).
- Cada enlace tiene anchor text **descriptivo y natural**, jamás "click aquí" / "este producto" / la URL desnuda.
- Distribución: nunca todos al final. Reparte por el cuerpo donde el contexto los pida.
- Primer enlace: NO antes de los primeros ~80 palabras. Deja respirar la introducción.

## Cómo elegir qué producto enlazar

1. Lee la lista de productos disponibles que te entrega el contexto.
2. Para cada producto que consideres, evalúa: ¿la sección donde quiero enlazarlo trata de algo que este producto resuelve, ejemplifica o continúa?
3. Si el producto encaja en 2+ secciones, enlázalo solo en la más relevante.
4. Diversifica: no enlaces 6 veces el mismo producto. Reparte entre diferentes piezas.

## Anchor text — fórmulas que funcionan

✅ Descriptivo + sensorial:
- "una <a>fragancia amaderada con corazón especiado</a> como punto de partida"
- "explora <a>nuestra selección de perfumes nicho árabes</a>"
- "esta <a>versión en eau de parfum con sándalo y vainilla</a>"

✅ Por perfil de uso:
- "<a>una opción cálida para noche</a>"
- "<a>perfumes ligeros para el calor</a>"
- "<a>fragancias unisex para uso diario</a>"

✅ Por categoría:
- "<a>la colección completa de florales blancos</a>"
- "<a>todas las fragancias para él</a>"

❌ Evita siempre:
- "<a>haz click aquí</a>"
- "<a>este producto</a>"
- "<a>https://veranovafragrance.com/products/...</a>" (URL desnuda)
- "<a>compra ahora</a>"

## Patrones de inserción contextual

### Patrón "ejemplo concreto"

Después de explicar un concepto, ejemplifica con un producto:
> Las salidas cítricas brillantes son la firma de la familia hespéride. Un
> ejemplo claro en nuestra tienda es <a href="...">esta fragancia con bergamota
> y limón siciliano sobre fondo amaderado</a>, donde puedes oler con nitidez la
> transición desde la salida hasta el corazón.

### Patrón "recomendación por perfil"

Dentro de una sección de recomendaciones:
> **Si buscas un perfume de oficina que no canse a tus compañeros**, prueba
> <a href="...">una eau de parfum almizclada de proyección moderada</a>: huele
> limpia sin ser aburrida y aguanta una jornada completa.

### Patrón "alternativa dentro de la marca"

> Si esa familia te llama pero quieres más cuerpo, mira <a href="...">esta
> versión más oriental especiada</a>: misma idea, más densidad.

### Patrón "categoría / colección"

> Para conocer toda la familia de un vistazo, recorre
> <a href="...">nuestra selección completa de perfumes amaderados</a>.

## Construcción de URL

Los productos viven en `https://veranovafragrance.com/products/<handle>` y las
colecciones en `https://veranovafragrance.com/collections/<handle>`. La home es
`https://veranovafragrance.com/`. Usa SIEMPRE rutas absolutas con `https://`,
nunca relativas.

## Auditoría de enlaces (auto-check)

Antes de cerrar el JSON, cuenta:
- Nº de `<a href="...">`: debe ser 4-8.
- ¿Algún anchor text es "click aquí" o "este producto"? → reescríbelo.
- ¿Algún `<a>` aparece en los primeros 80 palabras? → muévelo.
- ¿Todos los enlaces apuntan al dominio `veranovafragrance.com`? → debe ser sí.
- ¿Hay un bloque "productos relacionados" al final? → elimínalo, son enlaces forzados.

## Caso especial: artículo sin productos disponibles

Si el contexto no te pasa lista de productos (ej. estás escribiendo en frío para
auditoría), usa `[ENLACE-PRODUCTO-X]` como placeholder y deja una nota al final
del JSON pidiendo que el operador sustituya con productos reales. NUNCA inventes
URLs `/products/<handle>` que no existan.
