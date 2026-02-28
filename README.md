# Logseq to Markdown Converter

Convert a Logseq graph to standard Markdown.

## Install

```bash
pip install .
```

## Usage

```bash
logseq2md GRAPH_DIR OUTPUT_DIR [OPTIONS]
```

Or run as a module:

```bash
python -m logseq_to_markdown GRAPH_DIR OUTPUT_DIR [OPTIONS]
```

### Options

| Flag | Description |
|---|---|
| `--page-links {text,link}` | How to handle `[[page links]]`. `text` removes brackets (default), `link` converts to markdown links |
| `--no-copy-assets` | Do not copy the `assets/` directory |
| `--flatten-namespaces` | Keep namespace pages as flat files instead of converting `A___B` to `A/B.md` |
| `--keep-tasks` | Convert `TODO`/`DONE` keywords to `- [ ]`/`- [x]` checkboxes |
| `--include-journals` | Include `journals/` directory (excluded by default) |
| `--dry-run` | Preview output without writing files |
| `-v, --verbose` | Print detailed progress |

### Examples

Basic conversion:

```bash
logseq2md ~/Logseq/my-graph ./output
```

Full conversion with journals and task checkboxes:

```bash
logseq2md ~/Logseq/my-graph ./output --include-journals --keep-tasks
```

Preview before writing:

```bash
logseq2md ~/Logseq/my-graph ./output --dry-run -v
```

Page links as markdown links:

```bash
logseq2md ~/Logseq/my-graph ./output --page-links link
```

## What It Does

### Syntax Conversion

| Logseq | Output |
|---|---|
| `[[page link]]` | `page link` (or `[page link](path)` with `--page-links link`) |
| `((block-uuid))` | Resolved to referenced block text |
| `{{embed ...}}` | Removed |
| `^^highlight^^` | `<mark>highlight</mark>` |
| `TODO`/`DOING`/`LATER`/`NOW` | Removed (or `- [ ]` with `--keep-tasks`) |
| `DONE`/`CANCELED` | Removed (or `- [x]` with `--keep-tasks`) |
| `SCHEDULED: <date>` | Removed |
| `DEADLINE: <date>` | Removed |
| `[#A]`/`[#B]`/`[#C]` | Removed |
| `#+BEGIN_SRC lang` | `` ```lang `` fenced code block |
| `#+BEGIN_QUOTE` | `>` blockquote |
| `:LOGBOOK:` ... `:END:` | Removed |
| `key:: value` (page level) | YAML front matter |

### Structure Conversion

- **Outliner to prose**: Parent blocks become paragraphs/headings, leaf blocks become bullet items
- **Namespaces**: `Category___SubPage.md` → `Category/SubPage.md` (or flat with `--flatten-namespaces`)
- **Journals**: `2024_01_15.md` → `journals/2024-01-15.md`
- **Assets**: Copied to `OUTPUT_DIR/assets/` with paths corrected

## Requirements

- Python >= 3.10
- No external dependencies
