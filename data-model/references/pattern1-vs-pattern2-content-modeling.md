# Pattern 1 vs. Pattern 2: Content Modeling Guide

This repository separates **feed-card summaries (Pattern 1)** from **rich polymorphic detail views (Pattern 2)** across all three layers of the Three-Model Layout (`Network*` -> `*Entity` -> Domain).

---

## Side-by-Side Comparison

| Dimension | Pattern 1: Feed Card (`FooItem`) | Pattern 2: Rich Detail (`FooDetail`) |
| :--- | :--- | :--- |
| **Wire DTO (`:core:network`)** | [`NetworkItem`](../../core-network/assets/NetworkItemTemplate.md) — flat snake_case fields (`id`, `author_id`, `created_at`, `content`, `image_url`, `image_aspect_ratio`, `likes`, `comments`) | [`NetworkDetail`](../../core-network/assets/NetworkDetailTemplate.md) — carries polymorphic `List<NetworkDetailInset>` with JSON `"type"` discriminator |
| **Local Cache (`:core:database`)** | [`FooItemEntity`](../../core-database-item-dao/assets/FooItemEntityTemplate.md) — normalized columns (`contentText`, `imageUrl`, `imageAspectRatio`, `likesCount`, `commentsCount`, `isLiked`) | [`DetailEntity`](../../core-database-item-dao/assets/DetailEntityTemplate.md) — stores serialized `contentJson` alongside metadata columns |
| **Domain Model (`:feature:*-api`)** | [`FooItem`](../assets/FooItemTemplate.md) — plain `content: String`, optional hero image (`imageUrl`, `imageAspectRatio`), `FooCounters`, `FooActions` | [`FooDetail`](../assets/FooDetailTemplate.md) — `title: String` and `content: List<DetailInsetItem>` |
| **Polymorphism** | None — plain `String` content with fixed hero-image slot | Owned here via [`DetailInsetItem`](../assets/DetailInsetItemTemplate.md) (`ParagraphInset`, `ImageInset`, `VideoInset`, `HeaderInset`, `QuoteInset`) |
| **Wire JSON `"type"` Field** | Not required | Required per block (`"paragraph"`, `"image"`, `"video"`, `"header"`, `"quote"`) |
| **Mapper** | [`FooItemMapper`](../../data-repository/assets/FooItemMapperTemplate.md) | [`FooDetailMapper`](../../data-repository/assets/FooDetailMapperTemplate.md) |
| **Primary UI** | [`FooListScreen`](../../ui-screen/assets/FooListScreenTemplate.md) | [`FooDetailScreenTemplate_Pattern2`](../../ui-screen/assets/FooDetailScreenTemplate_Pattern2.md) |

---

## Why Pattern 1 Uses Plain `content: String`

1. **No single-subtype `sealed interface` ceremony:** A `sealed interface` only pays off when there are multiple wire-discriminated variants. Because Pattern 1 feed cards always render text plus an optional full-bleed hero image (`imageUrl` + `imageAspectRatio`), plain `content: String` keeps cards, previews, and tests direct without requiring a `"type"` field in [`openapi_spec.yaml`](../../api-rest/assets/openapi_spec.yaml).
2. **Strict DTO vs. Domain separation:** `NetworkItem` stays a flat data transfer object matching the wire payload (snake_case via `@SerialName`), without nested domain value objects (`FooCounters`, `FooActions`). Viewer optimistic state (`FooActions(liked = false)`) is owned locally by the Room entity and domain model rather than coupled into the list DTO.
3. **Hero image slot vs. interleaved media:** Feed cards place an optional hero `AsyncImage` edge-to-edge at the top of the card while body copy sits inside padded text columns. Keeping `imageUrl: String? = null` and `imageAspectRatio: Float? = null` as separate nullable fields matches that fixed layout cleanly for both text-only and image cards.

---

## When to Use Pattern 2 (Polymorphic Content)

Switch to Pattern 2 when a screen needs arbitrary ordered blocks (multiple inline images, headings, videos, or blockquotes) or a dedicated detail endpoint:

- Wire payloads include an explicit `"type"` discriminator decoded into `NetworkDetailInset`.
- `FooDetailMapper` translates `List<NetworkDetailInset>` into pure Kotlin `List<DetailInsetItem>` for `LazyColumn` rendering.
- If a Pattern 1 feed itself ever needs mutually exclusive card variants (e.g., text post, poll, link preview), add a wire `"type"` field on `NetworkItem` first and introduce a sealed domain union with exhaustive `when` rendering in the UI.
