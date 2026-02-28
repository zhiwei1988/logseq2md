from __future__ import annotations

import re
from dataclasses import dataclass, field


@dataclass
class Block:
    content: str
    indent: int
    children: list[Block] = field(default_factory=list)
    block_id: str | None = None
    properties: dict[str, str] = field(default_factory=dict)
    is_property_block: bool = False


_PROPERTY_RE = re.compile(r"^([a-zA-Z_-]+)::\s*(.*)")
_BULLET_RE = re.compile(r"^([\t ]*)- (.*)")


def _calc_indent(raw: str) -> int:
    """Convert raw indentation string to indent level. 1 tab = 1 level, 2 spaces = 1 level."""
    return raw.count("\t") + raw.count(" ") // 2


def parse_file(text: str) -> tuple[dict[str, str], list[Block]]:
    """Parse a Logseq .md file into page properties and a Block tree."""
    lines = text.split("\n")
    page_props: dict[str, str] = {}
    block_lines: list[str] = []

    # Extract page-level properties (lines before any bullet)
    i = 0
    while i < len(lines):
        line = lines[i]
        if line.strip() == "":
            i += 1
            continue
        m = _PROPERTY_RE.match(line)
        if m and not line.startswith(" ") and not line.startswith("-"):
            page_props[m.group(1)] = m.group(2).strip()
            i += 1
        else:
            break
    block_lines = lines[i:]

    blocks = _build_tree(block_lines)
    return page_props, blocks


def _build_tree(lines: list[str]) -> list[Block]:
    """Build block tree from lines using a stack-based algorithm."""
    blocks: list[Block] = []
    # stack: list of (indent, block)
    stack: list[tuple[int, Block]] = []
    current: Block | None = None
    in_logbook = False
    in_begin_block = False
    begin_block_content: list[str] = []
    begin_block_strip: int = 0  # number of leading chars to strip from inner lines

    i = 0
    while i < len(lines):
        line = lines[i]

        # Skip LOGBOOK sections
        if ":LOGBOOK:" in line:
            # If LOGBOOK starts on a bullet line, create the block first
            m = _BULLET_RE.match(line)
            if m:
                indent = _calc_indent(m.group(1))
                # Strip :LOGBOOK: from content
                content = m.group(2).replace(":LOGBOOK:", "").strip()
                current = Block(content=content, indent=indent)
                _attach(blocks, stack, current)
            in_logbook = True
            i += 1
            continue
        if in_logbook:
            if ":END:" in line:
                in_logbook = False
            i += 1
            continue

        # Handle #+BEGIN_* ... #+END_* blocks
        if in_begin_block:
            if re.match(r"\s*#\+END_", line, re.IGNORECASE):
                begin_block_content.append(line.strip())
                if current is not None:
                    current.content += "\n" + "\n".join(begin_block_content)
                begin_block_content = []
                in_begin_block = False
            else:
                # Strip outliner indentation from inner lines
                stripped = line[begin_block_strip:] if len(line) >= begin_block_strip else line.lstrip()
                begin_block_content.append(stripped)
            i += 1
            continue

        if re.search(r"#\+BEGIN_", line, re.IGNORECASE):
            # Start of a begin block
            # The #+BEGIN_ might be part of a bullet line or a continuation
            m = _BULLET_RE.match(line)
            if m:
                indent = _calc_indent(m.group(1))
                content = m.group(2)
                current = Block(content=content, indent=indent)
                _attach(blocks, stack, current)
                # Inner lines are indented to content column: indent*2 + 2
                begin_block_strip = len(m.group(1)) + 2
            elif current is not None:
                current.content += "\n" + line.strip()
                begin_block_strip = len(line) - len(line.lstrip())
            in_begin_block = True
            begin_block_content = []
            i += 1
            continue

        m = _BULLET_RE.match(line)
        if m:
            indent = _calc_indent(m.group(1))
            content = m.group(2)
            current = Block(content=content, indent=indent)
            _attach(blocks, stack, current)
        elif current is not None:
            # Continuation line: append to current block
            current.content += "\n" + line.strip()
        i += 1

    # Post-process: extract block properties
    for block in _iter_all(blocks):
        _extract_properties(block)

    return blocks


def _attach(roots: list[Block], stack: list[tuple[int, Block]], block: Block) -> None:
    """Attach block to the correct parent using the stack."""
    # Pop stack entries with indent >= current
    while stack and stack[-1][0] >= block.indent:
        stack.pop()

    if stack:
        stack[-1][1].children.append(block)
    else:
        roots.append(block)

    stack.append((block.indent, block))


def _extract_properties(block: Block) -> None:
    """Extract `key:: value` properties from block content."""
    lines = block.content.split("\n")
    non_prop_lines: list[str] = []
    for line in lines:
        m = _PROPERTY_RE.match(line.strip())
        if m:
            key, val = m.group(1), m.group(2).strip()
            block.properties[key] = val
            if key == "id":
                block.block_id = val
        else:
            non_prop_lines.append(line)

    remaining = "\n".join(non_prop_lines).strip()
    if not remaining and block.properties:
        block.is_property_block = True
    block.content = remaining if remaining else block.content.split("\n")[0] if not block.properties else ""


def _iter_all(blocks: list[Block]):
    """Iterate all blocks recursively."""
    for b in blocks:
        yield b
        yield from _iter_all(b.children)
