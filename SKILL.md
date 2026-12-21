---
name: bobkt-compose-agent-skills
description: Root router for bobkt Kotlin & Jetpack Compose Clean Architecture skills (Return Zero offline-first UDF, Retrofit 3, Room, Hilt or AppContainer, Navigation 3, 5-layer tests). Use when scaffolding Android/Compose features or modules.
license: Apache-2.0
metadata:
  author: vrickey123
  last-updated: '2026-12-21'
  keywords:
  - bobkt
  - Jetpack Compose
  - Clean Architecture
  - Offline-First
  - Return Zero
  - Android Scaffolding
---

# bobkt-compose-agent-skills (Root Router)

Entry point when `bobkt-compose-agent-skills` is mounted as a git submodule or workspace skill bundle. Follow the **Token Sipping Protocol**: read only the specific sub-skill `SKILL.md` and `assets/*Template.md` needed for the current task rather than loading all skills at once.

## Start Here

1. **Scaffolding a project or feature**: Read [PROMPT.md](PROMPT.md) and [arch-template-driven-agent-framework/SKILL.md](arch-template-driven-agent-framework/SKILL.md) first (enforces the **First-Prompt Clarification Gate** when no multi-module setup exists yet, plus 6-stage bottom-up generation).
2. **Scaffolding a single module or component**: Jump directly to the matching sub-skill below and load only its `SKILL.md` and target `assets/*Template.md`.
3. **Pattern 1 vs. Pattern 2**: Default to **Pattern 1** (flat `NetworkItem` + plain `FooItem.content: String`); only use **Pattern 2** (`FooDetail` + polymorphic `DetailInsetItem`) when explicitly requested. See [Pattern 1 vs. Pattern 2 Content Modeling](data-model/references/pattern1-vs-pattern2-content-modeling.md).

## Sub-Skill Directory

| Layer | Skills |
| :--- | :--- |
| **Orchestration & Architecture** | [arch-template-driven-agent-framework](arch-template-driven-agent-framework/SKILL.md), [arch-mobile-system-design](arch-mobile-system-design/SKILL.md), [arch-multi-module-project-structure](arch-multi-module-project-structure/SKILL.md), [arch-mobile-client-unidirectional-data-flow](arch-mobile-client-unidirectional-data-flow/SKILL.md), [arch-hilt-dependency-injection](arch-hilt-dependency-injection/SKILL.md), [arch-error-handling](arch-error-handling/SKILL.md) |
| **Presentation & Navigation** | [app-navigation](app-navigation/SKILL.md), [ui-screen](ui-screen/SKILL.md), [ui-viewmodel](ui-viewmodel/SKILL.md), [ui-coil-asyncimage](ui-coil-asyncimage/SKILL.md), [core-design-system](core-design-system/SKILL.md), [core-ui](core-ui/SKILL.md) |
| **Domain & Data** | [data-model](data-model/SKILL.md), [domain-usecase](domain-usecase/SKILL.md), [data-repository](data-repository/SKILL.md), [data-coil-image-loader](data-coil-image-loader/SKILL.md) |
| **Core Infrastructure & API** | [core-network](core-network/SKILL.md), [api-rest](api-rest/SKILL.md), [core-database-item-dao](core-database-item-dao/SKILL.md), [core-database-outbox-dao](core-database-outbox-dao/SKILL.md), [core-outbox-dispatcher](core-outbox-dispatcher/SKILL.md), [core-utils](core-utils/SKILL.md) |
| **Build & Testing** | [build-gradle-kts](build-gradle-kts/SKILL.md), [arch-testing-strategies](arch-testing-strategies/SKILL.md) |

## References & Assets
- [PROMPT.md](PROMPT.md): Canonical scaffolding prompts and CLI usage.
- [README.md](README.md): Full template index (`## Template Classes & Composables`).
- [references/documentation.md](references/documentation.md): Repository architecture and token-sipping guide.
- [assets/documentation_md_template.md](assets/documentation_md_template.md): Template for authoring new skill `references/documentation.md` files.

## Trigger Phrases
- "bobkt", "bobkt templates", "scaffold feature", "scaffold project"
- "Return Zero architecture", "Android Compose clean architecture", "Foo templates"
