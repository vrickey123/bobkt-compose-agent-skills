---
name: build-gradle-kts
description: Project build script templates and Version Catalog configurations (libs.versions.toml, root build.gradle.kts, app/build.gradle.kts) for Android Jetpack Compose projects.
license: Apache-2.0
metadata:
  author: vrickey123
  last-updated: '2026-09-15'
  keywords:
  - Gradle
  - build.gradle.kts
  - libs.versions.toml
  - Version Catalog
  - Dagger Hilt
  - Jetpack Compose
---

# Build: Gradle Build Scripts & Version Catalog

## Key Concepts

| Class / Concept | Purpose & Responsibility |
| :--- | :--- |
| Version Catalog (`libs.versions.toml`) | Centralized dependency management for versions, libraries, and plugins across all Gradle modules. |
| Root `build.gradle.kts` | Top-level build script declaring common plugins with `apply false` to avoid subproject resolution errors. |
| Application `build.gradle.kts` | App-level build script configuring `android { ... }` SDK targets, Compose, Hilt, and dependencies. |
| Version Lookup & Fallback | Dynamic lookup of latest stable dependencies with automatic fallback to last known cross-compatible versions. |

## Core Rules & Guardrails
1. **Dynamic Version Lookup**: On project creation or dependency scaffolding, check for the latest stable versions of dependencies and plugins (AGP, Kotlin, KSP, Dagger Hilt, Compose BOM, Coroutines, AndroidX).
2. **Conflict Resolution & Fallback**: If version conflicts or toolchain incompatibilities arise (e.g. AGP/Kotlin compiler mismatches, KSP plugin version skew, or Hilt variant API errors), fallback to the last known cross-compatible version set defined in `libs_versions_toml_template.md`.
3. **Version Catalog Alignment**: All module dependencies must reference `libs.versions.toml` library and plugin aliases rather than hardcoding version strings in `build.gradle.kts`.
4. **Plugin Classpath Isolation**: Root `build.gradle.kts` must declare subproject plugins with `apply false`.
5. **Target Compatibility**: Align Java compatibility (`JavaVersion.VERSION_11` / `JavaVersion.VERSION_17`), runtime JDK (**JDK 17+** enforced by Kotlin `2.5.0+`), and SDK versions (`compileSdk`, `targetSdk`, `minSdk`).
6. **Build Features & KSP Wiring**: Enable `compose = true` and `buildConfig = true` (when exposing `BuildConfig.API_KEY` from `local.properties`) in `buildFeatures`, and configure `ksp(libs.hilt.compiler)`, `ksp(libs.androidx.hilt.compiler)`, and `ksp(libs.androidx.room.compiler)` via `com.google.devtools.ksp`. When using **Kotlin `2.5.0+` with Hilt `2.61+`**, also declare `ksp(libs.kotlin.metadata.jvm)` (and `kspAndroidTest(libs.kotlin.metadata.jvm)` where `kspAndroidTest(libs.hilt.compiler)` is used) in `:app` and any Hilt library submodule to override Hilt's transitive `kotlin-metadata-jvm` version (Dagger issue #5415). In multi-module Android library submodules combining Hilt with `kotlin.serialization` (`:core:network`, `:feature:*-data`), also declare `implementation(libs.androidx.core.ktx)` (`1.20.0+`) so `androidx.annotation:annotation-experimental` upgrades from `1.3.1` to `1.4.1+`, avoiding Android Studio's `@InternalSerializationApi` Lint false positive on `@Serializable` classes.
7. **Namespace & Package Naming Convention**: Fallback to `com.example.fooapp` for greenfield template fallbacks (`namespace = "com.example.fooapp"`). When an `:app` module exists or the user specifies a company and app name (e.g. `com.<company>.<appname>`), derive all feature and core module namespaces under that root domain: `com.<company>.<appname>.core.<module>` and `com.<company>.<appname>.feature.<feature>.<layer>`.

## Cross-Compatible Version Fallback Matrix

When version lookup encounters conflicts or resolution failures, use the verified baseline:

