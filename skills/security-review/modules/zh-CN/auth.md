# 认证、会话、JWT、CSRF

在代码处理登录、注册、重置密码、session、cookie、JWT、OAuth、CSRF 或凭证时使用。

安全默认：

- 密码用 Argon2id 或 bcrypt 成熟库保存。
- 密码绝不用 MD5、SHA1、SHA256 直哈。
- JWT 固定算法并校验签名、`exp`、`aud`、`iss`。
- secret/token 比较使用常量时间。
- 使用框架 session 中间件，开启 `HttpOnly`、`Secure`、`SameSite`、max age、空闲超时，登录/提权时轮换。
- cookie 认证的状态变更接口开启 CSRF 防护。

红 gate：

- 手写认证或 session 逻辑。
- `alg:none`、关闭签名校验、只 decode 不 verify。
- 登录/重置密码没有限流。
- cookie 认证的状态变更接口关闭 CSRF。

残差：

- session 生命周期、重置语义、用户名枚举抗性仍有语义部分。优先用框架实现。
