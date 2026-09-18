#!/usr/bin/env python3
"""
Template-Driven Feature Scaffolder for Android & Kotlin Compose.
Aligns with Return Zero Clean Architecture, Microsoft Semantic Kernel/AutoGen workflows,
and agentskills.io specifications.

Executes bottom-up feature scaffolding across the 6 compilation stages:
  Stage 1: Core Modules (:core:*)
  Stage 2: Feature-API Module (:feature:*-api)
  Stage 3: Feature-Data Module (:feature:*-data)
  Stage 4: Feature Module (:feature:*)
  Stage 5: App Module Integration (:app)
  Stage 6: Project Gradle Sync & Verification

Usage:
    python3 scaffold_feature.py --name Article --package com.example.feature.article --output ./output
"""

import argparse
import os
import re
import sys
from pathlib import Path


def parse_args():
    parser = argparse.ArgumentParser(
        description="Scaffold Android feature triad bottom-up from canonical Foo templates."
    )
    parser.add_argument(
        "--name",
        "-n",
        required=True,
        help="PascalCase feature entity name (e.g. Article, Podcast, Bookmark)",
    )
    parser.add_argument(
        "--package",
        "-p",
        required=True,
        help="Root package for the feature (e.g. com.example.feature.article)",
    )
    parser.add_argument(
        "--output",
        "-o",
        default="./scaffolded_output",
        help="Output root directory",
    )
    parser.add_argument(
        "--dedicated-detail",
        action="store_true",
        default=False,
        help="Opt-in to Pattern 2: Dedicated 'detail' model architecture (FooDetail, DetailInsetItem, FooDetailRepository, etc.). Defaults to False (Pattern 1: Shared Item Model).",
    )
    return parser.parse_args()


def to_kebab(pascal_str: str) -> str:
    s = re.sub("(.)([A-Z][a-z]+)", r"\1-\2", pascal_str)
    return re.sub("([a-z0-9])([A-Z])", r"\1-\2", s).lower()


def to_snake(pascal_str: str) -> str:
    return to_kebab(pascal_str).replace("-", "_")


def to_camel_accessor(*kebab_parts: str) -> str:
    full_kebab = "-".join(kebab_parts)
    words = full_kebab.split("-")
    return words[0] + "".join(w.capitalize() for w in words[1:])


def extract_all_code_blocks(template_content: str) -> list:
    """Extract all Kotlin code blocks from a Markdown template file."""
    return re.findall(r"```kotlin\s*\n(.*?)\n```", template_content, re.DOTALL)


def extract_code_block(template_content: str) -> str:
    """Extract first Kotlin code content from a Markdown template file."""
    blocks = extract_all_code_blocks(template_content)
    if blocks:
        return blocks[0]
    return template_content