| Catalog Variable | Artifact / Plugin ID | Fallback Version |
| :--- | :--- | :--- |
| `agp` | `com.android.application` / `com.android.library` | `9.5.3` |
| `kotlin` | `org.jetbrains.kotlin.jvm` / `org.jetbrains.kotlin.plugin.compose` / `org.jetbrains.kotlin.plugin.serialization` | `2.5.0` |
| `ksp` | `com.google.devtools.ksp` | `2.3.16` |
| `coreKtx` | `androidx.core:core-ktx` | `1.20.0` |
| `annotation` | `androidx.annotation:annotation` | `1.11.0` |
| `composeBom` | `androidx.compose:compose-bom` (`foundation`, `material3`, `material-icons-extended`, `ui`) | `2026.12.00` |
| `lifecycleRuntimeKtx` | `androidx.lifecycle:lifecycle-runtime-ktx` / `viewmodel-ktx` / `viewmodel-compose` / `runtime-compose` / `viewmodel-navigation3` | `2.11.1` |
| `activityCompose` | `androidx.activity:activity-compose` | `1.13.1` |
| `hilt` | `com.google.dagger:hilt-android` / `hilt-compiler` / `hilt-android-testing` | `2.61` |
| `kotlin` *(metadata override)* | `org.jetbrains.kotlin:kotlin-metadata-jvm` (required in `ksp(...)` with Hilt `2.61` + Kotlin `2.5.0`) | `2.5.0` |
| `hiltNavigationCompose` | `androidx.hilt:hilt-navigation-compose` / `hilt-work` / `hilt-compiler` | `1.4.0` |
| `room` | `androidx.room:room-runtime` / `room-ktx` / `room-paging` / `room-compiler` | `2.8.5` |
| `paging` | `androidx.paging:paging-runtime` / `paging-compose` | `3.5.3` |
| `work` | `androidx.work:work-runtime-ktx` / `work-testing` | `2.12.0` |
| `coil` | `io.coil-kt.coil3:coil-compose` / `coil-network-okhttp` | `3.7.0` |
| `coroutines` | `org.jetbrains.kotlinx:kotlinx-coroutines-core` / `android` / `test` | `1.11.0` |
| `kotlinxDatetime` | `org.jetbrains.kotlinx:kotlinx-datetime` | `0.8.0` |
| `kotlinxSerializationJson` | `org.jetbrains.kotlinx:kotlinx-serialization-json` | `1.13.0` |
| `retrofit` | `com.squareup.retrofit2:retrofit` / `converter-kotlinx-serialization` | `3.0.0` |
| `okhttp` | `com.squareup.okhttp3:okhttp` / `mockwebserver` | `5.5.1` |
| `navigation3` | `androidx.navigation3:navigation3-runtime` / `navigation3-ui` | `1.2.2` |
| `navigationCompose` | `androidx.navigation:navigation-compose` (optional Navigation 2) | `2.10.2` |
| `firebaseBom` | `com.google.firebase:firebase-bom` / `firebase-messaging` (optional push sync) | `35.3.0` |
| `junit` / `junitVersion` / `espressoCore` / `androidxTestCore` | `junit`, `androidx.test.ext:junit`, `espresso-core`, `androidx.test:core-ktx` | `4.13.2` / `1.3.0` / `3.7.0` / `1.7.0` |
| `mockk` / `robolectric` | `io.mockk:mockk`, `org.robolectric:robolectric` | `1.14.13` / `4.18.1` |

## Code Templates & Assets
- [libs_versions_toml_template.md](assets/libs_versions_toml_template.md): Version catalog template with dependencies, versions, and plugins.
- [app_build_gradle_kts_template.md](assets/app_build_gradle_kts_template.md): App-level `build.gradle.kts` template with Compose and Hilt dependencies.
- [project_build_gradle_kts_template.md](assets/project_build_gradle_kts_template.md): Root `build.gradle.kts` template for plugin classpath declarations.

## References
- [Gradle Reference Documentation](references/documentation.md)
- [Android Gradle Plugin Release Notes](https://developer.android.com/build/releases/gradle-plugin)

## Trigger Phrases
- "build.gradle.kts", "libs.versions.toml", "Version Catalog"
- "app build.gradle.kts", "root build.gradle.kts", "project build script"
