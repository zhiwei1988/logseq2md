from __future__ import annotations

import re
from dataclasses import dataclass

from logseq_to_markdown.config import Config
from logseq_to_markdown.index import GlobalIndex
from logseq_to_markdown.parser import Block


@dataclass
class MarkdownNode:
    kind: str  # heading / paragraph / code / quote / blank
    text: str
    level: int = 0  # heading level for heading


def transform_blocks(
    blocks: list[Block],
    config: Config,
    index: GlobalIndex,
) -> list[MarkdownNode]:
    """Transform a Block tree into a flat list of MarkdownNodes."""
    nodes: list[MarkdownNode] = []
    for block in blocks:
        _transform_block(block, config, index, nodes, depth=0)
    return nodes


def _transform_block(
    block: Block,
    config: Config,
    index: GlobalIndex,
    nodes: list[MarkdownNode],
    depth: int,
) -> None:
    if block.is_property_block and not block.content.strip():
        return

    content = block.content

    # Detect #+BEGIN_QUOTE / #+BEGIN_SRC blocks BEFORE inline transform
    # to preserve indentation in code blocks
    begin_match = re.match(r"#\+BEGIN_QUOTE", content, re.IGNORECASE)
    if begin_match:
        nodes.extend(_transform_quote_block(content))
        return

    src_match = re.match(r"#\+BEGIN_SRC\s*(\S*)", content, re.IGNORECASE)
    if src_match:
        nodes.extend(_transform_code_block(content, src_match.group(1)))
        return

    content = _transform_inline(content, config, index)

    # Detect heading
    heading_match = re.match(r"^(#{1,6})\s+(.*)", content)
    if heading_match:
        level = len(heading_match.group(1))
        text = heading_match.group(2)
        nodes.append(MarkdownNode(kind="heading", text=text, level=level))
        nodes.append(MarkdownNode(kind="blank", text=""))
        for child in block.children:
            _transform_block(child, config, index, nodes, depth=0)
        return

    # Has children -> paragraph; no children -> bullet
    if block.children:
        # Task keyword handling at paragraph level
        task_text = _handle_task_keywords(content, config)
        if task_text is not None:
            nodes.append(MarkdownNode(kind="paragraph", text=task_text))
        else:
            nodes.append(MarkdownNode(kind="paragraph", text=content))
        nodes.append(MarkdownNode(kind="blank", text=""))
        for child in block.children:
            _transform_block(child, config, index, nodes, depth + 1)
    else:
        # Leaf node -> paragraph
        task_text = _handle_task_keywords(content, config)
        if task_text is not None:
            nodes.append(MarkdownNode(kind="paragraph", text=task_text))
        else:
            nodes.append(MarkdownNode(kind="paragraph", text=content))
        nodes.append(MarkdownNode(kind="blank", text=""))


def _handle_task_keywords(text: str, config: Config) -> str | None:
    """Handle TODO/DOING/LATER/NOW/DONE/CANCELED keywords.

    Returns transformed text, or None if no task keyword found.
    """
    m = re.match(r"^(TODO|DOING|LATER|NOW)\s+(.*)", text, re.DOTALL)
    if m:
        if config.keep_tasks:
            return f"[ ] {m.group(2)}"
        return m.group(2)

    m = re.match(r"^(DONE|CANCELED)\s+(.*)", text, re.DOTALL)
    if m:
        if config.keep_tasks:
            return f"[x] {m.group(2)}"
        return m.group(2)

    return None


def _transform_inline(text: str, config: Config, index: GlobalIndex) -> str:
    """Apply all inline syntax transformations."""
    # {{embed [[...]]}} or {{embed ((...))}} -> remove
    text = re.sub(r"\{\{embed\s+(?:\[\[.*?\]\]|\(\(.*?\)\))\}\}", "", text)
    # {{...}} other embeds -> remove
    text = re.sub(r"\{\{[^}]*\}\}", "", text)

    # ((uuid)) -> resolved text or remove
    def _resolve_ref(m: re.Match) -> str:
        uuid = m.group(1)
        resolved = index.resolve_block_ref(uuid)
        return resolved if resolved else ""

    text = re.sub(r"\(\(([0-9a-f-]{36})\)\)", _resolve_ref, text)
    # Catch remaining ((...)) patterns
    text = re.sub(r"\(\(([^)]+)\)\)", _resolve_ref, text)

    # [[page]] -> plain text or markdown link
    def _resolve_page(m: re.Match) -> str:
        page_name = m.group(1)
        if config.page_links == "link":
            path = index.resolve_page_link(page_name)
            if path:
                return f"[{page_name}]({path})"
        return page_name

    text = re.sub(r"\[\[([^\]]+)\]\]", _resolve_page, text)

    # ^^text^^ -> <mark>text</mark>
    text = re.sub(r"\^\^(.+?)\^\^", r"<mark>\1</mark>", text)

    # SCHEDULED: <date> / DEADLINE: <date> -> remove
    text = re.sub(r"(SCHEDULED|DEADLINE):\s*<[^>]*>", "", text)

    # Priority markers [#A] [#B] [#C] -> remove
    text = re.sub(r"\[#[A-C]\]\s*", "", text)

    # Clean up extra whitespace from removals
    text = re.sub(r"  +", " ", text).strip()

    return text


def _transform_quote_block(content: str) -> list[MarkdownNode]:
    """Transform #+BEGIN_QUOTE...#+END_QUOTE to blockquote."""
    lines = content.split("\n")
    inner: list[str] = []
    for line in lines:
        if re.match(r"#\+BEGIN_QUOTE", line, re.IGNORECASE):
            continue
        if re.match(r"#\+END_QUOTE", line, re.IGNORECASE):
            continue
        inner.append(line)
    quote_text = "\n".join(f"> {l}" for l in inner)
    return [
        MarkdownNode(kind="quote", text=quote_text),
        MarkdownNode(kind="blank", text=""),
    ]


def _transform_code_block(content: str, lang: str) -> list[MarkdownNode]:
    """Transform #+BEGIN_SRC...#+END_SRC to fenced code block."""
    lines = content.split("\n")
    inner: list[str] = []
    for line in lines:
        if re.match(r"#\+BEGIN_SRC", line, re.IGNORECASE):
            continue
        if re.match(r"#\+END_SRC", line, re.IGNORECASE):
            continue
        inner.append(line)
    code_text = f"```{lang}\n" + "\n".join(inner) + "\n```"
    return [
        MarkdownNode(kind="code", text=code_text),
        MarkdownNode(kind="blank", text=""),
    ]
