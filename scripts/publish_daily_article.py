"""Publica diariamente un artículo de blog SEO en la tienda Shopify de Veranova.

Flujo:
  1. Carga el historial de temas publicados (data/published_topics.json).
  2. Investiga tendencias actuales de perfumería (SerpAPI Google Trends si está
     disponible, con respaldo en el razonamiento de Claude).
  3. Pide a Claude que elija un tema NUEVO (no repetido) y genere un artículo
     profesional en español, optimizado para SEO, con enlaces a productos reales
     de la tienda.
  4. Genera o busca una imagen de portada en alta resolución.
  5. Publica el artículo en el blog de Shopify vía Admin API.
  6. Actualiza el historial de temas.

Variables de entorno requeridas:
  ANTHROPIC_API_KEY        Token de la API de Claude.
  SHOPIFY_ACCESS_TOKEN     Admin API access token de la tienda.
  SHOPIFY_STORE_DOMAIN     Dominio myshopify (ej. veranovafragrance.myshopify.com).

Variables opcionales:
  SHOPIFY_BLOG_HANDLE      Handle del blog destino (por defecto el primero).
  SHOPIFY_API_VERSION      Versión de la Admin API (por defecto 2024-10).
  CLAUDE_MODEL             Modelo Claude (por defecto claude-sonnet-4-6).
  ARTICLE_AUTHOR           Autor mostrado (por defecto "Veranova Fragrance").
  SITE_URL                 URL pública (por defecto https://veranovafragrance.com).
  PEXELS_API_KEY           Para imágenes reales de alta calidad (opcional).
  UNSPLASH_ACCESS_KEY      Alternativa a Pexels (opcional).
  OPENAI_API_KEY           Para generar imagen con DALL-E 3 (opcional, prioritario).
  SERPAPI_KEY              Para Google Trends real vía SerpAPI (opcional).
  DRY_RUN                  Si "1", genera todo pero no publica en Shopify.
"""

from __future__ import annotations

import json
import logging
import os
import re
import sys
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import requests

REPO_ROOT = Path(__file__).resolve().parent.parent
HISTORY_PATH = REPO_ROOT / "data" / "published_topics.json"
HISTORY_LIMIT = 365  # Recordamos un año de temas para evitar repeticiones.
ARTICLE_MIN_WORDS = 1500

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
)
log = logging.getLogger("veranova-blog")


# ──────────────────────────────────────────────────────────────────────────────
# Historial
# ──────────────────────────────────────────────────────────────────────────────

