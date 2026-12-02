# 赵润昊 241250053：E10–E12 证据索引

- 项目仓库：`https://github.com/Lee-bx-06/devops-2026`
- B2 审查入口：[PR #64](https://github.com/Lee-bx-06/devops-2026/pull/64)
- 同步目标主线：`4ea83d7292594aa09ab97d666e7a1045b72fc4dd`（2026-12-02 检查）
- 本轮保留的 B2 独有文件：`b2_real.py`、`prepare_b2_real.py`、`test_b2_e11.py`、`test_b2_real.py`、`b2_api_smoke.py`、`b2_restart_smoke.py`、本目录个人文档及 B2 CI 工作流。

## 交付包

本机完整归档：`work/B2_E10_E12_241250053_full-v2.tar.gz`，2,414,161 字节，SHA-256 `8b6c61bae5d5b72a1027576236c0af8f8d2392ffc7777dd2428068e315144014`。归档内的 `MANIFEST.md` 说明目录和来源；它包含下面三份原始档案的解压内容、B2 合并后实跑、报告和测试日志。`work/` 是仓库忽略的证据目录，本索引在 Git 中追溯其哈希。

| 内容 | 原始文件 SHA-256 | 仓库内报告或链接 |
| --- | --- | --- |
| E10 B2 原始证据 `B2_E8_E10_241250053_work_abf981e.tar.gz` | `052c9f2c409803d8aa83713e453a0998eecd610b17b97c6257a6070d59b6a8fb` | [E8–E10 个人报告](../e8-e10/个人报告.md)、[ADR](../e8-e10/ADR.md)、[AI 使用记录](../e8-e10/AI_USAGE.md) |
| E11/E12 B2 本机原始证据 | `30f09bc62bd0dd57b13d916b30d67a7e3eac078b4a3968ecc3f2cabeeb1ebfc8` | [E11/E12 原报告](../../../e11e12/B2-241250053.md) |
| E11/E12 CI artifact `e11e12-evidence-45991901448` | 下载 ZIP：`528c8ba9918e6aa8529dd9cb88c1e8f1d4872aeb6d537a0c4350462aaa16108a` | [成功运行 45991901448](https://github.com/Lee-bx-06/devops-2026/actions/runs/45991901448)，artifact ID `15194076792` |

## 补充验证

- 旧 B2 提交独立日志：归档 `reports/13-tests-original.log`，`Ran 13 tests`、`OK`。
- 与主线公共实现合并后的独立日志：归档 `reports/15-tests-main-sync.log`，`Ran 15 tests`、`OK`。
- B2 真实项目 E11-B/E12：归档 `E11E12-main-sync/work/b2-sync-e11-b/`、`b2-sync-e12/`，均为 `SUCCEEDED`。
- HTTP 幂等/产物哈希/重启：归档 `E11E12-main-sync/work/b2-sync-restart-2/`，重复请求同一 job、改动输入返回 409，已完成任务重启后仍 `SUCCEEDED`，运行中任务变为 `FAILED/SERVER_RESTARTED`。
- 新增 [ADR](ADR.md)、[AI 使用记录](AI_USAGE.md)、[接口契约](接口契约.md) 和 [数据与联调记录](数据与联调记录.csv) 均只记录 B2 范围。

本机预检在独立 Linux 副本完成。跨 A/B 两台服务器的 SSH 转发实测需要单独留证；在完成前不将其列为通过。提交及合并后 CI 的最终 SHA 应以 PR #64 的最新提交和运行记录为准。
