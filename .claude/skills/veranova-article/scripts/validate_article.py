"""Validador local de artículos para Veranova.

Uso:
    python .claude/skills/veranova-article/scripts/validate_article.py <ruta-json>
    cat article.json | python .claude/skills/veranova-article/scripts/validate_article.py -

Comprueba:
  - Claves obligatorias del contrato JSON.
  - Longitudes (title, summary, meta_description).
  - Cuerpo: ausencia de <h1>, presencia de <h2>, FAQ, párrafo inicial.
  - Recuento de palabras.
  - Densidad y presencia de la keyword principal.
  - Número y forma de los enlaces internos.
  - Ausencia de estilos inline / clases CSS / scripts.
  - Tags (cantidad, minúsculas, sin duplicados).

Devuelve código 0 si todo pasa, 1 si hay errores.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

REQUIRED_KEYS = (
    "title",
    "summary",
    "meta_description",
    "tags",
    "body_html",
    "image_prompt",
    "image_alt",
)

TITLE_MIN, TITLE_MAX = 40, 70
META_MIN, META_MAX = 130, 165
SUMMARY_MAX = 165
BODY_MIN_WORDS = 1500
BODY_TARGET_WORDS = 1800
MIN_INTERNAL_LINKS = 3
MAX_INTERNAL_LINKS = 8
MIN_TAGS, MAX_TAGS = 6, 10
KEYWORD_MIN_OCCURRENCES = 4
KEYWORD_MAX_OCCURRENCES = 12

H1_RE = re.compile(r"<h1[\s>]", re.IGNORECASE)
H2_RE = re.compile(r"<h2[\s>]", re.IGNORECASE)
FAQ_RE = re.compile(
    r"<h2[^>]*>\s*(?:preguntas frecuentes|frequently asked questions|faqs?)\s*</h2>",
    re.IGNORECASE,
)
A_TAG_RE = re.compile(r'<a\s+[^>]*href="([^"]+)"[^>]*>(.*?)</a>', re.IGNORECASE | re.DOTALL)
STYLE_ATTR_RE = re.compile(r'\sstyle\s*=', re.IGNORECASE)
CLASS_ATTR_RE = re.compile(r'\sclass\s*=', re.IGNORECASE)
SCRIPT_RE = re.compile(r"<script[\s>]", re.IGNORECASE)
INLINE_STYLE_RE = re.compile(r"<style[\s>]", re.IGNORECASE)
MALFORMED_TAG_RE = re.compile(r"</h[1-6]<", re.IGNORECASE)
BAD_ANCHOR_RE = re.compile(
    r"^(click aqu[ií]|aqu[ií]|este producto|comprar|comprar ahora|leer m[áa]s|"
    r"click here|here|this product|buy now|shop now|read more|learn more)\s*$",
    re.IGNORECASE,
)


def _strip_html(html: str) -> str:
    return re.sub(r"<[^>]+>", " ", html)


def _word_count(text: str) -> int:
    return len(re.findall(r"\b\w+\b", text, flags=re.UNICODE))


def _count_keyword(text: str, keyword: str) -> int:
    if not keyword:
        return 0
    pattern = re.compile(rf"\b{re.escape(keyword)}\b", re.IGNORECASE)
    return len(pattern.findall(text))


def validate(article: dict, keyword_hint: str | None = None) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []

    missing = [k for k in REQUIRED_KEYS if k not in article]
    if missing:
        errors.append(f"Faltan claves obligatorias: {', '.join(missing)}")
        return errors, warnings

    title = (article["title"] or "").strip()
    summary = (article["summary"] or "").strip()
    meta = (article["meta_description"] or "").strip()
    tags = article["tags"]
    body = article["body_html"] or ""
    img_prompt = (article["image_prompt"] or "").strip()
    img_alt = (article["image_alt"] or "").strip()

    # title
    if not (TITLE_MIN <= len(title) <= TITLE_MAX):
        errors.append(f"title fuera de rango ({len(title)} chars; objetivo {TITLE_MIN}-{TITLE_MAX}).")

    # summary
    if not summary:
        errors.append("summary vacío.")
    elif len(summary) > SUMMARY_MAX:
        errors.append(f"summary demasiado largo ({len(summary)} chars; máx {SUMMARY_MAX}).")

    # meta description
    if not (META_MIN <= len(meta) <= META_MAX):
        errors.append(f"meta_description fuera de rango ({len(meta)} chars; objetivo {META_MIN}-{META_MAX}).")

    # tags
    if not isinstance(tags, list):
        errors.append("tags debe ser una lista de strings.")
    else:
        if not (MIN_TAGS <= len(tags) <= MAX_TAGS):
            errors.append(f"tags fuera de rango ({len(tags)}; objetivo {MIN_TAGS}-{MAX_TAGS}).")
        non_lower = [t for t in tags if t != t.lower()]
        if non_lower:
            warnings.append(f"tags no están todas en minúsculas: {non_lower}")
        seen = set()
        dups = []
        for t in tags:
            tn = t.strip().lower()
            if tn in seen:
                dups.append(t)
            seen.add(tn)
        if dups:
            errors.append(f"tags con duplicados: {dups}")

    # body: estructura
    if H1_RE.search(body):
        errors.append("body_html contiene <h1>; Shopify lo añade desde title — elimínalo.")
    if not H2_RE.search(body):
        errors.append("body_html no contiene ningún <h2>.")
    h2_count = len(H2_RE.findall(body))
    if h2_count < 4:
        warnings.append(f"Solo {h2_count} secciones <h2> (recomendado 4-6).")
    if not FAQ_RE.search(body):
        errors.append("No se detecta sección <h2>Preguntas frecuentes</h2>.")

    # body: empieza con párrafo
    body_stripped = body.lstrip()
    if not body_stripped.lower().startswith("<p"):
        warnings.append("body_html no empieza con un <p> introductorio.")

    # body: prohibidos
    if STYLE_ATTR_RE.search(body):
        errors.append("body_html contiene atributos style=\"…\"; elimínalos.")
    if CLASS_ATTR_RE.search(body):
        warnings.append("body_html contiene atributos class=\"…\" (no recomendado).")
    if SCRIPT_RE.search(body) or INLINE_STYLE_RE.search(body):
        errors.append("body_html contiene <script> o <style>; prohibidos.")
    if MALFORMED_TAG_RE.search(body):
        errors.append("body_html contiene una etiqueta de cierre malformada (e.g. '</h3<p>' en vez de '</h3><p>').")

    # palabras
    text = _strip_html(body)
    words = _word_count(text)
    if words < BODY_MIN_WORDS:
        errors.append(f"Cuerpo demasiado corto: {words} palabras (mínimo {BODY_MIN_WORDS}).")
    elif words < BODY_TARGET_WORDS:
        warnings.append(f"Cuerpo aceptable pero por debajo del ideal: {words} palabras (ideal ≥{BODY_TARGET_WORDS}).")

    # enlaces
    links = A_TAG_RE.findall(body)
    if not (MIN_INTERNAL_LINKS <= len(links) <= MAX_INTERNAL_LINKS):
        errors.append(f"Número de enlaces fuera de rango: {len(links)} (objetivo {MIN_INTERNAL_LINKS}-{MAX_INTERNAL_LINKS}).")
    external = [u for u, _ in links if not (u.startswith("/") or "veranovafragrance.com" in u)]
    if external:
        warnings.append(f"Enlaces fuera del dominio: {external}")
    bad_anchors = []
    for _, anchor in links:
        plain = re.sub(r"<[^>]+>", "", anchor).strip()
        if BAD_ANCHOR_RE.match(plain) or plain.startswith("http"):
            bad_anchors.append(plain[:60])
    if bad_anchors:
        errors.append(f"Anchor texts pobres / URL desnudas: {bad_anchors}")

    # keyword
    keyword = (keyword_hint or "").strip()
    if not keyword:
        # Intenta deducir del title (primer sustantivo significativo)
        keyword = ""
    if keyword:
        in_title = bool(re.search(rf"\b{re.escape(keyword)}\b", title, re.IGNORECASE))
        in_meta = bool(re.search(rf"\b{re.escape(keyword)}\b", meta, re.IGNORECASE))
        in_alt = bool(re.search(rf"\b{re.escape(keyword)}\b", img_alt, re.IGNORECASE))
        body_count = _count_keyword(text, keyword)
        if not in_title:
            errors.append(f"Keyword principal '{keyword}' no aparece en title.")
        if not in_meta:
            errors.append(f"Keyword principal '{keyword}' no aparece en meta_description.")
        if not in_alt:
            warnings.append(f"Keyword principal '{keyword}' no aparece en image_alt.")
        if body_count < KEYWORD_MIN_OCCURRENCES:
            warnings.append(f"Keyword '{keyword}' solo aparece {body_count} veces en el cuerpo (recomendado ≥{KEYWORD_MIN_OCCURRENCES}).")
        elif body_count > KEYWORD_MAX_OCCURRENCES:
            warnings.append(f"Keyword '{keyword}' aparece {body_count} veces (posible keyword stuffing; máx orientativo {KEYWORD_MAX_OCCURRENCES}).")

    # image
    if not img_prompt:
        errors.append("image_prompt vacío.")
    elif "no text" not in img_prompt.lower():
        warnings.append("image_prompt no incluye 'no text' / restricción de texto en imagen.")
    if not img_alt:
        errors.append("image_alt vacío.")
    elif len(img_alt) > 160:
        warnings.append(f"image_alt largo ({len(img_alt)} chars; orientativo ≤140).")

    return errors, warnings


def _load(arg: str) -> dict:
    if arg == "-":
        raw = sys.stdin.read()
    else:
        raw = Path(arg).read_text(encoding="utf-8")
    return json.loads(raw)


def main() -> int:
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    target = sys.argv[1]
    keyword_hint = sys.argv[2] if len(sys.argv) > 2 else None
    try:
        article = _load(target)
    except (OSError, json.JSONDecodeError) as exc:
        print(f"ERROR cargando JSON: {exc}", file=sys.stderr)
        return 2

    errors, warnings = validate(article, keyword_hint=keyword_hint)

    if warnings:
        print("Avisos:")
        for w in warnings:
            print(f"  ! {w}")
    if errors:
        print("Errores:")
        for e in errors:
            print(f"  X {e}")
        print(f"\n{len(errors)} error(es), {len(warnings)} aviso(s). NO listo para publicar.")
        return 1
    print(f"\nOK ✓  Artículo válido. {len(warnings)} aviso(s).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
