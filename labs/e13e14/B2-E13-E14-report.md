# B2 E13 / E14 交叉测试与候选发布记录

- 成员：赵润昊，241250053，B2（DRAFT、B 侧集成）。
- 个人仓库：`https://github.com/Lee-bx-06/devops-2026`，分支 `student/241250053/e13-e14`。
- 测试日期：2026-11-29。本次记录是 B2 隔离副本实测；正式跨组交接和 RC 门禁尚未完成。
- 代码基线：`student/241250053/e11-e12` 的 `fde7dd0`；该分支的 PR #64 尚未合入 `main`，本分支在其上增量开发。
- 追溯：[Issue #65](https://github.com/Lee-bx-06/devops-2026/issues/65)、[PR #66](https://github.com/Lee-bx-06/devops-2026/pull/66)；B2 首次实现提交 `4d29b342b5830e67fad1fa12fa8a5e46cdbf9a83`。
- 环境：Ubuntu 22.04（WSL）、Docker Desktop、教学镜像 `course-e11e12:241250053`，E14 四服务 Compose 项目 `e14-b2-241250053`。

## 实现范围

1. 接入课程的 E13/E14 报告交接适配、四服务 HTTP 编排、运行日志扫描与 CI；为现有 B2 `E3_SINGLE_SOURCE` 适配器传递 profile 和期望输出。
2. 在 B2 的 E3 C1 源码独立副本上新增 `b2_delta.h`，形成待查的 C2 依赖变化；不修改 E3 原件或其他成员的目录。项目生成器固定源仓库提交 `de31c63b96d969d5c71da1d172b0786d9b8a351a`。
3. B 侧接收 A 当次报告时，校验目标提交、阶段状态、job/trace 和产物字节哈希；请求再携带 `fixed_report_sha256`，流水线在消费前验证字节。
4. 修复 E14 Compose 容器内 Git 对宿主机快照的属主校验：只信任 `/course/work/*`，没有使用全局 `safe.directory=*`。

## E13 实测

| 用例 | B2 本机预检结果 | 原始证据 | 正式跨组结论 |
| --- | --- | --- | --- |
| C1 正常 A→B | 同机 A 报告适配及 B 消费均 `SUCCEEDED`；B2 自有项目 E12 五阶段 `SUCCEEDED` | `work/e13-b2-a-preview/`、`work/e13-b2-handoff-preview/`、`work/e13-b2-e12/` | 待 A 组当次真实报告与双方确认 |
| C2 旧提交报告 | `test_reject_old_commit` 契约测试通过 | `labs/e11e12/test_contract.py` | 待对方项目复测 |
| C3 篡改产物 | 保持旧 SHA 改动 fixed report，B 请求 `FAILED`，`ARTIFACT_HASH_MISMATCH` | `work/e13-b2-tamper-preview/` | 待对方项目复测 |
| C4 超时/清理 | 外层退出码 1、`FAILED/DRAFT_FAILED`，内层 `TIMED_OUT`；检查时无匹配 Docker build 客户端 | `work/e13-b2-c4-timeout/`、`work/e13-b2-c4-process-check.txt` | 待对方项目复测 |
| C5 错误补丁/回滚 | `accepted=false`、`rollback=true`、`source_unchanged=true` | `work/e13-b2-c5-validation/` | 待对方项目复测 |
| C6 假 Key 扫描 | 命中时退出码 1、清理后退出码 0；无真实凭据进入仓库 | `work/e13-b2-c6-detect.log`、`work/e13-b2-c6-clean.log` | 待对方项目复测 |
| C7 失败隔离 | 错误 base 的任务 `FAILED`，随后正常任务 `SUCCEEDED`；job/trace 不同 | `work/e13-b2-c7-failed/`、`work/e13-b2-c7-success/` | 待对方项目复测 |
| C8 幂等冲突 | 同键同输入两次 HTTP 202 同一 job；同键不同输入 HTTP 409；下载补丁 SHA 与清单一致 | `work/e13-b2-c8-api/api-record.json` | 待对方项目复测 |

### 三个教师发放项目

从 `学生发放包_20261116.zip` 内的 `e13-upstream-student.zip` 解压，逐项固定包内独立 Git 的 C0/C1 和候选 Dockerfile SHA，随后调用 `run_e11e12.py run`。三项均为学生在本地的实跑结果，**不等于跨组 C1–C8 已通过**。

| 项目 | C0 | C1 | 结果 |
| --- | --- | --- | --- |
| H1-jsmn | `66a6dafcc20cea76bf017923d3db725d78407845` | `948a1d30cd758d32d45a50f788e5a95fb1d89c69` | `SUCCEEDED`，见 `work/e13-H1-jsmn/result.json` |
| H2-inih | `aafc740a2cac05a74541abede93b7d59ed23b87f` | `3aadb81763c79651e4dfa99b725ba921ee2b8a39` | `SUCCEEDED`，见 `work/e13-H2-inih/result.json` |
| H3-tiny-aes | `dc8099306d7023b7337328d718149973e7b17978` | `5640bb69a01e64559207e9f74d15a9ae71a4d0f3` | `SUCCEEDED`，见 `work/e13-H3-tiny-aes/result.json` |

请求生成器及固定提交清单：`prepare_upstream_requests.py`、`data/e13-upstream-student/requests-manifest.json`。每次运行的完整 stdout/stderr 在同名前缀的 `work/*.console.log` 中。

## E14 四服务集成

`docker compose config --quiet` 通过，BuildChecker、EChecker、DRAFT、MDFixer 四容器均达到 healthy。固定样例和 B2 新项目分别经 HTTP 接口完成 `draft → full-check → incremental-check → repair → recheck`，每轮保持同一 job/trace，最终无 `MISSING`；结果分别为：

- 固定样例：`work/e14-compose-sample-02/result.json`，`SUCCEEDED`，5 阶段。
- B2 项目：`work/e14-b2-project-01/result.json`，`SUCCEEDED`，5 阶段。
- 四服务日志：`work/e14-compose-services.log`，包含 role、job_id、trace_id、status 和 elapsed_ms。
- 当次四容器镜像 ID：`sha256:da461fd45771b90e2fcad125c2cd2801650979aed45aca80a93434af8bc578c5`，记录于归档中的 `work/e14-compose-ps.json`。本机标签后来发生变化，因此以当次 ID 为准；正式 RC 尚未固定镜像。
- 运行证据扫描：`work/e14-runtime-scan.log`，285 个文本文件，0 命中，0 错误。

首次四服务运行曾因 Git `dubious ownership` 在 EChecker 阶段失败，证据保留于 `work/e14-compose-sample-01/`；Compose 限域修复后两轮实测通过。本次 Compose 项目已单独 `down`。

另做主动故障注入：将 B2 请求的 `expected_output` 改为 `999`，四服务请求退出码 1，`work/e14-b2-invalid-output/result.json` 为 `FAILED`，DRAFT 返回 422 和明确的输出不符错误；随后使用未修改的 B2 请求，`work/e14-b2-recovery/result.json` 为 `SUCCEEDED` 且五阶段完成，前后 job_id 不同。原始请求、响应、四服务日志、当次 `compose ps` 镜像 ID 和零命中的扫描记录均在 v2 证据归档中；隔离 Compose 项目已再次 `down`。

## 候选发布门禁

**状态：候选待发布，未创建 `v0.9-rc` 标签。** 目前只完成 B2 自有项目和三份发放项目的本机验证。仍需 A/B 双方交换真实项目并执行 C1–C8、双方 Review、基于最终已合并提交运行 CI、确认无阻断缺陷，再由组长选择唯一完整 SHA 与镜像 ID 发布 RC。PR #64 未合并时，不能把本分支的结果写成已合并主线门禁。

个人分支提交 `4d29b342b5830e67fad1fa12fa8a5e46cdbf9a83` 的 [E13/E14 CI 运行](https://github.com/Lee-bx-06/devops-2026/actions/runs/46250378092) 已完成，`contracts` 和 `four-services` 均为 `success`。这是 B2 分支门禁，不代替双方跨组验收或合并后的主线门禁。

镜像 ID 固定及 CI 官方软件源适配后的提交 `e40f57b95ecba84e7fa04ad71c250accaf4c706d` 对应的 [PR CI 运行](https://github.com/Lee-bx-06/devops-2026/actions/runs/46251030239) 也已通过两个作业。CI 软件源适配只发生在 `work/e14-ci.Dockerfile` 临时副本中；源 Dockerfile、基础镜像 digest、依赖锁和签名校验未改。

本文件中的 `work/` 与 `data/` 是可再生的本地证据，不直接提交生成的容器数据或测试项目 Git 仓库；交付归档应附 SHA-256。CI 工作流在每次提交/PR 上重建镜像，运行固定样例和 B2 项目的四服务链路，并上传运行证据。

本机证据归档：`work/B2-E13-E14-241250053-evidence.tar.gz`（1,351,670 字节），SHA-256 `af453d45867bd2e9a4d5d06c0fd2ce1895f2556801acddd21ca760d609150d4e`。归档包含本次的原始请求、输出、日志及 B2 生成的测试项目；不包含教师 ZIP 本身。

包含 E14 主动故障注入和恢复的最新归档：`work/B2-E13-E14-241250053-evidence-v2.tar.gz`（1,491,172 字节），SHA-256 `29b479237d4b4bed32281e6a7e161a53dbed9a0c287090ea8c6fdd97644a81dc`。交付时优先使用 v2。

CI 在构建后读取完整镜像 ID，把它传给 Compose，并保存 `compose ps` 输出作为镜像身份记录，避免后续标签移动造成复核歧义。
