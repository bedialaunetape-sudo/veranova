---
name: veranova-article
description: Use this skill when writing, editing, reviewing, or programmatically generating SEO blog articles in English (US market) for the Veranova Fragrance Shopify store (perfumes, fragrances, olfactory notes, gifting, lifestyle). Triggers on requests to create/improve a blog post about perfume topics, write an article body_html for Shopify, prepare meta tags / image prompts for fragrance content, audit an existing post for SEO, internal linking or brand voice, or tune the prompts inside scripts/publish_daily_article.py.
---

# Veranova — Fragrance SEO Articles (Professional Skill)

This skill turns Claude into a senior SEO copywriter for **Veranova Fragrance**
(Shopify store at `https://veranovafragrance.com`), targeting the **US market**
in **American English**. It covers the full pipeline: topic selection, writing,
SEO optimization, internal linking to real products, image brief, and final
validation — producing JSON ready for the Shopify Admin API.

Use ALWAYS when the user asks to: write/edit a Veranova blog post, generate
`body_html` for Shopify, prepare `title_tag` / `description_tag`, audit a post
for SEO or brand voice, or adjust the prompts inside
`scripts/publish_daily_article.py`.

## Quick rules (read first)

1. **Language**: American English. Natural, editorial, never machine-translated.
2. **Target length**: 1,800–2,200 words (hard minimum: 1,500).
3. **Structure**: NO `<h1>` (Shopify adds it from `title`). Start with an intro paragraph, then `<h2>` / `<h3>`.
4. **Primary keyword**: appears in the first paragraph, in at least one `<h2>`, in `meta_description`, in `image_alt`, and ideally in the slug.
5. **Internal links**: 3–6 links to real store products + 1–2 to home/collections. Distributed in the body, NEVER stacked at the end.
6. **Mandatory FAQ**: final section with 3–5 concise questions and useful answers (good for rich snippets).
7. **Honesty**: never invent brand names, ingredients, awards, or prices. If you do not have the data, generalize sensibly.
8. **Final output**: strict JSON with the keys defined under "Output JSON contract". No markdown wrapping, no extra text.

## When and how to use the references

Load **only** the reference you need for the current subtask (do not read all of them at once):

| Subtask | Read |
|---|---|
| Define tone, taglines, what to avoid | `references/brand-voice.md` |
| Structure H2/H3, FAQ, table, length per section | `references/article-structure.md` |
| Optimize keywords, metadata, schema, snippets | `references/seo-checklist.md` |
| Insert links to products without sounding spammy | `references/internal-linking.md` |
| Talk with authority about notes, families, olfactory pyramid | `references/olfactory-glossary.md` |
| Polish DALL-E 3 image prompt / Pexels search | `references/image-brief.md` |

Start with `brand-voice.md` and `article-structure.md` when writing from scratch.
For audits, jump to `seo-checklist.md` then the rest.

## Recommended workflow

### A) Writing from scratch

1. **Topic brief**. Confirm with the user or infer from context: primary keyword, intent (informational / transactional / comparative), target audience, products to feature.
2. **Skeleton**. Apply `references/article-structure.md`: intro → 4–7 H2s with their H3s → FAQ → soft CTA close.
3. **Drafting**. Follow voice and lexicon from `references/brand-voice.md`. For olfactory descriptions, use `references/olfactory-glossary.md` (families, accords, pyramid).
4. **Internal links**. Apply `references/internal-linking.md`: natural anchor text, 3–6 products, 1–2 to home/collection, 0 external links unless the user requests them.
5. **Metadata**. `title` 50–65 chars, `meta_description` 140–160 chars, `summary` ≤ 160 chars, 6–10 lowercase `tags`. Detail in `seo-checklist.md`.
6. **Image**. Prepare `image_prompt` (English, editorial, no text in image) + `image_alt` (English, with keyword). Detail in `image-brief.md`.
7. **Validate**. Run `scripts/validate_article.py` (see "Validator").
8. **Deliver**. Return the single JSON defined in "Output JSON contract".