def substitute_template(
    code: str, pascal: str, snake: str, kebab: str, package: str
) -> str:
    """Substitute Foo abstractions with target feature identifiers."""
    pascal_plural = f"{pascal}s" if not pascal.endswith("s") else pascal
    snake_plural = f"{snake}s" if not snake.endswith("s") else snake

    res = code

    # Package replacements
    res = re.sub(
        r"package com\.example\.feature\.foo_detail\.api\.model",
        f"package {package}.api.model",
        res,
    )
    res = re.sub(
        r"package com\.example\.feature\.foo_detail\.api\.repository",
        f"package {package}.api.repository",
        res,
    )
    res = re.sub(
        r"package com\.example\.feature\.foo_detail\.api\.usecase",
        f"package {package}.api.usecase",
        res,
    )
    res = re.sub(
        r"package com\.example\.feature\.foo_detail\.data\.repository",
        f"package {package}.data.repository",
        res,
    )
    res = re.sub(
        r"package com\.example\.feature\.foo_detail\.data\.mapper",
        f"package {package}.data.mapper",
        res,
    )
    res = re.sub(
        r"package com\.example\.feature\.foo_detail\.data\.di",
        f"package {package}.data.di",
        res,
    )
    res = re.sub(
        r"package com\.example\.feature\.foo_detail\.data",
        f"package {package}.data",
        res,
    )
    res = re.sub(
        r"package com\.example\.feature\.foo_detail\.ui",
        f"package {package}.ui",
        res,
    )
    res = re.sub(
        r"package com\.example\.feature\.foo_detail",
        f"package {package}.ui",
        res,
    )
    res = re.sub(
        r"package com\.example\.feature\.foo_list\.api\.repository",
        f"package {package}.api.repository",
        res,
    )
    res = re.sub(
        r"package com\.example\.feature\.foo_list\.api\.usecase",
        f"package {package}.api.usecase",
        res,
    )
    res = re.sub(
        r"package com\.example\.feature\.foo_list\.api\.model",
        f"package {package}.api.model",
        res,
    )
    res = re.sub(
        r"package com\.example\.feature\.foo_list\.api",
        f"package {package}.api",
        res,
    )
    res = re.sub(
        r"package com\.example\.feature\.foo_list\.data\.repository",
        f"package {package}.data.repository",
        res,
    )
    res = re.sub(
        r"package com\.example\.feature\.foo_list\.data\.mapper",
        f"package {package}.data.mapper",
        res,
    )
    res = re.sub(
        r"package com\.example\.feature\.foo_list\.data\.di",
        f"package {package}.data.di",
        res,
    )
    res = re.sub(
        r"package com\.example\.feature\.foo_list\.data",
        f"package {package}.data",
        res,
    )
    res = re.sub(
        r"package com\.example\.feature\.foo_list\.ui",
        f"package {package}.ui",
        res,
    )
    res = re.sub(
        r"package com\.example\.feature\.foo_list",
        f"package {package}",
        res,
    )
    res = re.sub(
        r"package com\.example\.core\.database\.entity",
        f"package {package}.data.local",
        res,
    )
    res = re.sub(
        r"package com\.example\.core\.database\.dao",
        f"package {package}.data.local",
        res,
    )
    res = re.sub(
        r"package com\.example\.core\.network\.model",
        f"package {package}.data.remote",
        res,
    )

    # Import replacements
    res = re.sub(
        r"import com\.example\.feature\.foo_detail\.api\.repository\.FooDetailRepository",
        f"import {package}.api.repository.{pascal}DetailRepository",
        res,
    )
    res = re.sub(
        r"import com\.example\.feature\.foo_detail\.data\.repository\.FooDetailRepositoryImpl",
        f"import {package}.data.repository.{pascal}DetailRepositoryImpl",
        res,
    )
    res = re.sub(
        r"import com\.example\.feature\.foo_detail\.api\.usecase\.GetFooDetailUseCase",
        f"import {package}.api.usecase.Get{pascal}DetailUseCase",
        res,
    )
    res = re.sub(
        r"import com\.example\.feature\.foo_detail\.api\.model\.FooDetail",
        f"import {package}.api.model.{pascal}Detail",
        res,
    )
    res = re.sub(
        r"import com\.example\.feature\.foo_detail\.api\.model\.FooItemDetail",
        f"import {package}.api.model.{pascal}Detail",
        res,
    )
    res = re.sub(
        r"import com\.example\.feature\.foo_detail\.api\.model\.",
        f"import {package}.api.model.",
        res,
    )
    res = re.sub(
        r"import com\.example\.feature\.foo_detail\.data\.mapper\.",
        f"import {package}.data.mapper.",
        res,
    )
    res = re.sub(
        r"import com\.example\.feature\.foo_detail\.data\.di\.",
        f"import {package}.data.di.",
        res,
    )
    res = re.sub(
        r"import com\.example\.core\.database\.dao\.FooDetailEntityDao",
        f"import {package}.data.local.{pascal}DetailEntityDao",
        res,
    )
    res = re.sub(
        r"import com\.example\.core\.database\.dao\.DetailEntityDao",
        f"import {package}.data.local.{pascal}DetailEntityDao",
        res,
    )
    res = re.sub(
        r"import com\.example\.core\.database\.dao\.DetailDao",
        f"import {package}.data.local.{pascal}DetailDao",
        res,
    )
    res = re.sub(
        r"import com\.example\.core\.database\.dao\.FooItemEntityDao",
        f"import {package}.data.local.{pascal}ItemEntityDao",
        res,
    )
    res = re.sub(
        r"import com\.example\.core\.database\.dao\.ItemEntityDao",
        f"import {package}.data.local.{pascal}ItemEntityDao",
        res,
    )
    res = re.sub(
        r"import com\.example\.core\.database\.entity\.DetailEntity",
        f"import {package}.data.local.{pascal}DetailEntity",
        res,
    )
    res = re.sub(
        r"import com\.example\.core\.network\.model\.NetworkDetailInset",
        f"import {package}.data.remote.Network{pascal}DetailInset",
        res,
    )
    res = re.sub(
        r"import com\.example\.core\.network\.model\.NetworkDetail",
        f"import {package}.data.remote.Network{pascal}Detail",
        res,
    )
    res = re.sub(
        r"import com\.example\.feature\.foo_list\.api\.repository\.FooItemsRepository",
        f"import {package}.api.repository.{pascal_plural}Repository",
        res,
    )
    res = re.sub(
        r"import com\.example\.feature\.foo_list\.api\.usecase\.GetFooItemsUseCase",
        f"import {package}.api.usecase.Get{pascal_plural}UseCase",
        res,
    )
    res = re.sub(
        r"import com\.example\.feature\.foo_list\.api\.usecase\.PerformFooActionUseCase",
        f"import {package}.api.usecase.Perform{pascal}ActionUseCase",
        res,
    )
    res = re.sub(
        r"import com\.example\.feature\.foo_list\.api\.model\.",
        f"import {package}.api.model.",
        res,
    )
    res = re.sub(
        r"import com\.example\.feature\.foo_list\.data\.mapper\.",
        f"import {package}.data.mapper.",
        res,
    )
    res = re.sub(
        r"import com\.example\.feature\.foo_list\.data\.repository\.FooItemsRepositoryImpl",
        f"import {package}.data.repository.{pascal_plural}RepositoryImpl",
        res,
    )

    # Identifiers and types (longer / more specific first)
    res = res.replace("FooDetailPattern2ViewModel", f"{pascal}DetailViewModel")
    res = res.replace("FooDetailPattern2UiState", f"{pascal}DetailUiState")
    res = res.replace("FooDetailPattern2Route", f"{pascal}DetailRoute")
    res = res.replace("FooDetailPattern2Screen", f"{pascal}DetailScreen")
    res = res.replace("FooDetailViewModel", f"{pascal}DetailViewModel")
    res = res.replace("FooDetailUiState", f"{pascal}DetailUiState")
    res = res.replace("FooDetailRoute", f"{pascal}DetailRoute")
    res = res.replace("FooDetailScreen", f"{pascal}DetailScreen")
    res = res.replace("FooItemsRepositoryImpl", f"{pascal_plural}RepositoryImpl")
    res = res.replace("FooItemsRepositoryHiltModule", f"{pascal_plural}RepositoryHiltModule")
    res = res.replace("bindFooItemsRepository", f"bind{pascal_plural}Repository")
    res = res.replace("FooItemsRepository", f"{pascal_plural}Repository")
    res = res.replace("FooDetailRepositoryImpl", f"{pascal}DetailRepositoryImpl")
    res = res.replace("FooDetailRepositoryHiltModule", f"{pascal}DetailRepositoryHiltModule")
    res = res.replace("FooDetailHiltModule", f"{pascal}DetailHiltModule")
    res = res.replace("bindFooDetailRepository", f"bind{pascal}DetailRepository")
    res = res.replace("FooDetailRepository", f"{pascal}DetailRepository")
    res = res.replace("GetFooItemDetailUseCase", f"Get{pascal}DetailUseCase")
    res = res.replace("GetFooDetailUseCase", f"Get{pascal}DetailUseCase")
    res = res.replace("GetFooItemsUseCase", f"Get{pascal_plural}UseCase")
    res = res.replace("PerformFooActionUseCase", f"Perform{pascal}ActionUseCase")
    res = res.replace("FooDetailMapper", f"{pascal}DetailMapper")
    res = res.replace("FooItemMapper", f"{pascal}ItemMapper")
    res = res.replace("FooListScreen", f"{pascal}ListScreen")
    res = res.replace("FooListRoute", f"{pascal}ListRoute")
    res = res.replace("FooListViewModel", f"{pascal}ListViewModel")
    res = res.replace("FooListUiState", f"{pascal}ListUiState")
    res = res.replace("FooListItemCard", f"{pascal}ListItemCard")
    res = res.replace("FooItemDetail", f"{pascal}Detail")
    res = res.replace("FooDetail", f"{pascal}Detail")
    res = res.replace("FooItemEntity", f"{pascal}ItemEntity")
    res = res.replace("FooDetailEntityDao", f"{pascal}DetailEntityDao")
    res = res.replace("DetailEntityDao", f"{pascal}DetailEntityDao")
    res = res.replace("DetailDao", f"{pascal}DetailDao")
    res = res.replace("FooItemEntityDao", f"{pascal}ItemEntityDao")
    res = res.replace("ItemEntityDao", f"{pascal}ItemEntityDao")
    res = res.replace("NetworkDetailInset", f"Network{pascal}DetailInset")
    res = res.replace("NetworkDetail", f"Network{pascal}Detail")
    res = res.replace("FooCounters", f"{pascal}Counters")
    res = res.replace("FooActions", f"{pascal}Actions")
    res = res.replace("FooActionKind", f"{pascal}ActionKind")
    res = res.replace("FooItem", f"{pascal}Item")
    res = res.replace("NetworkItem", f"Network{pascal}Item")
    res = res.replace("NetworkItemsPage", f"Network{pascal_plural}Page")
    res = res.replace("foo-list", f"{kebab}-list")
    res = res.replace("foo-detail", f"{kebab}-detail")
    res = res.replace("foo_list", f"{snake}_list")
    res = res.replace("foo_detail", f"{snake}_detail")
    res = res.replace("fooItemsRepository", f"{snake_plural}Repository")
    res = res.replace("fooItemsRepo", f"{snake_plural}Repo")
    res = res.replace("fooDetailRepository", f"{snake}DetailRepository")
    res = res.replace("performFooActionUseCase", f"perform{pascal}ActionUseCase")
    res = res.replace("getFooItemsUseCase", f"get{pascal_plural}UseCase")
    res = res.replace("getFooItemDetailUseCase", f"get{pascal}DetailUseCase")
    res = res.replace("getFooDetailUseCase", f"get{pascal}DetailUseCase")
    res = res.replace("fooDetailEntityDao", f"{snake}DetailEntityDao")
    res = res.replace("detailEntityDao", f"{snake}DetailEntityDao")
    res = res.replace("detailDao", f"{snake}DetailDao")
    res = res.replace("fooItemEntityDao", f"{snake}ItemEntityDao")
    res = res.replace("itemEntityDao", f"{snake}ItemEntityDao")
    res = res.replace("fooItem", f"{snake}Item")
    res = res.replace("fooItems", f"{snake_plural}")
    res = res.replace("fooDetail", f"{snake}Detail")

    return res


