from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class Config:
    graph_dir: Path
    output_dir: Path
    page_links: str = "text"  # "text" or "link"
    copy_assets: bool = True
    flatten_namespaces: bool = False
    keep_tasks: bool = False
    include_journals: bool = False
    dry_run: bool = False
    verbose: bool = False

    @property
    def pages_dir(self) -> Path:
        return self.graph_dir / "pages"

    @property
    def journals_dir(self) -> Path:
        return self.graph_dir / "journals"

    @property
    def assets_dir(self) -> Path:
        return self.graph_dir / "assets"