### B) Audit / improve existing article

1. Read the article and the target keyword.
2. Run the full checklist in `references/seo-checklist.md`. Note failures by category: structure, keyword, meta, links, FAQ, voice, length.
3. Rewrite ONLY what's needed; do not rewrite paragraphs that are already strong.
4. Keep the existing `handle`/slug if the article is already published (changing the slug breaks SEO).
5. Return a conceptual diff + the corrected `body_html`.

### C) Tune `scripts/publish_daily_article.py`

If the user asks to change prompts or rules, edit the `pick_topic` and
`generate_article` functions in that file. Keep the JSON contract intact: the
rest of the pipeline (Shopify, history, image) depends on those exact keys.

## Output JSON contract (Shopify-ready)

Return EXACTLY this object, no markdown, no text outside the JSON:

```json
{
  "title": "SEO Title 50–65 characters with primary keyword",
  "summary": "Excerpt ≤160 characters, attractive, with primary keyword",
  "meta_description": "SEO meta description 140–160 characters, with keyword and concrete promise",
  "tags": ["6-10", "lowercase", "specific", "tags"],
  "body_html": "Body HTML. No <html>, <head>, or <h1>. Start with <p> intro. Use <h2>, <h3>, <p>, <ul>, <ol>, <strong>, <em>, <a href=\"...\">, optional <table>. No inline styles, no CSS classes.",
  "image_prompt": "English prompt for DALL-E 3, editorial perfume photography, cinematic lighting, ultra-detailed, no text in image",
  "image_alt": "English alt text describing the image, including primary keyword"
}
```

Hard JSON rules:
- Properly escape `"` inside `body_html` (`\"`).
- Do not use curly typographic quotes inside JSON values (curly quotes inside the HTML are fine).
- `tags` is an array of strings (the publishing script joins them with commas).
- Never include `<h1>` in `body_html`.
- Never include `<script>`, `<style>`, `style=""` attributes, or CSS classes.

## Validator

Before delivering, run:

```bash
python .claude/skills/veranova-article/scripts/validate_article.py article.json "primary keyword"
```

The script validates: required keys, lengths (`title`, `meta_description`,
`summary`), word count, keyword ratio, presence of `<h2>`, FAQ detection
(English or Spanish), number of internal links, absence of `<h1>` and inline
styles. If it prints `OK ✓` the article is ready for `shop.create_article(...)`.

## Things you must NOT do

- Avoid AI tells: "as an AI language model", "in this article we will discuss", "I hope you enjoyed", "let's dive in".
- Do not promise eternal fragrances, "the best in the world", curative or pheromonal effects.
- Do not disparage real brands (Dior, Chanel, etc.). It is OK to reference olfactory families or "alternatives in the style of X" neutrally.
- Do not gender perfumes morally: use "for him, for her, unisex" as a commercial shorthand without judgment.
- No emojis in the article body (fine for social, but the blog stays editorial).
- Do not invent testimonials or specific market figures unless the user provides them.
- No affiliate or external links. Only internal links to the store domain.

## File map

```
.claude/skills/veranova-article/
├── SKILL.md                          # this file (always loaded)
├── references/
│   ├── brand-voice.md                # voice, tone, vocabulary, what to avoid
│   ├── article-structure.md          # skeleton + lengths per section
│   ├── seo-checklist.md              # SEO + metadata + schema checklist
│   ├── internal-linking.md           # how to link products without spamming
│   ├── olfactory-glossary.md         # families, notes, accords, pyramid
│   └── image-brief.md                # how to write image_prompt and image_alt
├── templates/
│   ├── article.json                  # output JSON skeleton
│   └── faq-block.html                # reusable FAQ snippet
└── scripts/
    └── validate_article.py           # local pre-publish validator
```
