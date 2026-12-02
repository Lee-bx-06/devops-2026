# 赵润昊 241250053：E10–E12 证据索引

- 项目仓库：`https://github.com/Lee-bx-06/devops-2026`
- B2 审查入口：[PR #64](https://github.com/Lee-bx-06/devops-2026/pull/64)
- 同步目标主线：`4ea83d7292594aa09ab97d666e7a1045b72fc4dd`（2026-12-02 检查）
- 本轮保留的 B2 独有文件：`b2_real.py`、`prepare_b2_real.py`、`test_b2_e11.py`、`test_b2_real.py`、`b2_api_smoke.py`、`b2_restart_smoke.py`、本目录个人文档及 B2 CI 工作流。

## 交付包

本机完整归档：`work/B2_E10_E12_241250053_full-v3.tar.gz`，4,072,878 字节，SHA-256 `50a56a062931cf9ef6ce9dc87bb0d3191401c5589d55905262c9870e60357c4b`。归档内的 `MANIFEST.md` 说明目录和来源；它包含 E10、E11/E12 原始证据、同步主线后的实跑、两台服务器的联调原始记录、报告、测试日志和 CI 产物。`work/` 是仓库忽略的证据目录，本索引在 Git 中追溯其哈希。

| 内容 | 原始文件 SHA-256 | 仓库内报告或链接 |
| --- | --- | --- |
| E10 B2 原始证据 `B2_E8_E10_241250053_work_abf981e.tar.gz` | `052c9f2c409803d8aa83713e453a0998eecd610b17b97c6257a6070d59b6a8fb` | [E8–E10 个人报告](../e8-e10/个人报告.md)、[ADR](../e8-e10/ADR.md)、[AI 使用记录](../e8-e10/AI_USAGE.md) |
| E11/E12 B2 本机原始证据 | `30f09bc62bd0dd57b13d916b30d67a7e3eac078b4a3968ecc3f2cabeeb1ebfc8` | [E11/E12 原报告](../../../e11e12/B2-241250053.md) |
| E11/E12 CI artifact `e11e12-evidence-45991901448` | 下载 ZIP：`528c8ba9918e6aa8529dd9cb88c1e8f1d4872aeb6d537a0c4350462aaa16108a` | [成功运行 45991901448](https://github.com/Lee-bx-06/devops-2026/actions/runs/45991901448)，artifact ID `15194076792` |
| 同步主线后 B2 CI artifact | 下载 ZIP：`f9ae171d2c5a1d3a8db82b0cda610f73a0ac65775b6d23da350c6a3142402a31` | [成功运行 46865683974](https://github.com/Lee-bx-06/devops-2026/actions/runs/46865683974)，artifact ID `15596265390` |
| 同步主线后公共 CI artifact | 下载 ZIP：`04211adc2ba4ec89fa9d55d197eecd0d193f9d5e0671505eddec5827a6d38a8` | [成功运行 46865684013](https://github.com/Lee-bx-06/devops-2026/actions/runs/46865684013)，artifact ID `15596242006` |
| A/B 跨服务器联调 | A 原始包 `f5180352d3f8023d39b892819a7281b5cdf7d6ac4fb4aa26be5adcfe57273dbb`；B 原始包 `3f6efb5fed27875ee8e5749168b3c7a759b7901d1b050fd3aa93e85e98670afb` | [联调记录](跨服务器联调.md) |

## 补充验证

- 旧 B2 提交独立日志：归档 `reports/13-tests-original.log`，`Ran 13 tests`、`OK`。
- 与主线公共实现合并后的独立日志：归档 `reports/15-tests-main-sync.log`，`Ran 15 tests`、`OK`。
- B2 真实项目 E11-B/E12：归档 `E11E12-main-sync/work/b2-sync-e11-b/`、`b2-sync-e12/`，均为 `SUCCEEDED`。
- HTTP 幂等/产物哈希/重启：归档 `E11E12-main-sync/work/b2-sync-restart-2/`，重复请求同一 job、改动输入返回 409，已完成任务重启后仍 `SUCCEEDED`，运行中任务变为 `FAILED/SERVER_RESTARTED`。
- 新增 [ADR](ADR.md)、[AI 使用记录](AI_USAGE.md)、[接口契约](接口契约.md)、[数据与联调记录](数据与联调记录.csv) 和 [跨服务器联调记录](跨服务器联调.md) 均只记录 B2 范围。

本机预检在独立 Linux 副本完成；跨 A/B 两台服务器通过 SSH 转发完成实测。A E11-A 与 B E11-B 均为 `SUCCEEDED`，报告传输哈希一致，B 补丁验收 `accepted=true`。首次容器路径错误保留为负向记录。提交及合并后 CI 的最终 SHA 应以 PR #64 的最新提交和运行记录为准。

## 最终归档校验

```text
work/B2_E10_E12_241250053_full-v3.tar.gz
size: 4072878 bytes
SHA-256: 50a56a062931cf9ef6ce9dc87bb0d3191401c5589d55905262c9870e60357c4b
```
