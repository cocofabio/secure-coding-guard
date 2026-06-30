# 访问控制 / 越权

在代码读取、修改、删除、列表、导出或管理资源时使用。

安全默认：

- 区分认证和授权；登录不等于能访问这个对象。
- 查询默认按当前主体、租户、组织或角色 scope。
- 资源访问默认 deny-by-default。
- 避免只按未 scoped 的 `id` 直接访问对象。
- 管理员和 owner 操作必须有功能级授权。

红 gate：

- 路由含 `/:id` 或 `<id>`，但查询没有 owner/tenant/role scope。
- 只检查 `isAuthenticated` 就访问别人的对象。
- 请求体可设置 `ownerId`、`userId`、`role`、`isAdmin` 或 tenant。
- 后台接口没有显式角色或能力检查。

残差：

- 工具能抓“缺结构”，但无法自动推断每个业务对象的正确授权策略。
