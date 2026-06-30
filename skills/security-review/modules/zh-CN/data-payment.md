# 密钥、加密、PII、支付

在代码处理 API key、加密、token、个人数据、支付、价格、发票、订阅或账本时使用。

安全默认：

- 密钥来自环境变量或 secret manager，绝不进源码。
- 密钥绝不进前端 bundle 或日志。
- 加密用成熟库和 AEAD 模式，不自研 crypto。
- PII 字段最小化；敏感数据静态加密；日志脱敏。
- 支付使用 provider SDK 处理 payment intent、幂等、金额和对账。
- 不信客户端传来的价格、角色、owner、折扣或支付状态。

不可 override 的 BLOCK：

- 源码中出现已验证密钥。
- 未服务端查询就接受客户端控制的金额或角色。

残差：

- 业务不变量和对账正确性需要产品/领域复核。provider 默认和红 gate 必须保留。
