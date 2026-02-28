## Context

当前 transformer 将 Logseq 大纲块按"有子块→paragraph，无子块→bullet"的规则分类。renderer 对 bullet 节点输出 `{indent}- {text}`。需要将所有块统一输出为段落，消除列表格式。

## Goals / Non-Goals

**Goals:**
- 所有块 (含叶节点) 统一输出为 paragraph kind
- 移除 bullet kind 及其渲染逻辑
- 叶节点之间用空行分隔 (与 paragraph 一致)

**Non-Goals:**
- 不改变 heading / code / quote 的处理逻辑
- 不改变 parser 的解析逻辑
- 不改变 `--keep-tasks` 功能语义 (checkbox 文本保留，只是不再以列表项形式输出)

## Decisions

### D1: 叶节点统一为 paragraph + blank

当前叶节点输出为 `bullet` 且不追加 `blank`。改为: 叶节点与父节点一样输出 `paragraph` + `blank`。

理由: 与父节点处理完全一致，消除分支差异。所有非特殊块 (heading/code/quote) 走同一条路径。

### D2: 移除 MarkdownNode.level 对 bullet 的含义

`level` 字段当前用于 heading level 和 bullet nesting depth。移除 bullet 后，`level` 仅用于 heading。无需改数据结构，只是 bullet 分支不再使用。

### D3: task 关键词保持现有行为

`_handle_task_keywords` 返回 `[ ] text` 或 `[x] text` (keep_tasks=True) 或纯文本 (keep_tasks=False)。这些文本直接作为 paragraph 内容输出，无需额外修改。

### D4: renderer 移除 bullet 分支

renderer 中删除 `elif node.kind == "bullet"` 分支。MarkdownNode 的 kind 注释更新为 `heading / paragraph / code / quote / blank`。

## Risks / Trade-offs

**[叶节点间空行增多]** → 每个叶节点后都追加 blank，输出可能比之前多空行。但 renderer 已有连续空行压缩逻辑 (3+ → 2)，可控。

**[Breaking change]** → 所有输出格式改变。无迁移需求，直接覆盖即可。
