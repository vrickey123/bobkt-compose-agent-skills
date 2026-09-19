---
name: arch-template-driven-agent-framework
description: Orchestrate template-driven AI coding agents for Android and Compose, scaffolding features from Foo templates, enforcing token sipping, and verifying Return Zero invariants.
license: Apache-2.0
metadata:
  author: vrickey123
  last-updated: '2026-09-15'
  keywords:
  - Agent Framework
  - Scaffolding
  - Token Sipping
  - Semantic Kernel
  - AutoGen
  - Verification Checklist
---

# Architecture: Template-Driven Agent Framework

## Key Concepts

| Class / Concept | Purpose & Responsibility |
| :--- | :--- |
| Agent Personas | Planner (scopes triad DAG), Scaffolder (binds templates), Verifier (invariant audit gate). |
| Token Sipping Protocol | Context escalation ladder (L0 metadata $\rightarrow$ L1 template $\rightarrow$ L2 mermaid $\rightarrow$ L3 doc). |
| Bottom-Up Scaffolding | 6-stage generation (Core $\rightarrow$ API $\rightarrow$ Data $\rightarrow$ UI $\rightarrow$ App $\rightarrow$ Gradle Sync). |
| Foo Templates | Canonical parameterizable abstractions grounded in human-audited assets. |
| Invariant Verification | Automated AST and script checks enforcing 8 Return Zero architecture rules. |
| Pattern Routing Guardrail | Default to Pattern 1 (Shared Item); opt-in to Pattern 2 (Dedicated Detail) only on explicit prompt. |

## Core Rules & Guardrails

1. **Template Grounding**: Never generate Android architecture from unconstrained LLM memory; ground all code in human-audited `*Template.md` assets.
2. **Bottom-Up Generation Order**: Scaffolding must proceed in bottom-up DAG order (Core $\rightarrow$ API $\rightarrow$ Data $\rightarrow$ UI $\rightarrow$ App $\rightarrow$ Gradle Sync) to satisfy compiler symbol resolution.
3. **Domain Purity**: All classes in `:feature:*-api` MUST contain zero Android SDK imports (`android.*`, Compose, Room).
4. **Token Sipping Protocol**: Fetch context hierarchically (L0 Frontmatter $\rightarrow$ L1 Templates $\rightarrow$ L2 Diagrams $\rightarrow$ L3 Specs) to eliminate context rot.
5. **Pattern 2 Opt-In Guardrail**: Default to Pattern 1 (Shared Item Model); activate Pattern 2 dedicated detail templates only when explicitly requested.
6. **AppNavHost Registration**: Every new feature UI module MUST have a NavGraph entry in `AppNavHost` following `NavHostNestedNavGraphTemplate.md`.

## Code Templates & Assets

- [flowchart_six_stage_compilation_workflow.md](assets/flowchart_six_stage_compilation_workflow.md): Mermaid flowchart of the 6-stage bottom-up compilation DAG.
- [AgentOrchestrationWorkflow.md](assets/AgentOrchestrationWorkflow.md): Mermaid sequence and flowchart diagrams.
- [FeatureScaffoldingPromptTemplate.md](assets/FeatureScaffoldingPromptTemplate.md): Scaffolder Agent prompt template.
- [ArchitectureVerificationPromptTemplate.md](assets/ArchitectureVerificationPromptTemplate.md): Verifier Agent semantic audit prompt.
- [SemanticKernelSkillConfigTemplate.md](assets/SemanticKernelSkillConfigTemplate.md): Semantic Kernel and AutoGen configuration schemas.

## Executable Scripts

- [scaffold_feature.py](scripts/scaffold_feature.py): Python CLI utility for automated, deterministic `Foo` template instantiation.

## References

- [Template-Driven Agent Framework Documentation](references/documentation.md)
- [arch-mobile-system-design](../arch-mobile-system-design/SKILL.md)
- [arch-multi-module-project-structure](../arch-multi-module-project-structure/SKILL.md)

## Trigger Phrases

- "template-driven agent framework", "scaffold feature", "Foo templates"
- "token sipping protocol", "architecture verification checklist", "bottom-up scaffolding"
