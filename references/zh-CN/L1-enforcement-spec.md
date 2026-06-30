# L1 强制执行规格

本文定义 Secure Coding Guard 如何 BLOCK、WARN、接受风险，以及如何保护 gate 配置自身。

## 原则

1. Agent loop 内的协作墙有价值，但真正的非协作墙应在 pre-commit、CI、deploy 或 release。
2. BLOCK 必须高精度。噪声检查降为 WARN，避免墙被用户关闭。
3. Gate 配置不可自我阉割。项目本地配置只能添加上下文和接受记录，不能关闭核心 BLOCK 规则。
4. Override 只释放单条 gate，永远不能关闭安全默认或能力收窄。

## 摩擦矩阵

| 层 | 位置 | 行为 |
| --- | --- | --- |
| T0 探针 | prompt / 项目指导 | 廉价风险分类 |
| T1 loop 内 | 声称完成前 | 快速 diff 检查和安全默认 |
| T2 pre-commit | git commit | 非协作 staged 检查 |
| T3 CI/deploy | PR、merge、release | 全仓和重型检查 |

T1 只跑快检查：依赖安装前存在性、密钥、危险原语、小 diff 模式检查。完整 Semgrep、CodeQL、大扫描放到 T2/T3。

## BLOCK 发现

不可 override：

- 源码或前端 bundle 中的已验证密钥。
- 官方 registry 中不存在的包。
- 来源弱且高度疑似 slopsquatting 的包名。

只能通过风险接受放行：

- 密码使用 MD5/SHA1/SHA256。
- JWT `alg:none`、关闭校验或只 decode。
- SQL/shell 注入原语。
- 不安全反序列化或对不可信输入 `eval`/`exec`。
- 未显式 sanitizer 的 raw HTML sink。
- wildcard CORS + credentials。
- 生产 debug。
- 高风险资源明显缺对象级授权。

## WARN 发现

- 中低置信静态发现。
- 没有修复版本的 HIGH 漏洞。
- 存在但信任信号弱的新包或低信誉包。
- 安全响应头 / CSP 等上下文相关改进。

## 风险接受

Suppression 和 override 是同一个原语：显式接受一个已知风险。至少记录：

```yaml
rule_id: ""
fingerprint: ""
file_or_component: ""
risk_level: ""
reason: ""
accepted_by: ""
accepted_at: ""
expires_at: ""
scope: ""
default_controls_preserved: true
```

规则：

- 接受记录绑定具体 finding fingerprint。
- 默认有过期时间。
- 不产生全局静音。
- 同类新发现仍会触发。
- BLOCK override 不关闭安全默认、provider-backed 流程、scoped 查询、加密、最小化或能力收窄。

## 配置完整性

- 核心 BLOCK 规则随 plugin 发布并版本化。
- 项目内 `.semgrepignore`、`.gitleaksignore`、hook config、CI config 不能删除核心 BLOCK 规则。
- 项目配置只能添加本地 allowlist 或风险接受记录。
- T3 从受信源读取核心规则，不从未受信 PR 分支读取。
- 修改 gate config、ignore 文件或风险接受文件本身属于敏感变更，应触发 review。

## 依赖策略

- 运行 install script 前先查官方 registry。
- 不存在包和疑似抢注包 BLOCK。
- 只有 HIGH/CRITICAL 且有修复版本时 BLOCK。
- 无修复高危降为显著 WARN，避免构建死在没有出路的地方。
