# Secure Coding Guard

**Newer, larger models did not produce safer code.**

Secure Coding Guard 是一个面向 Claude Code 和 Codex 的双语安全编码插件。它的出发点很朴素：AI 写代码越来越快，但更大、更新的模型并不自然等于更安全的代码；vibe coding 需要一套默认安静、危险处变硬、出货口能拦住的安全护栏。

这个项目不想把每次编辑都变成安全审计。它要做的是：安全默认尽量无感，高置信问题精确阻断，高风险边界留下可审计证据。

## 做什么

- 当任务碰到登录、权限、数据库、上传、支付、个人数据、后台接口、SSRF、密钥、加密、CORS、新依赖时，自动路由到安全 review 工作流。
- 在危险写入和安装依赖前跑确定性的高精度检查。
- 区分 gate 和默认值：override 只能放行单条发现，不能关闭安全默认，也不能阉割核心规则。
- 同仓提供英文和中文 reference、模块和项目探针。
- 一个仓库同时包含 Claude Code plugin adapter 和 Codex plugin adapter。

## 目录

```text
secure-coding-guard/
├── .claude-plugin/             # Claude 插件 manifest 和 marketplace
├── .codex-plugin/              # Codex 插件 manifest
├── .agents/plugins/            # Codex marketplace
├── skills/security-review/     # 双语 security-review skill
├── hooks/                      # 确定性 hook 脚本与配置
├── scripts/depcheck/           # registry 存在性 / slopsquatting CLI
├── references/                 # 中英文 baseline 和 enforcement spec
├── rulesets/                   # 核心 gate 规则说明和 checksum
├── templates/                  # CLAUDE.md、AGENTS.md、契约、风险接受模板
└── tests/                      # 标准库测试和样例
```

## Claude Code

```text
/plugin marketplace add <this-repo-url>
/plugin install secure-coding-guard@secure-coding-guard
```

本地开发：

```bash
claude --plugin-dir .
```

可选项目探针：

```bash
cp templates/CLAUDE.md.snippet CLAUDE.md
```

Claude adapter 使用 `.claude-plugin/plugin.json`、`.claude-plugin/marketplace.json`、`skills/security-review/SKILL.md` 和 `hooks/hooks.json`。

## Codex

Codex 使用 `.codex-plugin/plugin.json` 加载插件 metadata 和 skill。本地 marketplace 可这样添加：

```bash
codex plugin marketplace add <this-repo-url>
```

可选项目探针：

```bash
cp templates/AGENTS.md.snippet AGENTS.md
```

Codex hook 采用显式安装：把 `templates/codex-hooks.json` 复制到目标项目的 `.codex/hooks.json`，并把 `__PLUGIN_ROOT__` 替换为本插件目录。这样不会在未 opt-in 的项目里隐式运行 hook。

## 快速检查

```bash
python3 scripts/validate_repo.py
python3 -m unittest discover -s tests
python3 hooks/pre-write-scan.py tests/fixtures/vulnerable.py
python3 scripts/depcheck/depcheck.py --ecosystem pypi requests
```

## 安全模型

| 层级 | 场景 | 行为 |
| --- | --- | --- |
| 不触发 | UI、文档、测试、无害重构 | 安静 |
| 安静默认 | 普通 CRUD / 校验 | 默认生成安全模式 |
| 引导检查 | 登录、权限、上传、PII、SSRF、新依赖 | 加载对应模块并跑 diff 检查 |
| 红 gate | 支付、后台权限、敏感 PII、手写认证/session | 要求安全契约，保留安全默认，留下证据 |

硬阻断只给少数高置信问题：已验证密钥、不存在或疑似抢注包、高置信危险原语。低置信问题只 WARN，避免安全工具变成噪声。

## 核心原则

- **Gate 和评分分离**：只有高精度发现才 BLOCK。
- **Override 只放一道闸**：永远不能关闭安全默认。
- **配置不可自我阉割**：项目内 ignore 不能关闭核心规则集。
- **L2a 下沉为 L1b**：`md5` 密码、`alg:none`、`csrf_exempt`、裸 HTML sink 等危险原语进入确定性 gate。
- **L3 保持诚实**：业务逻辑、对象级授权、支付不变量、细微 session 语义只能收窄和亮红，不能假装 prompt 已经解决。

## 状态

这是一个早期公开插件骨架。它适合作为安全工作流和确定性 tripwire，不替代威胁建模、安全 review、SAST/DAST 或渗透测试。
