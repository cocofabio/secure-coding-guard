# 注入与 XSS

在代码构造 SQL/NoSQL、shell、模板、HTML、URL 或客户端渲染 sink 时使用。

安全默认：

- 数据库查询一律参数化。
- 尽量不用 shell；必须用时使用参数数组和白名单。
- 保持框架自动转义开启。
- 用户链接拒绝 `javascript:` 等危险 scheme。
- 富文本使用 DOMPurify 或等价 sanitizer。

BLOCK 原语：

- 不可信输入拼 SQL。
- `shell=True`、`os.system`、`exec` 带变量。
- `eval`、`exec`、不安全反序列化。
- `dangerouslySetInnerHTML`、`innerHTML`、`v-html` 未配 sanitizer。

残差：

- 上下文编码和间接 sink 的存储型 XSS 仍可能残留。渲染默认必须保守。
