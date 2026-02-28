## Why

Logseq 的大纲结构转换为 Markdown 时，当前方案将叶节点块渲染为 bullet list (`- text`)，父节点渲染为段落。这导致输出混杂了段落和列表两种格式，不适合生成纯文章/博客风格的 Markdown。需要统一为段落输出，去掉所有列表格式。

## What Changes

- **BREAKING**: 叶节点块不再输出为 `- text` 列表项，改为输出为段落
- transformer 中移除 `bullet` kind，所有块统一输出为 `paragraph`
- renderer 中移除 bullet 渲染逻辑
- 嵌套层级不再通过缩进列表表达，改用段落间空行分隔

## Capabilities

### New Capabilities

- `paragraph-only-output`: 所有 Logseq 大纲块统一转换为段落格式输出，不产生任何列表标记

### Modified Capabilities

(none - no existing specs)

## Impact

- `src/logseq_to_markdown/transformer.py`: 移除 bullet kind 的生成逻辑，叶节点改为 paragraph
- `src/logseq_to_markdown/renderer.py`: 移除 bullet 渲染分支
- 所有转换输出格式发生变化 (breaking change)
- task 关键词 (`TODO/DONE` 等) 处理需重新考虑: 当前以 bullet 形式输出 `- [ ] text`，去掉列表后需调整为段落内的 checkbox 或纯文本
