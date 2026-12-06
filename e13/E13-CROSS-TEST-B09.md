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
| 已合并 B3 PR | https://github.com/Lee-bx-06/devops-2026/pull/76 |
| 发布前主线提交 | `caf6fb9103df3c39c98f2f1593d77632227a9828` |
| 发布前主线 CI | https://github.com/Lee-bx-06/devops-2026/actions/runs/47654124135 |
| A09 反向复测 PR | https://github.com/Viyangle/devops-2026-a/pull/28 |
| B09 真实项目 base | `dddee0297412d1a7e0c3eadadca6e947b515fabb` |
| B09 真实项目 target | `1829fa2593ab209f53beecc0f781f1b5e0ab5a9f` |
| 项目 profile / 预期输出 | `E3_SINGLE_SOURCE_052` / `12` |
| 镜像 | `course-e11e12:241250052` |
| 镜像 ID | `sha256:5857e154e47fcc619412e36e15161ed589f040bbc838f5c3c50ba5b6850c1b99` |
| 候选 Dockerfile SHA-256 | `7ea2de12731eaace727aa8a4d37789e4cb17cbabe1a9117524afc2579afe2c11` |
| 判定日期 | 2026-12-06 |

## 判定

本组真实项目的 E11-A、E12、故障注入、报告传输完整性、回滚、Secret 扫描和任务隔离均已实测通过。教师发放的三个未知项目（H1 jsmn / H2 inih / H3 tiny-AES-c）已由 B3 241250068 在本组系统上运行，三项均 SUCCEEDED。A/B 双向交换也已闭环：B09 对 A09 项目完成独立复测；A09 对 B09 course 兼容交换项目完成 E11-A、E12 和 C1–C8。依据 2026-11-16 学生发放材料，H1–H3 是教师要求的未知场景实测，不再存在另一项“教师代跑隐藏测试”。E13 门禁判定：**通过**。

## 项目来源与适配

B09 项目由团队已发布的 E3 C0/C1 源文件重建为本地 base/target 提交，修改与测试位于本组仓库；它不是原仓库 C0/C1 的原始提交号。项目适配范围为单源 C/Make，要求 `SOURCES=main.c`、一个显式 `main.o` 规则、`config.h` 和预期程序输出 `12`。超出该范围应明确返回不支持，而不是把结果标成成功。

## 可见测试矩阵

| 用例 | 测试方 | 输入/注入 | 实际结果 | 证据 | 结论 |
| --- | --- | --- | --- | --- | --- |
| C1 正常链路（A09 项目，B09 独立复测） | B09 / B3 241250068 | A09 交换包 `E13-A09-exchange-241250033-r2`（base `0ef512bc…` → target `62770bc4…`） | B 侧消费 A 报告：`job-dae550aa8c6d4d4cb31451c309658fa8` / `trace-6d8d0f67991f4e218bebec4fb6e973f6`，`draft→fixed-md→repair→recheck` 全部成功，110 产物；`fixed-md-input.json.source_report` 与 A09 记录（job `job-f08a8341…`、SHA `86cfb084…`、2748 字节）逐字段一致；A 侧由 B09 独立跑 EChecker：`job-e4a39043b5244d6bbd14322f9f580b11` / `trace-1065a22313d54956a25c7c53fa64dfb5`，`full-check→incremental-check` 成功，95 产物，目标提交发现 `MISSING(helper.o, reorder_policy.h)` | `e13/evidence/a09-receipt-241250068.json`、`work/e13-a09-c1-b-01-02/`、`work/e13-a09-c1-a-01/` | 双向通过（候选为 B09 本地镜像源适配版，SHA `8bbc730f…`，A09 允许） |
| C1 正常链路（B09 交换项目，A09 独立复测） | A09 / 241250014 | B09 `e13/exchange-b09`（base `c1df3fe…` → target `fd712ba…`） | E11-A `SUCCEEDED`（85 产物）；E12 `SUCCEEDED`（161 产物，五阶段）；A09 返回 C1–C8 `8/8`、`all_passed=true`、`source_unchanged=true` | `e13/evidence/a09-return-20261206.tar.gz` | 双向通过 |
| C2 错误目标提交 | B09 | 用全零目标 SHA 请求 A 报告交接 | 退出码 1，`A task belongs to another target commit` | `e13-c2-wrong-target.log` | 通过 |
| C3 报告字节被修改 | B09 | 给原报告追加一个换行，仍携带原 SHA | 退出码 1，`ARTIFACT_HASH_MISMATCH` | `e13-c3-sha.txt`、`e13-c3-result.json` | 通过 |
| C4 超时 | B09 | 真实 E11-B 请求设置 `build_timeout=0.01` | 外层 `FAILED/DRAFT_FAILED`；内层 `TIMED_OUT`；无匹配 Docker 客户端或容器残留 | `e13-c4-result.json`、`e13-c4-draft-result.json`、`e13-c4-real-01.console.log` | 通过 |
| C5 错误补丁回滚 | B09 | 能应用但把程序输出加 1 的错误 Patch | `accepted=false`、`rollback=true`、`source_unchanged=true`；失败前后 HEAD 和工作区状态相同 | `validation.json`、`validation-console.log`、`before-*`、`after-*` | 通过 |
| C6 假 Key 与运行证据扫描 | B09 | 隔离日志写入假 `sk-...`，清理后复扫；再扫描工作区、Git 历史、镜像和本轮 E13 证据 | 假值首次退出 1，清理后退出 0；工作区/历史/镜像扫描 1356 个文件未发现；本轮 469 个文本证据 `hits=0` | `result.txt`、`hit-scan.txt`、`clean-scan.txt`、`e13-c6-real-evidence-scan.txt`、`e13e14-secret-scan.txt` | 通过，仅使用假值 |
| C7 失败隔离 | B09 | 先以全零 base 触发失败，再以原真实请求运行 | 失败 `job-fb71621f13134787afec806ce6fd1029`；成功 `job-db7a830891c54b9bbbc1a5198fd489b1`；job/trace 不同；成功任务 127 个产物 URI 与 SHA 校验通过 | `e13-c7-real-isolation-check.txt`、两个结果 JSON | 通过 |
| C8 幂等冲突 | B09 | 相同键与输入重复提交；相同键配不同输入 | 定向契约测试退出 0；相同输入返回同一 job，不同输入抛 `IDEMPOTENCY_CONFLICT` | `e13-c8-contract.log` | 通过（契约测试，非 A09 实测） |
| H 教师发放的三个未知项目 | B09 / B3 241250068 | jsmn / inih / tiny-AES-c 固定上游 + 课程适配副本，`mode=e12` 各跑一次 | 三项均 SUCCEEDED，五阶段 `draft->full-check->incremental-check->repair->recheck`，各 177 产物；C0/C1 完整 SHA、job_id/trace_id 见摘要文件 | `work/e13-H1-jsmn-01/`、`work/e13-H2-inih-01/`、`work/e13-H3-tiny-aes-01/`、`e13/evidence/h-projects-241250068.json` | 无 | 通过 |

