from __future__ import annotations

import re
import shutil
from pathlib import Path

from logseq_to_markdown.config import Config


def copy_assets(config: Config) -> None:
    """Copy the assets directory from graph to output."""
    if not config.copy_assets:
        return
    src = config.assets_dir
    if not src.is_dir():
        return
    dst = config.output_dir / "assets"
    if config.dry_run:
        return
    if dst.exists():
        shutil.rmtree(dst)
    shutil.copytree(src, dst)


def fix_asset_paths(text: str, source_rel_dir: str) -> str:
    """Fix ../assets/ paths to be relative to the output file location.

    In Logseq, assets are referenced as ../assets/file.
    In output, assets/ sits at the root, so we need to adjust the relative path
    based on how deep the source file is nested.
    """
    # Count directory depth of the source file
    depth = source_rel_dir.count("/") if source_rel_dir else 0
    prefix = "../" * (depth + 1) if depth > 0 else ""

    # Replace ../assets/ with the correct relative path
    text = re.sub(
        r"\.\./assets/",
        f"{prefix}assets/" if prefix else "assets/",
        text,
    )
    return text
