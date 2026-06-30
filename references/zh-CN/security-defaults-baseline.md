# 安全默认基准

本文定义 Secure Coding Guard 的安全默认和诚实残差边界。具体怎么拦、怎么 WARN、怎么 override，以 `L1-enforcement-spec.md` 为准。

## 分层模型

| 层 | 含义 | 产品行为 |
| --- | --- | --- |
| L1a 确定性检测 | 工具能稳定检出 | 自动跑；只在高置信发现上 BLOCK |
| L1b 危险原语 gate | 危险原语可检出且可替换 | 原 L2a 下沉进 L1 enforcement |
| L2b 安全组装默认 | 没有可靠检测器，但有安全实现模式 | 默认生成安全实现，尽量无感 |
| L3a 红 gate 信号 | 粗结构显示语义风险 | 收窄能力并要求安全契约 |
| L3b 语义残差 | 工具和模板无法证明正确 | 标出残差；高风险上线前人工复核 |

L1b 只能证明一个否定：危险原语不在。它不能证明安全行为一定在。没有 `md5` 不等于认证安全；引入 sanitizer 不等于每个 sink 都净化了。

## L1a 确定性危险面

- 源码、前端 bundle、日志里的密钥。
- 不存在或疑似抢注依赖。
- 字符串拼 SQL/NoSQL/shell。
- 不安全反序列化和 `eval`/`exec`。
- 用弱随机生成 token。
- 生产 debug、wildcard CORS + credentials、默认凭证。
- 未净化的 raw HTML sink。

## L1b 危险原语替换

- 密码哈希：MD5/SHA1/SHA256 替换为 Argon2id 或 bcrypt。
- JWT：拒绝 `alg:none`、关闭签名校验、只 decode 不 verify。
- CSRF：拒绝 cookie 认证状态变更接口显式豁免 CSRF。
- HTML sink：拒绝未净化的 raw HTML sink。
- Crypto：拒绝硬编码 IV、ECB、自研 crypto。
- 序列化：pickle/YAML 不安全加载替换为 JSON 或 safe loader。

## L2b 安全默认

- 认证：框架 session、有界生命周期、登录/提权轮换。
- 授权：scoped 数据层和 deny-by-default policy。
- 上传：内容校验、大小限制、随机名、隔离存储。
- SSRF：目的地白名单、解析后阻断内网 IP、重定向重查。
- 输入校验：schema 边界和字段白名单。
- 限流：登录、重置、公开昂贵端点、无界查询。
- 支付：provider SDK、幂等、服务端金额查询。
- PII：字段最小化、必要时静态加密、日志脱敏。

## L3a 红 gate 信号

以下情况触发红 gate：

- 按请求 ID 访问资源，但没有 owner/tenant/role scope。
- 接受客户端传来的 `role`、`isAdmin`、`ownerId`、`price` 或支付状态。
- 手写认证、session cookie、重置密码、加密或支付流程。
- 存敏感 PII 但没有数据分类说明。
- 给 LLM/agent 过宽的写入、网络、文件系统、支付或账户工具。

红 gate 表示：收窄能力、保留安全默认、要求安全契约，并在声称可上线前记录残差风险。

## L3b 语义残差

这些不能靠 prompt 或危险原语检查自动保证：

- 具体哪个用户能访问哪个对象。
- 业务交易是否保持产品不变量。
- 支付、库存、权益、角色变更中的竞态。
- session 生命周期所有边界场景是否正确。
- AI 工具是否应该执行真实世界副作用。

对 vibe coding，负责任的默认是更小能力、provider-backed 流程、保守数据暴露和可见复核 gate。
