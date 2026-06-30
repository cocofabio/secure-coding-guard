# 配置与部署

在代码触碰 CORS、debug、错误处理、安全响应头、cookie、网络绑定、部署或环境配置时使用。

安全默认：

- 生产 debug 关闭。
- CORS 使用显式白名单；禁止 wildcard + credentials。
- 通过框架中间件加安全响应头。
- 不使用默认凭证。
- 对用户不暴露堆栈、内部路径、schema 或 secret。
- 服务绑定使用最小暴露面。

BLOCK 原语：

- 生产 `debug=True` 或等价配置。
- CORS wildcard 与 credentials 同时出现。
- 源码中存在默认管理员凭证。

残差：

- CSP 正确性和部署拓扑有上下文依赖。默认保守，并记录必需环境变量。
