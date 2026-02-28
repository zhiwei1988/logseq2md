from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

from logseq_to_markdown.assets import copy_assets, fix_asset_paths
from logseq_to_markdown.config import Config
from logseq_to_markdown.index import GlobalIndex
from logseq_to_markdown.parser import parse_file
from logseq_to_markdown.renderer import render
from logseq_to_markdown.transformer import transform_blocks


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="logseq2md",
        description="Convert a Logseq graph to standard Markdown",
    )
    parser.add_argument("graph_dir", type=Path, help="Path to Logseq graph directory")
    parser.add_argument("output_dir", type=Path, help="Output directory")
    parser.add_argument(
        "--page-links",
        choices=["text", "link"],
        default="text",
        help="How to handle [[page links]] (default: text)",
    )
    parser.add_argument(
        "--no-copy-assets",
        action="store_true",
        help="Do not copy assets directory",
    )
    parser.add_argument(
        "--flatten-namespaces",
        action="store_true",
        help="Do not convert namespaces to directory structure",
    )
    parser.add_argument(
        "--keep-tasks",
        action="store_true",
        help="Convert TODO/DONE to checkboxes instead of removing",
    )
    parser.add_argument(
        "--include-journals",
        action="store_true",
        help="Include journal files",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview changes without writing files",
    )
    parser.add_argument(
        "-v", "--verbose",
        action="store_true",
        help="Verbose output",
    )

    args = parser.parse_args()

    config = Config(
        graph_dir=args.graph_dir.resolve(),
        output_dir=args.output_dir.resolve(),
        page_links=args.page_links,
        copy_assets=not args.no_copy_assets,
        flatten_namespaces=args.flatten_namespaces,
        keep_tasks=args.keep_tasks,
        include_journals=args.include_journals,
        dry_run=args.dry_run,
        verbose=args.verbose,
    )

    if not config.graph_dir.is_dir():
        print(f"Error: graph directory not found: {config.graph_dir}", file=sys.stderr)
        sys.exit(1)

    _run(config)


def _run(config: Config) -> None:
    index = GlobalIndex()

    # Collect source files
    source_files: list[tuple[Path, str]] = []  # (abs_path, category: "pages"/"journals")

    if config.pages_dir.is_dir():
        for f in sorted(config.pages_dir.glob("*.md")):
            source_files.append((f, "pages"))

    if config.include_journals and config.journals_dir.is_dir():
        for f in sorted(config.journals_dir.glob("*.md")):
            source_files.append((f, "journals"))

    if not source_files:
        print("No .md files found in graph directory.", file=sys.stderr)
        return

    # Phase 1: PARSE + INDEX (scan all files for block refs and page names)
    parsed: list[tuple[Path, str, dict[str, str], list]] = []
    for path, category in source_files:
        text = path.read_text(encoding="utf-8")
        page_props, blocks = parse_file(text)

        # Register page name
        page_name = path.stem.replace("___", "/")
        output_rel = _compute_output_path(path.stem, category, config)
        index.register_page(page_name, output_rel)
        index.scan_file(path, blocks)

        parsed.append((path, category, page_props, blocks))

    if config.verbose:
        print(f"Scanned {len(parsed)} files, indexed {len(index.block_refs)} block refs")

    # Phase 2: TRANSFORM + RENDER + WRITE
    for path, category, page_props, blocks in parsed:
        output_rel = _compute_output_path(path.stem, category, config)
        nodes = transform_blocks(blocks, config, index)
        markdown = render(nodes)

        # Fix asset paths
        rel_dir = str(Path(output_rel).parent)
        markdown = fix_asset_paths(markdown, rel_dir)

        # Prepend YAML front matter from page properties
        front_matter = _build_front_matter(page_props)
        if front_matter:
            markdown = front_matter + "\n" + markdown

        output_path = config.output_dir / output_rel

        if config.dry_run:
            print(f"[dry-run] {path.name} -> {output_rel}")
            if config.verbose:
                print(markdown)
                print("---")
        else:
            output_path.parent.mkdir(parents=True, exist_ok=True)
            output_path.write_text(markdown, encoding="utf-8")
            if config.verbose:
                print(f"{path.name} -> {output_rel}")

    # Phase 3: Copy assets
    if not config.dry_run:
        copy_assets(config)
        if config.verbose and config.copy_assets and config.assets_dir.is_dir():
            print("Copied assets/")

    total = len(parsed)
    if config.dry_run:
        print(f"Dry run complete: {total} files would be written.")
    else:
        print(f"Done: {total} files written to {config.output_dir}")


def _compute_output_path(stem: str, category: str, config: Config) -> str:
    """Compute the relative output path for a file."""
    if category == "journals":
        # 2024_01_15 -> journals/2024-01-15.md
        name = stem.replace("_", "-")
        return f"journals/{name}.md"

    # Pages: handle namespace separator ___
    if config.flatten_namespaces or "___" not in stem:
        return f"{_sanitize_filename(stem)}.md"

    # Namespace: Category___SubPage -> Category/SubPage.md
    parts = stem.split("___")
    parts = [_sanitize_filename(p) for p in parts]
    return "/".join(parts[:-1]) + f"/{parts[-1]}.md"


def _sanitize_filename(name: str) -> str:
    """Sanitize a filename by replacing URL-encoded characters."""
    name = name.replace("%2F", "-")
    return name


def _build_front_matter(props: dict[str, str]) -> str:
    """Build YAML front matter from page properties."""
    if not props:
        return ""
    lines = ["---"]
    for key, value in props.items():
        # Escape YAML special characters
        if any(c in value for c in ":#{}[]|>&*!?") or value.startswith(("'", '"')):
            value = f'"{value}"'
        lines.append(f"{key}: {value}")
    lines.append("---")
    return "\n".join(lines)