## A09 双向回执

### B09 对 A09 项目

- 交换包：`E13-A09-exchange-241250033-r2.tar.gz`，SHA-256 `e64a06174bbb095f66d50d83bf9eeb8ea289a9f63170f9dca41f96063a09a696`；
  成员校验 `fixed-md.json` `23a0ea1c…`（2521 B）、`c1-a/incremental-check.json` `86cfb084…`（2748 B）、`candidate.Dockerfile` `584e5a98…` 全部一致。
- B 侧（消费 A 报告）：`work/e13-a09-c1-b-01-02/`，`job-dae550aa8c6d4d4cb31451c309658fa8` / `trace-6d8d0f67991f4e218bebec4fb6e973f6`，DRAFT→fixed-md→repair→recheck 成功，110 产物；信封校验 `source_report_matches_expected=true`、`commit_matches_target=true`。
- A 侧（B09 独立 EChecker）：`work/e13-a09-c1-a-01/`，`job-e4a39043b5244d6bbd14322f9f580b11` / `trace-1065a22313d54956a25c7c53fa64dfb5`，full-check→incremental-check 成功，95 产物。
- 候选适配：A09 候选在 B09 主机上 apt 源不可达（`DRAFT_FAILED: Docker client command exceeded 600s`），改用 TUNA 源 + `Acquire::ForceIPv4` 的等价候选（SHA `8bbc730f…`），A09 README 明确允许"按接收方可达镜像源选择候选"；`Dockerfile.broken`、`COPY`、`CMD` 未改。
- 回执字段：job/trace、接收报告 SHA、信封结论、C1 双向结论已齐全；镜像 ID、Docker/内核与执行时间见 `e13/evidence/a09-receipt-241250068.json` 与本目录提交记录。

### A09 对 B09 交换项目

- A09 执行者：殷晓瑞 / 241250014；执行时间 2026-12-06 21:30–21:40 +08:00。
- B09 base `c1df3fe91dbde25cc466a73278b7c8490151a473`，target `fd712bafa8403f6073bed6297b4bf999b0b3de98`。
- E11-A：`SUCCEEDED`，`job-03ba411144124c39a9113ea3a4f765a9` / `trace-5b6039bfad264930a70528286e977348`，85 产物。
- E12：`SUCCEEDED`，`job-7e53f4a4e1704ad290f281ac123db2b8` / `trace-9567b65d501d4fcc8c9cb18eaf29ca56`，161 产物，五阶段。
- C1–C8：`8/8 PASS`，`all_passed=true`，`source_unchanged=true`。
- A09 执行适配：`?=` 条件赋值、通用头文件重编译和可达基础镜像引用；详见 `e13/evidence/a09-return-20261206.tar.gz` 内 `README.md`。
- 证据限制：A09 仓库保存了关键请求、报告、日志和 C1–C8 原始结果，但 result 引用的部分 project/trace 产物本体未随 Git 提交；若教师要求逐字节复算全部 253 个引用，需补原始 `work/` 归档。

## 回归

导入 E13/E14 代码并增加报告传输 SHA 校验后，镜像内完整回归 `Ran 12 tests`、`OK`。新增 3 项交接测试也全部通过。E11-A 真实请求 `job-cabbb6fd9355484a8fd438ee186c1fb2` 和 E12 真实请求 `job-d3900117619f47bfac1e537f3fb5df9b` 均成功。B2 合并后回归扩展为 `Ran 23 tests`、`OK`。GitHub Actions `47646660983` 在最终主线提交 `f09958f...` 上的 contracts 与 four-services 两个作业全部成功。

## 门禁结论

- 阻断 Issue 数量：不新增，亦未发现本组测试中的新增阻断缺陷。
- 已提交的缺陷修复：报告传输增加可选 `fixed_report_sha256` 字节校验；E14 四容器补单单源 profile 适配。
- 未解决阻断项：无。B09 已按 Issue #73 口径 B 提供 course 双源项目，A09 已实际反向跑通。
- 未知场景：H1–H3 三项均通过，满足 2026-11-16 学生发放包中的教师要求。
- 最终判定：**E13 通过**。最终发布提交以 `v0.9-rc` 标签指向的合并提交为准，标签创建前须复核该提交 CI。
