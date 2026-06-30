# 上传、路径、SSRF、Webhook

在代码接收文件、路径、URL、webhook、导入导出或服务端抓取时使用。

安全默认：

- 校验文件内容，不只信扩展名或客户端 MIME。
- 生成存储名，不信原始文件名。
- 上传文件放在不可执行 webroot 外或对象存储。
- 强制大小限制和类型白名单。
- safe join 路径，并验证 realpath 仍在允许目录内。
- 服务端抓取必须目的地白名单，或在 DNS 解析后阻断 private、loopback、link-local、metadata IP。
- 跟随重定向前重新校验目的地。

红 gate：

- `requests.get(user_url)`、`fetch(userUrl)` 或 webhook callback 直接来自请求输入且没有目的地策略。
- 用户输入参与 path join 但没有 realpath 前缀校验。
- 上传文件存进公开可执行目录。