def load_history() -> list[dict[str, Any]]:
    if not HISTORY_PATH.exists():
        return []
    try:
        return json.loads(HISTORY_PATH.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        log.warning("Historial corrupto; reiniciando.")
        return []


def save_history(entries: list[dict[str, Any]]) -> None:
    HISTORY_PATH.parent.mkdir(parents=True, exist_ok=True)
    trimmed = entries[-HISTORY_LIMIT:]
    HISTORY_PATH.write_text(
        json.dumps(trimmed, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


# ──────────────────────────────────────────────────────────────────────────────
# Shopify
# ──────────────────────────────────────────────────────────────────────────────

@dataclass
class ShopifyClient:
    store_domain: str
    access_token: str
    api_version: str = "2024-10"

    @property
    def base_url(self) -> str:
        return f"https://{self.store_domain}/admin/api/{self.api_version}"

    @property
    def headers(self) -> dict[str, str]:
        return {
            "X-Shopify-Access-Token": self.access_token,
            "Content-Type": "application/json",
            "Accept": "application/json",
        }

    def get_blog_id(self, handle: str | None) -> int:
        resp = requests.get(f"{self.base_url}/blogs.json", headers=self.headers, timeout=30)
        resp.raise_for_status()
        blogs = resp.json().get("blogs", [])
        if not blogs:
            raise RuntimeError("La tienda no tiene blogs configurados.")
        if handle:
            for blog in blogs:
                if blog.get("handle") == handle:
                    return blog["id"]
            log.warning("Handle '%s' no encontrado; usando el primer blog.", handle)
        return blogs[0]["id"]

    def list_products(self, limit: int = 50) -> list[dict[str, Any]]:
        resp = requests.get(
            f"{self.base_url}/products.json",
            headers=self.headers,
            params={"limit": limit, "status": "active", "fields": "id,title,handle,product_type,tags,vendor,body_html,variants"},
            timeout=30,
        )
        resp.raise_for_status()
        return resp.json().get("products", [])

    def list_existing_article_titles(self, blog_id: int) -> list[str]:
        titles: list[str] = []
        url = f"{self.base_url}/blogs/{blog_id}/articles.json"
        params: dict[str, Any] = {"limit": 250, "fields": "title"}
        for _ in range(8):  # como máximo 2000 artículos.
            resp = requests.get(url, headers=self.headers, params=params, timeout=30)
            resp.raise_for_status()
            batch = resp.json().get("articles", [])
            if not batch:
                break
            titles.extend(a["title"] for a in batch if a.get("title"))
            link = resp.headers.get("Link", "")
            next_url = _parse_next_link(link)
            if not next_url:
                break
            url = next_url
            params = {}
        return titles

    def create_article(self, blog_id: int, payload: dict[str, Any]) -> dict[str, Any]:
        resp = requests.post(
            f"{self.base_url}/blogs/{blog_id}/articles.json",
            headers=self.headers,
            json={"article": payload},
            timeout=60,
        )
        if resp.status_code >= 400:
            log.error("Shopify rechazó el artículo: %s", resp.text)
        resp.raise_for_status()
        return resp.json()["article"]


def _parse_next_link(link_header: str) -> str | None:
    for part in link_header.split(","):
        if 'rel="next"' in part:
            match = re.search(r"<([^>]+)>", part)
            if match:
                return match.group(1)
    return None


# ──────────────────────────────────────────────────────────────────────────────
# Investigación de tendencias
# ──────────────────────────────────────────────────────────────────────────────

PERFUME_TREND_SEEDS = [
    "perfume",
    "perfumeria",
    "fragancia",
    "perfumes nicho",
    "perfumes arabes",
]


def fetch_serpapi_trends() -> list[str]:
    """Consulta Google Trends vía SerpAPI si hay clave; si no, lista vacía."""
    key = os.environ.get("SERPAPI_KEY")
    if not key:
        return []
    suggestions: list[str] = []
    for seed in PERFUME_TREND_SEEDS:
        try:
            resp = requests.get(
                "https://serpapi.com/search.json",
                params={
                    "engine": "google_trends",
                    "q": seed,
                    "data_type": "RELATED_QUERIES",
                    "geo": "",
                    "api_key": key,
                },
                timeout=20,
            )
            resp.raise_for_status()
            data = resp.json()
            for bucket in ("rising", "top"):
                for item in (data.get("related_queries", {}) or {}).get(bucket, []) or []:
                    q = item.get("query")
                    if q:
                        suggestions.append(q)
        except Exception as exc:  # pragma: no cover
            log.warning("SerpAPI trends fallaron para '%s': %s", seed, exc)
    seen = set()
    unique = []
    for q in suggestions:
        ql = q.strip().lower()
        if ql and ql not in seen:
            seen.add(ql)
            unique.append(q.strip())
    log.info("SerpAPI devolvió %d sugerencias de tendencia.", len(unique))
    return unique[:40]


# ──────────────────────────────────────────────────────────────────────────────
# Generación con Claude
# ──────────────────────────────────────────────────────────────────────────────

def _strip_code_fences(text: str) -> str:
    text = text.strip()
    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?\s*", "", text)
        text = re.sub(r"\s*```$", "", text)
    return text.strip()


def pick_topic(
    client: Anthropic,
    model: str,
    history_titles: list[str],
    existing_titles: list[str],
    trend_signals: list[str],
) -> dict[str, str]:
    """Pide a Claude que elija un tema NUEVO y devuelve {topic, slug, primary_keyword, rationale}."""
    avoid = sorted({t.strip() for t in (history_titles + existing_titles) if t and t.strip()})
    avoid_block = "\n".join(f"- {t}" for t in avoid) or "(ninguno aún)"
    trends_block = "\n".join(f"- {t}" for t in trend_signals) or "(sin señales externas; usa tu conocimiento)"

    prompt = f"""Eres un estratega SEO de la marca de perfumería Veranova Fragrance.
Tu tarea: elegir UN tema de blog NUEVO, en tendencia, sobre perfumería, fragancias,
notas olfativas, lifestyle aspiracional, regalos, rituales o cuidado de la piel
relacionado al perfume.

REGLAS ESTRICTAS:
- El tema debe ser específico (no genérico), buscable en Google y con intención clara.
- NO debe duplicar ni parafrasear ningún título de la lista de "ya publicados".
- Debe ser relevante en {time.strftime('%B de %Y')} y para hispanohablantes.
- Prefiere ángulos con volumen de búsqueda real: comparativas, guías, "cómo
  elegir", listas, calendario estacional, micro-tendencias TikTok/Instagram, etc.

SEÑALES DE TENDENCIA (Google Trends u observación de mercado):
{trends_block}

YA PUBLICADOS (NO REPETIR NI VARIAR LIGERAMENTE):
{avoid_block}

Responde EXCLUSIVAMENTE con un JSON válido (sin texto adicional, sin markdown):
{{
  "topic": "Título preliminar del artículo, claro y atractivo",
  "primary_keyword": "keyword principal SEO",
  "secondary_keywords": ["3-5 keywords secundarias"],
  "search_intent": "informativa | transaccional | comparativa | navegacional",
  "rationale": "Por qué este tema vale la pena hoy (1-2 frases)"
}}"""
    msg = client.messages.create(
        model=model,
        max_tokens=800,
        messages=[{"role": "user", "content": prompt}],
    )
    raw = _strip_code_fences(msg.content[0].text)
    data = json.loads(raw)
    log.info("Tema elegido: %s", data["topic"])
    return data


def _format_products_for_prompt(products: list[dict[str, Any]], site_url: str) -> str:
    lines = []
    for p in products[:30]:
        handle = p.get("handle", "")
        title = p.get("title", "").strip()
        ptype = p.get("product_type", "") or ""
        tags = p.get("tags", "") or ""
        url = f"{site_url.rstrip('/')}/products/{handle}"
        lines.append(f"- {title} | tipo: {ptype} | tags: {tags} | url: {url}")
    return "\n".join(lines) if lines else "(sin productos disponibles)"


def generate_article(
    client: Anthropic,
    model: str,
    topic_brief: dict[str, str],
    products: list[dict[str, Any]],
    site_url: str,
) -> dict[str, Any]:
    """Genera el artículo completo. Devuelve dict con título, html, meta, etc."""
    products_block = _format_products_for_prompt(products, site_url)

    prompt = f"""Eres redactora SEO senior de la marca de perfumería de lujo accesible
"Veranova Fragrance" (tienda online: {site_url}). Tu tarea es escribir un artículo
de blog completo, original, profesional y altamente optimizado para SEO en español.

BRIEF DEL TEMA:
- Título preliminar: {topic_brief['topic']}
- Keyword principal: {topic_brief['primary_keyword']}
- Keywords secundarias: {", ".join(topic_brief.get('secondary_keywords', []))}
- Intención: {topic_brief.get('search_intent', 'informativa')}

OBJETIVOS:
- Posicionar en Google y ser citado por motores de IA (ChatGPT, Perplexity, Gemini).
- Generar tráfico orgánico hacia la tienda y conversiones.
- Tono experto, cálido, aspiracional pero accesible. Nada de "como modelo de lenguaje".

REQUISITOS DE CALIDAD:
- Mínimo {ARTICLE_MIN_WORDS} palabras, ideal 1800-2200.
- Estructura semántica con H2 y H3. NO incluyas H1 (Shopify lo añade desde el título).
- Párrafos cortos (2-4 frases), listas cuando aporten claridad, una tabla simple si encaja.
- Incluye una sección "Preguntas frecuentes" al final con 3-5 preguntas y respuestas.
- Inserta de 3 a 6 enlaces internos a productos reales de la tienda usando los enlaces
  proporcionados abajo. Distribúyelos de forma natural en el cuerpo, NO al final.
- Incluye también 1-2 enlaces a la home o categorías ({site_url}).
- Optimiza la keyword principal en: primer párrafo, al menos un H2, meta descripción.
- Evita keyword stuffing y promesas falsas. Sé veraz y útil.

PRODUCTOS DISPONIBLES PARA ENLAZAR (usa al menos 3):
{products_block}

FORMATO DE SALIDA (JSON estricto, sin markdown alrededor, sin texto extra):
{{
  "title": "Título final SEO (50-65 caracteres aprox., con keyword principal)",
  "summary": "Resumen/extracto (máx. 160 caracteres, atractivo, con keyword principal)",
  "meta_description": "Meta descripción SEO (140-160 caracteres, con keyword)",
  "tags": ["6-10 tags relevantes en minúsculas, separadas por coma luego en Shopify"],
  "body_html": "HTML del cuerpo (sin <html>, <head> ni <h1>; empezar directamente con un párrafo introductorio o un <h2>). Usa <a href=\\"...\\"> para los enlaces. Incluye <strong>, <em>, <ul>, <ol>, <table> según corresponda. Sin estilos inline ni clases CSS.",
  "image_prompt": "Prompt en INGLÉS, muy detallado, para generar una imagen editorial de portada en estilo fotografía publicitaria de perfume premium, alta resolución, iluminación cinematográfica, sin texto en la imagen.",
  "image_alt": "Texto alternativo en español describiendo la imagen, con la keyword principal."
}}

IMPORTANTE: Devuelve SOLO el JSON. Asegúrate de escapar correctamente las comillas
dentro de body_html. No uses ``` ni nada antes o después del JSON."""

    msg = client.messages.create(
        model=model,
        max_tokens=8000,
        messages=[{"role": "user", "content": prompt}],
    )
    raw = _strip_code_fences(msg.content[0].text)
    article = json.loads(raw)
    word_count = len(re.sub(r"<[^>]+>", " ", article["body_html"]).split())
    log.info("Artículo generado: '%s' (~%d palabras).", article["title"], word_count)
    if word_count < ARTICLE_MIN_WORDS * 0.85:
        log.warning("Artículo más corto de lo esperado (%d palabras).", word_count)
    return article


# ──────────────────────────────────────────────────────────────────────────────
# Imagen
# ──────────────────────────────────────────────────────────────────────────────

def generate_image_url(prompt: str, fallback_query: str) -> str | None:
    """Intenta DALL-E 3 → Pexels → Unsplash. Devuelve URL pública de la imagen."""
    openai_key = os.environ.get("OPENAI_API_KEY")
    if openai_key:
        try:
            resp = requests.post(
                "https://api.openai.com/v1/images/generations",
                headers={"Authorization": f"Bearer {openai_key}", "Content-Type": "application/json"},
                json={
                    "model": "dall-e-3",
                    "prompt": prompt,
                    "n": 1,
                    "size": "1792x1024",
                    "quality": "hd",
                    "style": "natural",
                },
                timeout=120,
            )
            resp.raise_for_status()
            url = resp.json()["data"][0]["url"]
            log.info("Imagen generada con DALL-E 3.")
            return url
        except Exception as exc:
            log.warning("DALL-E 3 falló (%s); intentando stock.", exc)

    pexels_key = os.environ.get("PEXELS_API_KEY")
    if pexels_key:
        try:
            resp = requests.get(
                "https://api.pexels.com/v1/search",
                headers={"Authorization": pexels_key},
                params={"query": fallback_query, "per_page": 15, "orientation": "landscape", "size": "large"},
                timeout=30,
            )
            resp.raise_for_status()
            photos = resp.json().get("photos", [])
            if photos:
                photo = photos[0]
                src = photo.get("src", {})
                url = src.get("original") or src.get("large2x") or src.get("large")
                if url:
                    log.info("Imagen obtenida de Pexels (foto #%s).", photo.get("id"))
                    return url
        except Exception as exc:
            log.warning("Pexels falló: %s", exc)

    unsplash_key = os.environ.get("UNSPLASH_ACCESS_KEY")
    if unsplash_key:
        try:
            resp = requests.get(
                "https://api.unsplash.com/search/photos",
                headers={"Authorization": f"Client-ID {unsplash_key}"},
                params={"query": fallback_query, "per_page": 10, "orientation": "landscape"},
                timeout=30,
            )
            resp.raise_for_status()
            results = resp.json().get("results", [])
            if results:
                url = results[0]["urls"]["regular"]
                log.info("Imagen obtenida de Unsplash.")
                return url
        except Exception as exc:
            log.warning("Unsplash falló: %s", exc)

    log.warning("No se pudo obtener imagen; el artículo se publicará sin portada.")
    return None


# ──────────────────────────────────────────────────────────────────────────────
# Orquestación
# ──────────────────────────────────────────────────────────────────────────────

def require_env(name: str) -> str:
    val = os.environ.get(name)
    if not val:
        log.error("Falta la variable de entorno %s.", name)
        sys.exit(1)
    return val


def main() -> None:
    anthropic_key = require_env("ANTHROPIC_API_KEY")
    shopify_token = require_env("SHOPIFY_ACCESS_TOKEN")
    shopify_domain = require_env("SHOPIFY_STORE_DOMAIN")
    api_version = os.environ.get("SHOPIFY_API_VERSION", "2024-10")
    blog_handle = os.environ.get("SHOPIFY_BLOG_HANDLE") or None
    model = os.environ.get("CLAUDE_MODEL", "claude-sonnet-4-6")
    author = os.environ.get("ARTICLE_AUTHOR", "Veranova Fragrance")
    site_url = os.environ.get("SITE_URL", "https://veranovafragrance.com").rstrip("/")
    dry_run = os.environ.get("DRY_RUN") == "1"

    from anthropic import Anthropic  # lazy import (allows reusing helpers without the SDK installed)
    claude = Anthropic(api_key=anthropic_key)
    shop = ShopifyClient(store_domain=shopify_domain, access_token=shopify_token, api_version=api_version)

    log.info("Conectando a Shopify (%s)…", shopify_domain)
    blog_id = shop.get_blog_id(blog_handle)
    log.info("Blog destino id=%s", blog_id)

    history = load_history()
    history_titles = [h["title"] for h in history]
    log.info("Historial local: %d artículos previos.", len(history))

    log.info("Listando productos y artículos existentes en Shopify…")
    products = shop.list_products(limit=50)
    existing_titles = shop.list_existing_article_titles(blog_id)
    log.info("Productos: %d | Artículos publicados en Shopify: %d", len(products), len(existing_titles))

    trend_signals = fetch_serpapi_trends()

    topic_brief = pick_topic(
        client=claude,
        model=model,
        history_titles=history_titles,
        existing_titles=existing_titles,
        trend_signals=trend_signals,
    )

    article = generate_article(
        client=claude,
        model=model,
        topic_brief=topic_brief,
        products=products,
        site_url=site_url,
    )

    image_url = generate_image_url(
        prompt=article.get("image_prompt", topic_brief["topic"]),
        fallback_query=topic_brief.get("primary_keyword", "perfume"),
    )

    payload: dict[str, Any] = {
        "title": article["title"],
        "author": author,
        "tags": ", ".join(article.get("tags", [])) if isinstance(article.get("tags"), list) else article.get("tags", ""),
        "body_html": article["body_html"],
        "summary_html": f"<p>{article.get('summary', '')}</p>",
        "published": True,
        "metafields": [
            {
                "namespace": "global",
                "key": "description_tag",
                "value": article.get("meta_description", article.get("summary", ""))[:320],
                "type": "single_line_text_field",
            },
            {
                "namespace": "global",
                "key": "title_tag",
                "value": article["title"][:320],
                "type": "single_line_text_field",
            },
        ],
    }
    if image_url:
        payload["image"] = {"src": image_url, "alt": article.get("image_alt", article["title"])}

    if dry_run:
        log.info("DRY_RUN=1 → no se publica. Vista previa:")
        print(json.dumps({k: v for k, v in payload.items() if k != "body_html"}, ensure_ascii=False, indent=2))
        print("\n--- HTML (primeros 600 chars) ---\n", payload["body_html"][:600])
        return

    log.info("Publicando en Shopify…")
    created = shop.create_article(blog_id, payload)
    log.info("Publicado: id=%s, handle=%s", created.get("id"), created.get("handle"))

    history.append({
        "title": article["title"],
        "primary_keyword": topic_brief.get("primary_keyword", ""),
        "shopify_article_id": created.get("id"),
        "handle": created.get("handle"),
        "published_at": created.get("published_at") or time.strftime("%Y-%m-%dT%H:%M:%SZ"),
    })
    save_history(history)
    log.info("Historial actualizado (%d entradas totales).", len(history))


if __name__ == "__main__":
    main()
