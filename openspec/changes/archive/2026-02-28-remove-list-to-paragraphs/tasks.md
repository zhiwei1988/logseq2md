## 1. Transformer

- [x] 1.1 将 `_transform_block` 中叶节点分支从输出 `bullet` 改为输出 `paragraph` + `blank`
- [x] 1.2 更新 `MarkdownNode` 的 kind 注释，移除 `bullet`

## 2. Renderer

- [x] 2.1 删除 `render()` 中 `elif node.kind == "bullet"` 分支
