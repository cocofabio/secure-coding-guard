# 依赖与 Slopsquatting

在安装包、修改 import、包清单、lockfile 或 Docker build 步骤时使用。

安全默认：

- 安装前先查官方 registry 是否真实存在。
- 不存在包和疑似抢注变体直接 BLOCK。
- 优先成熟、有维护史的包。
- 使用 lockfile 锁版本。
- 只有 HIGH/CRITICAL 且有修复版本时 BLOCK；无修复路径时显著 WARN。

不可 override 的 BLOCK：

- 包不在官方 registry。
- 名称接近知名包且来源弱。

使用 `scripts/depcheck/depcheck.py` 或 `hooks/pre-install-depcheck.py` 做确定性存在性检查。
