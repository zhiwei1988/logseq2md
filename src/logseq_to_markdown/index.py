from __future__ import annotations

from pathlib import Path

from logseq_to_markdown.parser import Block, parse_file


class GlobalIndex:
    """Index of block UUIDs and page names across the entire graph."""

    def __init__(self) -> None:
        # uuid -> first line of block content
        self.block_refs: dict[str, str] = {}
        # page name (lowercase) -> relative output path
        self.page_names: dict[str, str] = {}

    def scan_file(self, path: Path, blocks: list[Block]) -> None:
        """Index all block IDs from a parsed file."""
        for block in self._iter_all(blocks):
            if block.block_id:
                # Use first line of content as the reference text
                first_line = block.content.split("\n")[0].strip()
                if first_line:
                    self.block_refs[block.block_id] = first_line

    def register_page(self, page_name: str, output_path: str) -> None:
        """Register a page name -> output path mapping."""
        self.page_names[page_name.lower()] = output_path

    def resolve_block_ref(self, uuid: str) -> str | None:
        """Resolve a ((uuid)) reference to its text content."""
        return self.block_refs.get(uuid)

    def resolve_page_link(self, page_name: str) -> str | None:
        """Resolve a [[page]] link to its output path."""
        return self.page_names.get(page_name.lower())

    def _iter_all(self, blocks: list[Block]):
        for b in blocks:
            yield b
            yield from self._iter_all(b.children)
