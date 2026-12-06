# E14 证据索引

本目录保存汇总结果、请求、日志扫描和镜像标识；完整原始运行目录保留在服务器：

- `work/e14-compose-sample-01/`：教师固定样例五阶段。
- `work/e14-compose-real-01/`：B09 真实单源项目五阶段。
- `work/e14-compose-timeout-01/`：受控 DRAFT 超时。
- `work/e14-compose-recovery-01/`：新目录恢复并成功。
- `work/e14-compose-down.log`：只关闭本次 Compose 项目的记录。
- `ci-run.txt`：远端 GitHub Actions 两个作业成功运行。

`e14-image-id.txt` 固定本次镜像 ID。真实项目请求位于 `request-real-b09.json`；它使用服务器 `/course/...` 绝对路径，复现时必须从仓库根目录执行。
