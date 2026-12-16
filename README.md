# ws-effect-to-code

把 TCGToolWS 卡牌 JSON / 中文卡牌效果文本转换为 CyberWS `CardData.txt` 效果代码的 Skill 与 MCP server。

## 用途

- 读取 TCGToolWS `data/card-data/*.json`（例如 `mde-se45.json`）
- 将卡头字段、触发图标、JSON 效果文本映射为 CyberWS 的 `Character:` / `Event:` / `Climax:` 代码块
- 提供卡牌效果 DSL 指南、转换模板和校验脚本
- 通过 MCP stdio server 向 AI 客户端提供预处理、查询和校验工具

> 效果文本是自然语言，转换由 AI 按指南完成；脚本负责确定性的字段归一化、宏提示和语法校验。

## 仓库内容

```text
SKILL.md                    # 给 AI 使用的 Skill 入口
mcp_server.py               # MCP stdio server
references/effect-dsl.md    # CyberWS 效果 DSL 完整指南
references/tcgtoolws-json.md# TCGToolWS JSON 映射参考
scripts/prepare_tcgtoolws.py# JSON 归一化/转换工作表
scripts/validate_carddata.py# CardData.txt 语法校验
assets/                     # 转换样例
.mcp.json                   # MCP 客户端配置示例
```

## 作为 Skill 使用

将本仓库放到 Qoder 的 Skill 目录（例如 `.qoder/skills/ws-effect-to-code` 或 `.agents/skills/ws-effect-to-code`），然后调用：

```text
/ws-effect-to-code
```

## 作为 MCP Server 使用

仓库根目录自带 `.mcp.json`，也可以手动运行：

```bash
python3 mcp_server.py
```

提供的工具：

- `prepare_tcgtoolws`：读取 TCGToolWS JSON，输出转换工作表
- `get_card_worksheet`：查看单张卡的工作表
- `validate_carddata`：校验 CardData.txt
- `validate_carddata_snippet`：校验一段 CardData 文本
- `lookup_syntax` / `list_guide_sections` / `get_guide_section`：查询 DSL 指南
- `get_mapping`：读取 TCGToolWS 映射参考

## 其他 Agent 使用方式

本仓库不是 Qoder 专有格式：`SKILL.md` 是标准 Markdown + frontmatter，`mcp_server.py` 是标准 MCP stdio server，脚本只依赖 Python 标准库。

### 支持 Agent Skills 的客户端

将仓库复制或克隆到该客户端的 Skill 目录，例如 Claude Code 的：

```text
.claude/skills/ws-effect-to-code/
```

加载 `SKILL.md` 即可。`/ws-effect-to-code`、`/skills reload` 是 Qoder 的调用方式，其他客户端以各自的 Skill 机制为准。

### 其他 MCP 客户端

`.mcp.json` 使用了 `${workspaceFolder}`，部分 MCP 客户端不会展开这个变量；请改成绝对路径：

```json
{
  "mcpServers": {
    "ws-effect-to-code": {
      "command": "python3",
      "args": ["/absolute/path/to/ws-effect-to-code/mcp_server.py"]
    }
  }
}
```

`initialize` 支持 2024-11-05 到 2026-07-28 的协议协商；传输为 stdio JSON-RPC 2.0（换行 JSON，兼容 `Content-Length` 帧）。

### 普通 LLM / 无 Skill 机制的 Agent

直接把以下文件作为上下文提供：

- `SKILL.md`
- `references/effect-dsl.md`
- `references/tcgtoolws-json.md`

需要预处理或校验时，再调用 `scripts/` 中的脚本。

### 注意

- MCP 工具只做字段归一化、查询和校验，不会自动把自然语言效果翻译成 DSL；效果翻译仍需 LLM 或人工按指南完成。
- 仓库只带 `mde-se45` 的 6 张样例；完整的 TCGToolWS JSON 需本地提供。
- 已随附引擎宏库 `assets/CommonEffects.txt`（239 个 `Define:`），校验可直接用 `--common-effects assets/CommonEffects.txt`；速查见 `references/common-effects-index.md`。
- 需要 Python 3.10+（脚本只用标准库）。

## 脚本

```bash
python3 scripts/prepare_tcgtoolws.py path/to/mde-se45.json --out worksheet.json
python3 scripts/validate_carddata.py path/to/CardData.txt \
  --common-effects assets/CommonEffects.txt
```

## 数据来源

- [TCGToolWS](https://github.com/U-CLIMAX/TCGToolWS)
- CyberWS 综合规则、官方卡组构筑规则、Documentation 表格与 `CommonEffects(汉化).txt`

## License

[MIT](LICENSE)
