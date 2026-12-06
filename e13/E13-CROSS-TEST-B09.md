# E13 交叉测试与质量门禁（B09）

| 项目 | 内容 |
| --- | --- |
| 小组 / 角色 | B09 / B1 |
| 姓名 / 学号 | 李秉轩 / 241250052 |
| 仓库 | `https://github.com/Lee-bx-06/devops-2026` |
| 验证分支 | `student/241250052/e13-e14` |
| 本组验证起点 | `3c0ddcdee586432284ead06e4a52add33b50c3be` |
| 已合并 PR | https://github.com/Lee-bx-06/devops-2026/pull/71 |
| 组内 B2 PR | https://github.com/Lee-bx-06/devops-2026/pull/66 |
| 最终主线提交 | `f09958ffcfe5adf5c52b819eb037e4c18eb69a71` |
| 最终主线 CI | https://github.com/Lee-bx-06/devops-2026/actions/runs/47646660983 |
| B09 真实项目 base | `dddee0297412d1a7e0c3eadadca6e947b515fabb` |
| B09 真实项目 target | `1829fa2593ab209f53beecc0f781f1b5e0ab5a9f` |
| 项目 profile / 预期输出 | `E3_SINGLE_SOURCE_052` / `12` |
| 镜像 | `course-e11e12:241250052` |
| 镜像 ID | `sha256:5857e154e47fcc619412e36e15161ed589f040bbc838f5c3c50ba5b6850c1b99` |
| 候选 Dockerfile SHA-256 | `7ea2de12731eaace727aa8a4d37789e4cb17cbabe1a9117524afc2579afe2c11` |
| 判定日期 | 2026-12-06 |

## 判定

本组真实项目的 E11-A、E12、故障注入、报告传输完整性、回滚、Secret 扫描和任务隔离均已实测通过。教师发放的三个未知项目（H1 jsmn / H2 inih / H3 tiny-AES-c）已由 B3 241250068 在本组系统上运行，三项均 SUCCEEDED（见 H 行与 `e13/evidence/h-projects-241250068.json`）。完整 E13 门禁仍为 **阻断**：尚缺 A09 配对组的真实项目复现回执，因此不能把本组单侧测试或内部 A/B 角色交接写成 A09 双向验收通过，也不能据此发布 `v0.9-rc`。

## 项目来源与适配

B09 项目由团队已发布的 E3 C0/C1 源文件重建为本地 base/target 提交，修改与测试位于本组仓库；它不是原仓库 C0/C1 的原始提交号。项目适配范围为单源 C/Make，要求 `SOURCES=main.c`、一个显式 `main.o` 规则、`config.h` 和预期程序输出 `12`。超出该范围应明确返回不支持，而不是把结果标成成功。

## 可见测试矩阵

