# E14 集成与候选发布（B09）

| 项目 | 内容 |
| --- | --- |
| 小组 / 角色 | B09 / B1 |
| 姓名 / 学号 | 李秉轩 / 241250052 |
| 验证分支 | `student/241250052/e13-e14` |
| 已合并 PR | https://github.com/Lee-bx-06/devops-2026/pull/71 |
| 组内 B2 PR | https://github.com/Lee-bx-06/devops-2026/pull/66 |
| 最终主线提交 | `f09958ffcfe5adf5c52b819eb037e4c18eb69a71` |
| 最终主线 CI | https://github.com/Lee-bx-06/devops-2026/actions/runs/47646660983 |
| B09 项目 target | `1829fa2593ab209f53beecc0f781f1b5e0ab5a9f` |
| 镜像 | `course-e11e12:241250052` |
| 镜像 ID/digest | `sha256:5857e154e47fcc619412e36e15161ed589f040bbc838f5c3c50ba5b6850c1b99` |
| Compose 项目 | `e14-241250052` |
| 状态 | **候选待发布** |

## 五阶段结果

| 场景 | job_id | trace_id | 结果 | 产物 |
| --- | --- | --- | --- | --- |
| 教师固定样例 | `job-74bf057180bc4a718c1f09d2a165c636` | `trace-49d50e89b3f54691a0686b9771bf33cb` | DRAFT→BuildChecker→EChecker→MDFixer→复验全部成功 | 162 个哈希校验通过 |
| B09 真实项目 | `job-4ba9e25ed9ba42449ff70c5a4c16e115` | `trace-f535a3f025904d1f94b665d80f932ab5` | 五阶段全部成功；单源 profile 适配 | 133 个哈希校验通过 |
| 受控超时 | `job-aa08eb01153e48d689da1df43675c8d5` | `trace-7bd54deaab93427d9c3d64a5b28970d0` | DRAFT HTTP 422，`TIMEOUT`；外层失败 | 无残留构建客户端或容器 |
| 超时后恢复 | `job-1fa723ecc0ab422783f02eb3f747e743` | `trace-53024822ded34089a8087c800323bd1e` | 使用全新输出目录重试成功 | 133 个哈希校验通过 |

固定样例、真实项目和恢复运行的五个阶段均共享各自同一 `job_id/trace_id`。`repair` 验证接受补丁，`recheck.data.remaining_missing=0`。四个服务日志分别包含对应角色、job、trace、状态和耗时；日志 Secret 扫描退出 0。

## Compose 与修复

四个容器使用同一固定镜像，分别运行 BuildChecker、EChecker、DRAFT、MDFixer；只有 DRAFT 挂载 Docker socket，端口仅监听 `127.0.0.1:18081-18084`。初次启动发现课程包服务启动路径没有包含 `labs/e11e12`，导致真实适配器导入失败；已修正。原编排还把项目硬编码为双源，已增加 `E3_SINGLE_SOURCE_052` 支持，使 B09 真实单源项目可以通过四容器五阶段。

运行结束后只关闭 `e14-241250052`，确认无该 Compose 项目容器残留；服务器上其他组已有容器未操作。

## 发布核对

- [x] B09 固定样例与真实项目分别运行，结果明确区分。
- [x] 五阶段、产物 SHA、失败超时和恢复证据齐全。
- [x] Compose、四角色健康检查、角色日志、trace 与 Secret 扫描齐全。
- [ ] A/B 两轨道的已合并完整 SHA、A09 真实项目复现和教师发放的三个未知项目。A09 复测与 H1–H3 已由 B3 241250068 完成（`e13/evidence/a09-receipt-241250068.json`、`e13/evidence/h-projects-241250068.json`），待 B3 分支合并后在本行补最终合并 SHA。
- [x] 目标提交上的远端 CI 绿色记录。
- [ ] `v0.9-rc` 标签和 Release 权限及最终验收判定（由 241250068 在合并提交上创建并推送标签后勾选）。

## 已知问题与回退

当前阻断已从 E13 双向验收/隐藏测试转为"分支待合并 + 标签待创建"：A09 回执与教师发放的 H1–H3 已由 B3 241250068 完成，E13 门禁改为通过（待合并复核）。E14 五阶段、故障恢复与远端 CI 均已成功。已知兼容范围是双 C 源、`E3_SINGLE_SOURCE_052` 和 B2 的 `E3_SINGLE_SOURCE`；其他 Makefile 结构应返回不支持。回退时只执行 `docker compose -f labs/e13e14/compose.yaml -p e14-241250052 down`，保留 `work/` 证据；不要删除共享镜像或其他组容器。

复现入口：

```bash
export E14_ROOT="$PWD" E14_IMAGE=course-e11e12:241250052
docker compose -f labs/e13e14/compose.yaml -p e14-241250052 up -d
python3 labs/e13e14/orchestrate.py \
  --request data/e3-real-241250052/e12.json \
  --out work/e14-compose-real-01
docker compose -f labs/e13e14/compose.yaml -p e14-241250052 down
```

最终决定：**候选待发布，不创建 `v0.9-rc`**。待 A09 材料和教师隐藏测试到位后，在最终合并 SHA 上重跑本表并完成 Release。
