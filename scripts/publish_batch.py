"""Publish a batch of pre-written articles from data/drafts/ to Shopify.

Reads every JSON file in data/drafts/ (sorted by name), validates it, generates
a cover image (DALL-E 3 with Pexels/Unsplash fallback), and publishes the
article to the Shopify blog.  After a successful publish, the draft file is
moved to data/drafts/_published/.  Topics are appended to the same
data/published_topics.json history that the daily script uses, so the daily
job will not pick a duplicate topic later.

Required environment variables:
  ANTHROPIC_API_KEY        (kept for parity; not used by this batch script)
  SHOPIFY_ACCESS_TOKEN
  SHOPIFY_STORE_DOMAIN

Optional environment variables:
  SHOPIFY_BLOG_HANDLE      Target blog handle (default: first blog).
  SHOPIFY_API_VERSION      Default '2024-10'.
  ARTICLE_AUTHOR           Default 'Veranova Fragrance'.
  OPENAI_API_KEY           Enables DALL-E 3 covers (recommended).
  PEXELS_API_KEY           Stock-image fallback.
  UNSPLASH_ACCESS_KEY      Second stock-image fallback.
  DRY_RUN                  If '1', shows preview but does not publish.
  DRAFTS_DIR               Override drafts dir (default: data/drafts).

The script reuses the helpers in publish_daily_article.py to stay consistent
with the daily flow.
"""

from __future__ import annotations

import json
import logging
import os
import shutil
import sys
import time
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "scripts"))

from publish_daily_article import (  # noqa: E402  (import after sys.path tweak)
    HISTORY_PATH,
    ShopifyClient,
    generate_image_url,
    load_history,
    save_history,
)

DRAFTS_DIR = Path(os.environ.get("DRAFTS_DIR", REPO_ROOT / "data" / "drafts"))
PUBLISHED_DIR = DRAFTS_DIR / "_published"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
)
log = logging.getLogger("veranova-batch")


def require_env(name: str) -> str:
    val = os.environ.get(name)
    if not val:
        log.error("Falta la variable de entorno %s.", name)
        sys.exit(1)
    return val


def load_drafts() -> list[Path]:
    if not DRAFTS_DIR.exists():
        log.error("La carpeta de drafts no existe: %s", DRAFTS_DIR)
        sys.exit(1)
    drafts = sorted(p for p in DRAFTS_DIR.glob("*.json") if p.is_file())
    if not drafts:
        log.error("No hay drafts JSON en %s", DRAFTS_DIR)
        sys.exit(1)
    return drafts


def build_payload(article: dict[str, Any], image_url: str | None, author: str) -> dict[str, Any]:
    tags = article.get("tags", [])
    if isinstance(tags, list):
        tags_value = ", ".join(tags)
    else:
        tags_value = tags or ""
    payload: dict[str, Any] = {
        "title": article["title"],
        "author": author,
        "tags": tags_value,
        "body_html": article["body_html"],
        "summary_html": f"<p>{article.get('summary', '')}</p>",
        "published": True,
        "metafields": [
            {
                "namespace": "global",
                "key": "description_tag",
                "value": (article.get("meta_description") or article.get("summary") or "")[:320],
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
        payload["image"] = {
            "src": image_url,
            "alt": article.get("image_alt", article["title"]),
        }
    return payload


def publish_one(
    draft_path: Path,
    shop: ShopifyClient,
    blog_id: int,
    author: str,
    history: list[dict[str, Any]],
    dry_run: bool,
) -> bool:
    log.info("→ Procesando %s", draft_path.name)
    try:
        article = json.loads(draft_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        log.error("JSON inválido en %s: %s", draft_path.name, exc)
        return False

    # Generate image (DALL-E → Pexels → Unsplash)
    fallback_query = (
        article.get("topic_brief", {}).get("primary_keyword")
        or article.get("title", "perfume")
    )
    image_url = generate_image_url(
        prompt=article.get("image_prompt", article.get("title", "perfume")),
        fallback_query=fallback_query,
    )

    payload = build_payload(article, image_url, author)

    if dry_run:
        log.info("   DRY_RUN=1 — no se publica.")
        preview = {k: v for k, v in payload.items() if k != "body_html"}
        log.info("   Vista previa:\n%s", json.dumps(preview, ensure_ascii=False, indent=2))
        return True

    log.info("   Publicando en Shopify…")
    created = shop.create_article(blog_id, payload)
    log.info(
        "   Publicado: id=%s, handle=%s",
        created.get("id"),
        created.get("handle"),
    )

    history.append({
        "title": article["title"],
        "primary_keyword": article.get("topic_brief", {}).get("primary_keyword", ""),
        "shopify_article_id": created.get("id"),
        "handle": created.get("handle"),
        "published_at": created.get("published_at") or time.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "source": "batch",
    })

    # Move draft to _published/
    PUBLISHED_DIR.mkdir(parents=True, exist_ok=True)
    target = PUBLISHED_DIR / draft_path.name
    shutil.move(str(draft_path), target)
    log.info("   Draft archivado en %s", target.relative_to(REPO_ROOT))
    return True


def main() -> None:
    shopify_token = require_env("SHOPIFY_ACCESS_TOKEN")
    shopify_domain = require_env("SHOPIFY_STORE_DOMAIN")
    api_version = os.environ.get("SHOPIFY_API_VERSION", "2024-10")
    blog_handle = os.environ.get("SHOPIFY_BLOG_HANDLE") or None
    author = os.environ.get("ARTICLE_AUTHOR", "Veranova Fragrance")
    dry_run = os.environ.get("DRY_RUN") == "1"

    shop = ShopifyClient(
        store_domain=shopify_domain,
        access_token=shopify_token,
        api_version=api_version,
    )

    log.info("Conectando a Shopify (%s)…", shopify_domain)
    blog_id = shop.get_blog_id(blog_handle)
    log.info("Blog destino id=%s", blog_id)

    drafts = load_drafts()
    log.info("Encontrados %d drafts a publicar.", len(drafts))

    history = load_history()
    initial_history_size = len(history)

    successes = 0
    failures: list[str] = []
    for i, draft_path in enumerate(drafts, start=1):
        log.info("=" * 60)
        log.info("Artículo %d/%d", i, len(drafts))
        try:
            ok = publish_one(
                draft_path=draft_path,
                shop=shop,
                blog_id=blog_id,
                author=author,
                history=history,
                dry_run=dry_run,
            )
            if ok:
                successes += 1
            else:
                failures.append(draft_path.name)
        except Exception as exc:  # pragma: no cover
            log.exception("Falló %s: %s", draft_path.name, exc)
            failures.append(draft_path.name)
        # Slight pause between Shopify writes to be polite to the API.
        if not dry_run and i < len(drafts):
            time.sleep(1.5)

    if not dry_run and len(history) > initial_history_size:
        save_history(history)
        log.info("Historial actualizado (+%d entradas).", len(history) - initial_history_size)

    log.info("=" * 60)
    log.info("Resumen: %d publicados, %d fallidos.", successes, len(failures))
    if failures:
        log.error("Drafts fallidos: %s", ", ".join(failures))
        sys.exit(2)


if __name__ == "__main__":
    main()
