from __future__ import annotations

from logseq_to_markdown.transformer import MarkdownNode


def render(nodes: list[MarkdownNode]) -> str:
    """Render MarkdownNodes to a markdown string."""
    lines: list[str] = []

    for i, node in enumerate(nodes):
        if node.kind == "heading":
            prefix = "#" * node.level
            lines.append(f"{prefix} {node.text}")
        elif node.kind == "paragraph":
            lines.append(node.text)
        elif node.kind == "code":
            lines.append(node.text)
        elif node.kind == "quote":
            lines.append(node.text)
        elif node.kind == "blank":
            lines.append("")

    # Collapse 3+ consecutive blank lines into 2
    result: list[str] = []
    blank_count = 0
    for line in lines:
        if line == "":
            blank_count += 1
            if blank_count <= 2:
                result.append(line)
        else:
            blank_count = 0
            result.append(line)

    # Trim trailing blank lines, ensure single trailing newline
    while result and result[-1] == "":
        result.pop()

    return "\n".join(result) + "\n" if result else ""