| 用例 | 测试方 | 输入/注入 | 实际结果 | 证据 | 结论 |
| --- | --- | --- | --- | --- | --- |
| C1 正常链路（本组角色交接预检） | B09 | B09 真实项目 target、当次 E11-A 增量报告交给 B 消费 | A 任务 `job-cabbb6fd9355484a8fd438ee186c1fb2` 成功；B 任务 `job-bfc4dc8603cf4576aff722f2c8d32634` 成功；报告 SHA-256 `da30326fe7692040ca1ee9d8a4871d230549da990df1b4f49ba595557eef49251` | `e13/evidence/e13-c1-handoff.log`、`e13-c1-result.json`、`fixed-md.json` | 本组链路通过；A09 双向 C1 待补 |
| C2 错误目标提交 | B09 | 用全零目标 SHA 请求 A 报告交接 | 退出码 1，`A task belongs to another target commit` | `e13-c2-wrong-target.log` | 通过 |
| C3 报告字节被修改 | B09 | 给原报告追加一个换行，仍携带原 SHA | 退出码 1，`ARTIFACT_HASH_MISMATCH` | `e13-c3-sha.txt`、`e13-c3-result.json` | 通过 |
| C4 超时 | B09 | 真实 E11-B 请求设置 `build_timeout=0.01` | 外层 `FAILED/DRAFT_FAILED`；内层 `TIMED_OUT`；无匹配 Docker 客户端或容器残留 | `e13-c4-result.json`、`e13-c4-draft-result.json`、`e13-c4-real-01.console.log` | 通过 |
| C5 错误补丁回滚 | B09 | 能应用但把程序输出加 1 的错误 Patch | `accepted=false`、`rollback=true`、`source_unchanged=true`；失败前后 HEAD 和工作区状态相同 | `validation.json`、`validation-console.log`、`before-*`、`after-*` | 通过 |
| C6 假 Key 与运行证据扫描 | B09 | 隔离日志写入假 `sk-...`，清理后复扫；再扫描工作区、Git 历史、镜像和本轮 E13 证据 | 假值首次退出 1，清理后退出 0；工作区/历史/镜像扫描 1356 个文件未发现；本轮 469 个文本证据 `hits=0` | `result.txt`、`hit-scan.txt`、`clean-scan.txt`、`e13-c6-real-evidence-scan.txt`、`e13e14-secret-scan.txt` | 通过，仅使用假值 |
| C7 失败隔离 | B09 | 先以全零 base 触发失败，再以原真实请求运行 | 失败 `job-fb71621f13134787afec806ce6fd1029`；成功 `job-db7a830891c54b9bbbc1a5198fd489b1`；job/trace 不同；成功任务 127 个产物 URI 与 SHA 校验通过 | `e13-c7-real-isolation-check.txt`、两个结果 JSON | 通过 |
| C8 幂等冲突 | B09 | 相同键与输入重复提交；相同键配不同输入 | 定向契约测试退出 0；相同输入返回同一 job，不同输入抛 `IDEMPOTENCY_CONFLICT` | `e13-c8-contract.log` | 通过（契约测试，非 A09 实测） |
| H 教师发放的三个未知项目 | B09 / B3 241250068 | jsmn / inih / tiny-AES-c 固定上游 + 课程适配副本，`mode=e12` 各跑一次 | 三项均 SUCCEEDED，五阶段 `draft->full-check->incremental-check->repair->recheck`，各 177 产物；C0/C1 完整 SHA、job_id/trace_id 见摘要文件 | `work/e13-H1-jsmn-01/`、`work/e13-H2-inih-01/`、`work/e13-H3-tiny-aes-01/`、`e13/evidence/h-projects-241250068.json` | 无 | 通过（本组执行，教师侧复测另计） |

## 回归

导入 E13/E14 代码并增加报告传输 SHA 校验后，镜像内完整回归 `Ran 12 tests`、`OK`。新增 3 项交接测试也全部通过。E11-A 真实请求 `job-cabbb6fd9355484a8fd438ee186c1fb2` 和 E12 真实请求 `job-d3900117619f47bfac1e537f3fb5df9b` 均成功。B2 合并后回归扩展为 `Ran 23 tests`、`OK`。GitHub Actions `47646660983` 在最终主线提交 `f09958f...` 上的 contracts 与 four-services 两个作业全部成功。

## 门禁结论

- 阻断 Issue 数量：不新增，亦未发现本组测试中的新增阻断缺陷。
- 已提交的缺陷修复：报告传输增加可选 `fixed_report_sha256` 字节校验；E14 四容器补单单源 profile 适配。
- 未解决阻断项：A09 真实项目双向 C1/C5/C7 复现回执；B1 的 `1829fa2…` 项目不在公开仓库，A09 无法反向执行（替代口径见 `e13/E13-B3-241250068.md` §4）。
- 最终判定：**阻断 / 候选待发布**。CI 已通过；需要 A09 和教师材料到位后，在最终合并提交上重跑门禁；当前不得创建或移动 `v0.9-rc`。
