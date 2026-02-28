## ADDED Requirements

### Requirement: Leaf blocks render as paragraphs
The transformer SHALL output all leaf blocks (blocks without children) as `paragraph` kind nodes, not `bullet` kind nodes. Each leaf block SHALL be followed by a `blank` node.

#### Scenario: Single leaf block under a heading
- **WHEN** a heading block has one leaf child with text "Hello world"
- **THEN** the output contains a paragraph node with text "Hello world" followed by a blank node, with no bullet nodes

#### Scenario: Multiple sibling leaf blocks
- **WHEN** a parent block has three leaf children
- **THEN** each child produces a paragraph + blank pair, with no bullet nodes in the output

### Requirement: No bullet kind in output
The transformer SHALL NOT produce any `MarkdownNode` with `kind="bullet"`. The valid output kinds are: `heading`, `paragraph`, `code`, `quote`, `blank`.

#### Scenario: Entire document conversion
- **WHEN** any Logseq document is transformed
- **THEN** the resulting node list contains zero nodes with kind "bullet"

### Requirement: Renderer has no bullet branch
The renderer SHALL NOT contain rendering logic for bullet nodes. Only `heading`, `paragraph`, `code`, `quote`, and `blank` kinds are rendered.

#### Scenario: Renderer processes all node kinds
- **WHEN** a list of MarkdownNodes is rendered
- **THEN** no output line starts with `{indent}- ` bullet list format

### Requirement: Task keywords in paragraphs
When `--keep-tasks` is enabled, task keywords (TODO/DOING/LATER/NOW/DONE/CANCELED) SHALL be converted to checkbox text (`[ ] text` or `[x] text`) and output as paragraph nodes.

#### Scenario: Active task as paragraph
- **WHEN** a leaf block contains "TODO Buy groceries" and keep_tasks is True
- **THEN** the output is a paragraph node with text "[ ] Buy groceries", not a bullet node

#### Scenario: Completed task as paragraph
- **WHEN** a leaf block contains "DONE Fix bug" and keep_tasks is True
- **THEN** the output is a paragraph node with text "[x] Fix bug", not a bullet node

#### Scenario: Task keyword stripped without keep-tasks
- **WHEN** a leaf block contains "TODO Buy groceries" and keep_tasks is False
- **THEN** the output is a paragraph node with text "Buy groceries"