def write_file(path: Path, content: str):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def main():
    args = parse_args()
    pascal = args.name
    kebab = to_kebab(pascal)
    snake = to_snake(pascal)
    package = args.package
    pkg_path = package.replace(".", "/")
    output_dir = Path(args.output).resolve()
    pascal_plural = f"{pascal}s" if not pascal.endswith("s") else pascal
    dedicated_detail = args.dedicated_detail
    pattern_label = (
        "Pattern 2: Dedicated 'detail' model (vrickey123 spec)"
        if dedicated_detail
        else "Pattern 1: Shared Item model (Return Zero spec)"
    )

    # Determine project root
    script_dir = Path(__file__).resolve().parent
    repo_root = script_dir.parent.parent

    print("\n" + "=" * 70)
    print(f"=== Six-Stage Bottom-Up Feature Scaffolder: {pascal} ===")
    print(f"Package: {package}")
    print(f"Pattern: {pattern_label}")
    print(f"Output:  {output_dir}")
    print("=" * 70 + "\n")

    # =========================================================================
    # Stage 1: Core Modules Verification
    # =========================================================================
    print("[STAGE 1] Verifying Core Infrastructure Dependencies (:core:*)...")
    core_modules = [
        "core-network",
        "core-database-item-dao",
        "core-database-outbox-dao",
        "core-outbox-dispatcher",
        "core-ui",
        "core-utils",
    ]
    for core in core_modules:
        core_path = repo_root / core
        status = "FOUND" if core_path.exists() else "EXTERNAL"
        print(f"  - Core Module `{core}`: {status}")
    print("  [OK] Stage 1 Core verification completed.\n")

    # =========================================================================
    # Stage 2: Feature-API Module (:feature:*-api) - Pure Domain Contracts
    # =========================================================================
    print(f"[STAGE 2] Scaffolding Feature-API Module (:feature:{kebab}-api)...")
    api_dir = output_dir / f"feature-{kebab}-api"

    # API build.gradle.kts
    api_gradle = """plugins {
    alias(libs.plugins.kotlin.jvm)
}

dependencies {
    implementation(projects.core.model)
    implementation(libs.kotlinx.coroutines.core)
    implementation(libs.javax.inject)
}
"""
    write_file(api_dir / "build.gradle.kts", api_gradle)
    print(f"  [OK] Generated feature-{kebab}-api/build.gradle.kts")

    # Domain Models
    model_templates = [
        (repo_root / "data-model/assets/FooItemTemplate.md", f"api/model/{pascal}Item.kt"),
        (repo_root / "data-model/assets/FooCountersTemplate.md", f"api/model/{pascal}Counters.kt"),
        (repo_root / "data-model/assets/FooActionsTemplate.md", f"api/model/{pascal}Actions.kt"),
        (repo_root / "data-model/assets/FooActionKindTemplate.md", f"api/model/{pascal}ActionKind.kt"),
        (repo_root / "data-model/assets/CommentTemplate.md", "api/model/Comment.kt"),
    ]
    if dedicated_detail:
        model_templates.extend([
            (repo_root / "data-model/assets/FooDetailTemplate.md", f"api/model/{pascal}Detail.kt"),
            (repo_root / "data-model/assets/DetailInsetItemTemplate.md", "api/model/DetailInsetItem.kt"),
        ])
    else:
        model_templates.append(
            (repo_root / "data-model/assets/FooItemDetailTemplate.md", f"api/model/{pascal}Detail.kt")
        )

    for tmpl, rel in model_templates:
        if tmpl.exists():
            code = extract_code_block(tmpl.read_text(encoding="utf-8"))
            subbed = substitute_template(code, pascal, snake, kebab, package)
            dest = api_dir / f"src/main/kotlin/{pkg_path}/{rel}"
            write_file(dest, subbed)
            print(f"  [OK] Generated feature-{kebab}-api/src/main/kotlin/{pkg_path}/{rel}")

    # Domain Repository Interface(s)
    repo_tmpl = repo_root / "data-repository/assets/FooItemsRepositoryTemplate.md"
    if repo_tmpl.exists():
        blocks = extract_all_code_blocks(repo_tmpl.read_text(encoding="utf-8"))
        if blocks:
            part1_code = re.sub(r"// =+.*", "", blocks[0], flags=re.DOTALL).strip()
            subbed_interface = substitute_template(part1_code, pascal, snake, kebab, package)
            dest = api_dir / f"src/main/kotlin/{pkg_path}/api/repository/{pascal_plural}Repository.kt"
            write_file(dest, subbed_interface)
            print(f"  [OK] Generated feature-{kebab}-api/src/main/kotlin/{pkg_path}/api/repository/{pascal_plural}Repository.kt")

    if dedicated_detail:
        detail_repo_tmpl = repo_root / "data-repository/assets/FooDetailRepositoryTemplate.md"
        if detail_repo_tmpl.exists():
            blocks = extract_all_code_blocks(detail_repo_tmpl.read_text(encoding="utf-8"))
            if blocks:
                part1_code = re.sub(r"// =+.*", "", blocks[0], flags=re.DOTALL).strip()
                subbed_interface = substitute_template(part1_code, pascal, snake, kebab, package)
                dest = api_dir / f"src/main/kotlin/{pkg_path}/api/repository/{pascal}DetailRepository.kt"
                write_file(dest, subbed_interface)
                print(f"  [OK] Generated feature-{kebab}-api/src/main/kotlin/{pkg_path}/api/repository/{pascal}DetailRepository.kt")

    # Domain UseCases
    usecase_templates = [
        (repo_root / "domain-usecase/assets/PerformFooActionUseCaseTemplate.md", f"api/usecase/Perform{pascal}ActionUseCase.kt"),
    ]
    if dedicated_detail:
        usecase_templates.append(
            (repo_root / "domain-usecase/assets/GetFooDetailUseCaseTemplate.md", f"api/usecase/Get{pascal}DetailUseCase.kt")
        )
    else:
        usecase_templates.append(
            (repo_root / "domain-usecase/assets/GetFooItemDetailUseCaseTemplate.md", f"api/usecase/Get{pascal}DetailUseCase.kt")
        )

    for tmpl, rel in usecase_templates:
        if tmpl.exists():
            code = extract_code_block(tmpl.read_text(encoding="utf-8"))
            subbed = substitute_template(code, pascal, snake, kebab, package)
            dest = api_dir / f"src/main/kotlin/{pkg_path}/{rel}"
            write_file(dest, subbed)
            print(f"  [OK] Generated feature-{kebab}-api/src/main/kotlin/{pkg_path}/{rel}")

    print("  [OK] Stage 2 Feature-API scaffolding completed.\n")

    # =========================================================================
    # Stage 3: Feature-Data Module (:feature:*-data) - Persistence & Networking
    # =========================================================================
    print(f"[STAGE 3] Scaffolding Feature-Data Module (:feature:{kebab}-data)...")
    data_dir = output_dir / f"feature-{kebab}-data"
    api_accessor = to_camel_accessor(kebab, "api")

    data_gradle = f"""plugins {{
    alias(libs.plugins.android.library)
    alias(libs.plugins.kotlin.android)
    alias(libs.plugins.ksp)
    alias(libs.plugins.hilt)
}}

android {{
    namespace = "{package}.data"
    compileSdk = 35

    defaultConfig {{
        minSdk = 24
    }}
}}

dependencies {{
    implementation(projects.feature.{api_accessor})
    implementation(projects.core.database)
    implementation(projects.core.network)
    implementation(projects.core.outboxDispatcher)

    implementation(libs.androidx.room.runtime)
    implementation(libs.androidx.room.ktx)
    ksp(libs.androidx.room.compiler)

    implementation(libs.hilt.android)
    ksp(libs.hilt.compiler)
}}
"""
    write_file(data_dir / "build.gradle.kts", data_gradle)
    print(f"  [OK] Generated feature-{kebab}-data/build.gradle.kts")

    # Local Room Entity for Item
    entity_tmpl = repo_root / "core-database-item-dao/assets/FooItemEntityTemplate.md"
    if entity_tmpl.exists():
        code = extract_code_block(entity_tmpl.read_text(encoding="utf-8"))
        subbed = substitute_template(code, pascal, snake, kebab, package)
        dest = data_dir / f"src/main/kotlin/{pkg_path}/data/local/{pascal}ItemEntity.kt"
        write_file(dest, subbed)
        print(f"  [OK] Generated feature-{kebab}-data/src/main/kotlin/{pkg_path}/data/local/{pascal}ItemEntity.kt")

    # Three-Model Mappers
    mapper_tmpl = repo_root / "data-repository/assets/FooItemMapperTemplate.md"
    if mapper_tmpl.exists():
        code = extract_code_block(mapper_tmpl.read_text(encoding="utf-8"))
        subbed = substitute_template(code, pascal, snake, kebab, package)
        dest = data_dir / f"src/main/kotlin/{pkg_path}/data/mapper/{pascal}ItemMapper.kt"
        write_file(dest, subbed)
        print(f"  [OK] Generated feature-{kebab}-data/src/main/kotlin/{pkg_path}/data/mapper/{pascal}ItemMapper.kt")

    # Repository Implementation (Part 2 of FooItemsRepositoryTemplate)
    if repo_tmpl.exists():
        blocks = extract_all_code_blocks(repo_tmpl.read_text(encoding="utf-8"))
        if len(blocks) > 1:
            part2_code = re.sub(r"// =+.*", "", blocks[1], flags=re.DOTALL).strip()
            subbed_impl = substitute_template(part2_code, pascal, snake, kebab, package)
            dest = data_dir / f"src/main/kotlin/{pkg_path}/data/repository/{pascal_plural}RepositoryImpl.kt"
            write_file(dest, subbed_impl)
            print(f"  [OK] Generated feature-{kebab}-data/src/main/kotlin/{pkg_path}/data/repository/{pascal_plural}RepositoryImpl.kt")

    # Hilt DI Module
    hilt_tmpl = repo_root / "arch-hilt-dependency-injection/assets/FooItemsRepositoryHiltModuleTemplate.md"
    if hilt_tmpl.exists():
        code = extract_code_block(hilt_tmpl.read_text(encoding="utf-8"))
        subbed = substitute_template(code, pascal, snake, kebab, package)
        dest = data_dir / f"src/main/kotlin/{pkg_path}/data/di/{pascal_plural}RepositoryHiltModule.kt"
        write_file(dest, subbed)
        print(f"  [OK] Generated feature-{kebab}-data/src/main/kotlin/{pkg_path}/data/di/{pascal_plural}RepositoryHiltModule.kt")

    if dedicated_detail:
        # Pattern 2 Dedicated Detail Infrastructure
        net_detail_tmpl = repo_root / "core-network/assets/NetworkDetailTemplate.md"
        if net_detail_tmpl.exists():
            code = extract_code_block(net_detail_tmpl.read_text(encoding="utf-8"))
            subbed = substitute_template(code, pascal, snake, kebab, package)
            dest = data_dir / f"src/main/kotlin/{pkg_path}/data/remote/Network{pascal}Detail.kt"
            write_file(dest, subbed)
            print(f"  [OK] Generated feature-{kebab}-data/src/main/kotlin/{pkg_path}/data/remote/Network{pascal}Detail.kt")

        det_entity_tmpl = repo_root / "core-database-item-dao/assets/DetailEntityTemplate.md"
        if det_entity_tmpl.exists():
            code = extract_code_block(det_entity_tmpl.read_text(encoding="utf-8"))
            subbed = substitute_template(code, pascal, snake, kebab, package)
            dest = data_dir / f"src/main/kotlin/{pkg_path}/data/local/{pascal}DetailEntity.kt"
            write_file(dest, subbed)
            print(f"  [OK] Generated feature-{kebab}-data/src/main/kotlin/{pkg_path}/data/local/{pascal}DetailEntity.kt")

        det_dao_tmpl = repo_root / "core-database-item-dao/assets/FooDetailEntityDaoTemplate.md"
        if not det_dao_tmpl.exists():
            det_dao_tmpl = repo_root / "core-database-item-dao/assets/DetailEntityDaoTemplate.md"
        if not det_dao_tmpl.exists():
            det_dao_tmpl = repo_root / "core-database-item-dao/assets/DetailDaoTemplate.md"
        if det_dao_tmpl.exists():
            code = extract_code_block(det_dao_tmpl.read_text(encoding="utf-8"))
            subbed = substitute_template(code, pascal, snake, kebab, package)
            dest = data_dir / f"src/main/kotlin/{pkg_path}/data/local/{pascal}DetailEntityDao.kt"
            write_file(dest, subbed)
            print(f"  [OK] Generated feature-{kebab}-data/src/main/kotlin/{pkg_path}/data/local/{pascal}DetailEntityDao.kt")

        det_mapper_tmpl = repo_root / "data-repository/assets/FooDetailMapperTemplate.md"
        if det_mapper_tmpl.exists():
            code = extract_code_block(det_mapper_tmpl.read_text(encoding="utf-8"))
            subbed = substitute_template(code, pascal, snake, kebab, package)
            dest = data_dir / f"src/main/kotlin/{pkg_path}/data/mapper/{pascal}DetailMapper.kt"
            write_file(dest, subbed)
            print(f"  [OK] Generated feature-{kebab}-data/src/main/kotlin/{pkg_path}/data/mapper/{pascal}DetailMapper.kt")

        detail_repo_tmpl = repo_root / "data-repository/assets/FooDetailRepositoryTemplate.md"
        if detail_repo_tmpl.exists():
            blocks = extract_all_code_blocks(detail_repo_tmpl.read_text(encoding="utf-8"))
            if len(blocks) > 1:
                part2_code = re.sub(r"// =+.*", "", blocks[1], flags=re.DOTALL).strip()
                subbed_impl = substitute_template(part2_code, pascal, snake, kebab, package)
                dest = data_dir / f"src/main/kotlin/{pkg_path}/data/repository/{pascal}DetailRepositoryImpl.kt"
                write_file(dest, subbed_impl)
                print(f"  [OK] Generated feature-{kebab}-data/src/main/kotlin/{pkg_path}/data/repository/{pascal}DetailRepositoryImpl.kt")

        det_hilt_tmpl = repo_root / "arch-hilt-dependency-injection/assets/FooDetailHiltModuleTemplate.md"
        if det_hilt_tmpl.exists():
            code = extract_code_block(det_hilt_tmpl.read_text(encoding="utf-8"))
            subbed = substitute_template(code, pascal, snake, kebab, package)
            dest = data_dir / f"src/main/kotlin/{pkg_path}/data/di/{pascal}DetailHiltModule.kt"
            write_file(dest, subbed)
            print(f"  [OK] Generated feature-{kebab}-data/src/main/kotlin/{pkg_path}/data/di/{pascal}DetailHiltModule.kt")

    print("  [OK] Stage 3 Feature-Data scaffolding completed.\n")

    # =========================================================================
    # Stage 4: Feature Module (:feature:*) - Presentation / Compose UI
    # =========================================================================
    print(f"[STAGE 4] Scaffolding Feature UI Module (:feature:{kebab})...")
    ui_dir = output_dir / f"feature-{kebab}"

    ui_gradle = f"""plugins {{
    alias(libs.plugins.android.library)
    alias(libs.plugins.kotlin.android)
    alias(libs.plugins.compose)
    alias(libs.plugins.hilt)
}}

android {{
    namespace = "{package}"
    compileSdk = 35

    defaultConfig {{
        minSdk = 24
    }}

    buildFeatures {{
        compose = true
    }}
}}

dependencies {{
    implementation(projects.feature.{api_accessor})
    implementation(projects.core.ui)
    implementation(projects.core.designsystem)

    implementation(libs.androidx.lifecycle.viewmodel.compose)
    implementation(libs.androidx.compose.material3)

    implementation(libs.hilt.android)
    ksp(libs.hilt.compiler)
}}
"""
    write_file(ui_dir / "build.gradle.kts", ui_gradle)
    print(f"  [OK] Generated feature-{kebab}/build.gradle.kts")

    # UI State
    state_tmpl = repo_root / "arch-mobile-client-unidirectional-data-flow/assets/FooUiStateTemplate.md"
    if state_tmpl.exists():
        raw_state = extract_code_block(state_tmpl.read_text(encoding="utf-8"))
        state_code = f"""package {package}.ui

import com.example.core.utils.DomainError
import {package}.api.model.{pascal}Item

{raw_state.strip()}
"""
        subbed = substitute_template(state_code, pascal, snake, kebab, package)
        dest = ui_dir / f"src/main/kotlin/{pkg_path}/ui/{pascal}ListUiState.kt"
        write_file(dest, subbed)
        print(f"  [OK] Generated feature-{kebab}/src/main/kotlin/{pkg_path}/ui/{pascal}ListUiState.kt")

    # ViewModel
    vm_tmpl = repo_root / "ui-viewmodel/assets/FooListViewModelTemplate.md"
    if vm_tmpl.exists():
        code = extract_code_block(vm_tmpl.read_text(encoding="utf-8"))
        subbed = substitute_template(code, pascal, snake, kebab, package)
        dest = ui_dir / f"src/main/kotlin/{pkg_path}/ui/{pascal}ListViewModel.kt"
        write_file(dest, subbed)
        print(f"  [OK] Generated feature-{kebab}/src/main/kotlin/{pkg_path}/ui/{pascal}ListViewModel.kt")

    # Screen
    screen_tmpl = repo_root / "ui-screen/assets/FooListScreenTemplate.md"
    if screen_tmpl.exists():
        code = extract_code_block(screen_tmpl.read_text(encoding="utf-8"))
        subbed = substitute_template(code, pascal, snake, kebab, package)
        dest = ui_dir / f"src/main/kotlin/{pkg_path}/ui/{pascal}ListScreen.kt"
        write_file(dest, subbed)
        print(f"  [OK] Generated feature-{kebab}/src/main/kotlin/{pkg_path}/ui/{pascal}ListScreen.kt")

    # Detail UI (Pattern 2 vs Pattern 1)
    if dedicated_detail:
        det_vm_tmpl = repo_root / "ui-viewmodel/assets/FooDetailViewModelTemplate_Pattern2.md"
        det_screen_tmpl = repo_root / "ui-screen/assets/FooDetailScreenTemplate_Pattern2.md"
    else:
        det_vm_tmpl = repo_root / "ui-viewmodel/assets/FooDetailViewModelTemplate.md"
        det_screen_tmpl = repo_root / "ui-screen/assets/FooDetailScreenTemplate.md"

    if det_vm_tmpl.exists():
        code = extract_code_block(det_vm_tmpl.read_text(encoding="utf-8"))
        subbed = substitute_template(code, pascal, snake, kebab, package)
        dest = ui_dir / f"src/main/kotlin/{pkg_path}/ui/{pascal}DetailViewModel.kt"
        write_file(dest, subbed)
        print(f"  [OK] Generated feature-{kebab}/src/main/kotlin/{pkg_path}/ui/{pascal}DetailViewModel.kt")

    if det_screen_tmpl.exists():
        code = extract_code_block(det_screen_tmpl.read_text(encoding="utf-8"))
        subbed = substitute_template(code, pascal, snake, kebab, package)
        dest = ui_dir / f"src/main/kotlin/{pkg_path}/ui/{pascal}DetailScreen.kt"
        write_file(dest, subbed)
        print(f"  [OK] Generated feature-{kebab}/src/main/kotlin/{pkg_path}/ui/{pascal}DetailScreen.kt")

    print("  [OK] Stage 4 Feature UI scaffolding completed.\n")

    # =========================================================================
    # Stage 5: App Module Integration (:app)
    # =========================================================================
    print("[STAGE 5] Generating App Module Integration Snippets (:app)...")
    app_integration_dir = output_dir / "app-integration"
    data_accessor = to_camel_accessor(kebab, "data")
    ui_accessor = to_camel_accessor(kebab)

    nav_graph = f"""package com.example.app.navigation

import androidx.navigation.NavGraphBuilder
import androidx.navigation.compose.composable
import {package}.ui.{pascal}ListRoute
import {package}.ui.{pascal}DetailRoute

fun NavGraphBuilder.{kebab}NavGraph(
    onNavigateToDetail: (String) -> Unit,
    onBackClick: () -> Unit
) {{
    composable("{kebab}-list") {{
        {pascal}ListRoute(
            onItemClick = onNavigateToDetail
        )
    }}
    composable("{kebab}-detail/{{itemId}}") {{
        {pascal}DetailRoute(
            onBackClick = onBackClick
        )
    }}
}}
"""
    write_file(app_integration_dir / f"{pascal}NavGraph.kt", nav_graph)

    app_deps = f"""// Add to app/build.gradle.kts dependencies block:
dependencies {{
    implementation(projects.feature.{ui_accessor})
    implementation(projects.feature.{data_accessor})
}}
"""
    write_file(app_integration_dir / "app_build_dependencies.txt", app_deps)
    print(f"  [OK] Generated app-integration/{pascal}NavGraph.kt")
    print("  [OK] Generated app-integration/app_build_dependencies.txt")
    print("  [OK] Stage 5 App integration completed.\n")

    # =========================================================================
    # Stage 6: Project Gradle Sync & Verification
    # =========================================================================
    print("[STAGE 6] Generating Project Gradle Sync Snippets & Verification Plan...")
    sync_dir = output_dir / "gradle-sync"

    settings_snippet = f"""// Add to settings.gradle.kts:
include(":feature:{kebab}-api")
include(":feature:{kebab}-data")
include(":feature:{kebab}")
"""
    write_file(sync_dir / "settings_gradle_snippet.txt", settings_snippet)

    verification_plan = f"""# Bottom-Up Compilation & Verification Plan for {pascal}

Execute compilation in bottom-up order to guarantee all dependencies resolve cleanly:

1. Compile Feature-API (Pure Kotlin Domain):
   ./gradlew :feature:{kebab}-api:compileKotlin

2. Compile Feature-Data (Room Persistence, Mappers, Repositories):
   ./gradlew :feature:{kebab}-data:compileDebugKotlin

3. Compile Feature UI (ViewModels, Compose Screens, Routes):
   ./gradlew :feature:{kebab}:compileDebugKotlin

4. Assemble Application Binary:
   ./gradlew :app:assembleDebug
"""
    write_file(sync_dir / "verification_plan.md", verification_plan)

    print(f"  [OK] Generated gradle-sync/settings_gradle_snippet.txt")
    print(f"  [OK] Generated gradle-sync/verification_plan.md")
    print("  [OK] Stage 6 Gradle Sync & verification configuration completed.\n")

    print("=" * 70)
    print(f"Feature '{pascal}' scaffolding completed successfully across all 6 stages.")
    print("=" * 70 + "\n")


if __name__ == "__main__":
    main()
