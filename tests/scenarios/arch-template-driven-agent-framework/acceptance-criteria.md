# Arch Template-Driven Agent Framework Acceptance Criteria

**Domain**: `arch-template-driven-agent-framework`
**Purpose**: Skill testing acceptance criteria for template-driven code generation, single source of truth, and token conservation.

---

## 1. Correct Import Patterns

### 1.1 Template Architecture Conventions
#### ✅ CORRECT: Asset Reference Patterns
```markdown
<!-- Canonical template located in assets/ directory -->
assets/FooDetailTemplate.md
```

### 1.2 Anti-Patterns (ERRORS)
#### ❌ INCORRECT: Inlining Giant Boilerplate in SKILL.md
```markdown
// WRONG - Bloating SKILL.md beyond 65 lines with inline implementations
```

---

## 2. Construction & Initialization Patterns

### 2.1 ✅ CORRECT: Single Source of Truth
```
assets/             ➔ Production-ready Kotlin code templates (*Template.md)
SKILL.md            ➔ Concise trigger phrases & guardrails (35-65 lines)
documentation.md    ➔ Component overviews & architectural diagrams (90-160 lines)
```

### 2.2 ❌ INCORRECT: Out-of-Sync Code Snippets
```markdown
// WRONG - Divergent copies of code templates across documentation files
```

---

## 3. Code Generation & Idiomatic Usage Patterns

### 3.1 ✅ CORRECT: Scaffolding Feature Generator Compatibility
```python
# scaffold_feature.py compatible template placeholder replacement
${PACKAGE_NAME}
${FEATURE_NAME}
```

### 3.2 ❌ INCORRECT: Unparameterized Static Templates
```kotlin
// WRONG - Hardcoded com.example.foo without scaffolding variables
```
