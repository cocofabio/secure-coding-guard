# Secure Coding Guard 落地计划与结构评审

## 结论

采用 **一个 public repo**：`secure-coding-guard`。同仓维护 Claude Code adapter、Codex adapter、双语 skill、确定性 hook、依赖校验 CLI、规则说明和模板。

不拆成 Claude/Codex/en/zh 多仓。安全规则、脚本和风险接受 schema 是核心资产，多仓会导致漂移。只有当某个平台 marketplace 明确要求独占 repo 时，再从此源仓切发布镜像。

## 完整性

- Claude Code：`.claude-plugin/plugin.json`、`.claude-plugin/marketplace.json`、`hooks/hooks.json`、`skills/security-review/`。
- Codex：`.codex-plugin/plugin.json`、`.agents/plugins/marketplace.json`、`templates/codex-hooks.json`、`skills/security-review/`。
- 双语：README、references、modules 均有英文和中文版本。
- 安全机制：L1a/L1b/L2b/L3a/L3b 分层、风险接受模板、配置不可阉割规则、contract 模板。
- 可执行性：写入扫描、安装前 depcheck、Stop contract gate、自检脚本、单元测试。

## 整洁度

- `skills/` 只放 agent 需要加载的工作流和模块。
- `references/` 放规格和基准，不塞进 `SKILL.md`。
- `hooks/` 放生命周期脚本，`scripts/depcheck/` 放可独立使用的 CLI。
- `templates/` 放用户项目可复制的探针和证据产物。
- `rulesets/` 放规则集声明，避免规则散落在 README。

## 效率

- 默认不触发：UI、文档、测试、无害重构保持安静。
- 低中风险只用安全默认和 diff 快扫。
- 高风险才加载对应模块，不一次性加载所有安全知识。
- 依赖存在性检查发生在 install 前，避免 install script 已执行后才发现问题。
- 重检查留给 T2/T3，不把 CodeQL/全仓扫描塞进 agent loop。

## 安全

- BLOCK 只给高置信发现：密钥、不存在包、危险原语、明显注入/XSS/配置错误。
- WARN 承载低置信和无修复路径问题，避免误报拆墙。
- Override 只放行单条 gate，不关闭安全默认。
- 项目配置只能 additive，不能关闭核心 BLOCK 规则。
- L3 语义残差保持诚实：对象级授权、支付不变量、竞态、细微 session 逻辑必须红 gate 或人工复核。

## 发布路径

1. 本地校验：
   - `python3 scripts/validate_repo.py`
   - `python3 -m unittest discover -s tests`
   - Codex plugin validator
2. 初始化 git，提交 `Initial secure coding guard plugin`。
3. 创建 GitHub public repo：`cocofabio/secure-coding-guard`。
4. 推送 `main`。
5. 在 GitHub repo description 使用：

   > Newer, larger models did not produce safer code. A bilingual Claude Code + Codex guardrail for safer AI-assisted coding.

## 后续增强

- 增加 release automation，为 `rulesets/checksums.json` 生成真实 checksum。
- 增加更多语言的 dangerous primitive API map。
- 增加 Semgrep/gitleaks/pre-commit 集成模板。
- 增加 GitHub Actions CI，跑 repo validation 和 tests。
- 增加更多真实项目 fixture，测试误报率和去抖动策略。
