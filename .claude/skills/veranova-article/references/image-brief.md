# Brief de imagen — `image_prompt` y `image_alt`

## `image_prompt` (en INGLÉS, para DALL-E 3 / búsqueda Pexels)

Objetivo: imagen editorial digna de campaña de perfume premium. **Sin texto en
imagen**, sin watermark, sin caras genéricas centradas, sin manos torcidas.

### Plantilla recomendada

```
Editorial product photography, [main subject: perfume bottle / scene],
[setting / props], [lighting], [color palette], [mood], [camera detail],
ultra-detailed, high resolution, no text, no watermark, no logo, no faces.
```

### Bloques que casi siempre conviene incluir

- **Sujeto principal**: "amber glass perfume bottle on marble surface", "minimalist crystal flacon", "rose petals scattered around a perfume bottle", "abstract scene without bottle of [scent description]".
- **Escena/props**: marble, linen, silk drapery, dried flowers, smoke trails, citrus halves, oud wood chips, candle, mirror, antique tray.
- **Iluminación**: "cinematic lighting", "soft side light", "golden hour rim light", "low key chiaroscuro", "diffused morning light through linen curtain".
- **Paleta**: "warm amber and ivory tones", "cool sage and porcelain", "deep burgundy and gold", "powdery beige with rose accents".
- **Ánimo**: "minimalist", "opulent", "serene", "mysterious", "romantic", "modern editorial".
- **Detalle de cámara**: "shot on 85mm, shallow depth of field", "macro detail of liquid catching light".

### Restricciones obligatorias (incluir SIEMPRE al final)

- `no text in image`
- `no watermark`
- `no logo`
- `no human faces` (DALL-E genera caras desproporcionadas a menudo; mejor evitarlas; manos y brazos sí pueden funcionar si los pides bien recortados)
- `photorealistic, ultra-detailed, high resolution`

### Ejemplos completos

**Perfume oriental especiado**:
> Editorial product photography of an amber glass perfume bottle on a dark walnut tray, surrounded by dried rose petals, cinnamon sticks and saffron threads, low key chiaroscuro lighting with a single warm golden rim light from the right, deep burgundy and gold palette, opulent mysterious mood, shot on 85mm with shallow depth of field, ultra-detailed, photorealistic, high resolution, no text, no watermark, no logo, no human faces.

**Perfume floral blanco para boda**:
> Editorial product photography of a minimalist crystal perfume flacon on white silk drapery, fresh tuberose and gardenia flowers softly out of focus around it, diffused morning light through linen curtain, soft ivory and pale green palette, serene romantic mood, shot on 100mm macro with shallow depth of field, ultra-detailed, photorealistic, high resolution, no text, no watermark, no logo, no human faces.

**Perfume cítrico amaderado verano**:
> Editorial product photography of a clear glass perfume bottle on travertine stone next to fresh bergamot halves and cedar shavings, bright Mediterranean noon light with hard shadows, fresh lemon yellow and warm beige palette, vivid clean modern mood, shot on 50mm, ultra-detailed, photorealistic, high resolution, no text, no watermark, no logo, no human faces.

## `image_alt` (en ESPAÑOL)

Objetivo: accesibilidad real + SEO. No es un keyword stuffing, es una
descripción honesta de la imagen que además contiene la keyword principal.

### Reglas

- 80-140 caracteres.
- En español.
- Contiene la keyword principal de forma natural.
- Describe lo que se ve, no lo que el artículo dice.
- No empieces con "Imagen de" / "Foto de" (Google ya sabe que es una imagen).

### Ejemplos

- ✅ `Frasco de perfume oriental especiado sobre bandeja de madera oscura con pétalos de rosa y hebras de azafrán` (108 chars)
- ✅ `Botella minimalista de perfume floral blanco sobre seda con jazmín y gardenia desenfocados al fondo` (98 chars)
- ❌ `perfume oriental especiado` (es keyword pelada, no es alt)
- ❌ `Imagen de un frasco de perfume` (vago, sin keyword)

## Reglas de coherencia

- La paleta del `image_prompt` debe casar con la familia olfativa del artículo:
  - Cítricos / aromáticos → tonos blancos, verdes, amarillos brillantes.
  - Florales blancos → ivory, pale green, gold suave.
  - Florales rosa → rosado polvoroso, beige, oro.
  - Amaderados / orientales / oud → ámbar, marrón, burdeos, dorado profundo.
  - Gourmand → caramelo, marrón cálido, crema.
  - Acuáticos / marinos → azules, blancos, plata.
- Si el artículo es educativo (no centrado en un producto), opta por escenas
  sin botella protagonista (notas en bruto, materia prima, paisaje sensorial).
