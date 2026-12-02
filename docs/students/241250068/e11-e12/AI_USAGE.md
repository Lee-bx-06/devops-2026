# AI 使用记录

工具/模型/日期：DeepSeek Harness 编码助手（deepseek 系列模型），2026-12-02。

## 输入上下文与问题

向助手提供课程包 `DevOps_E11_E12`（5 份手册、`run_e11e12.py`、`labs/e11e12`）、本组 `e3/fixtures` 实际文件与终端记录，请其：梳理 E11/E12 执行顺序、核对每步判定、定位运行失败、设计“子目录项目”适配方案、生成报告骨架与证据清单。

## 模型建议

1. 先跑 E11-B/E12 固定样例建立基线，再接真实项目；
2. 适配采用“`snapshot` 加 `subdir` + 原提交 SHA”而非 `subtree split`；
3. 泛化 `declarations/scan`、给 `validate` 加 `expected_output/probe`；
4. `TypeError: normalized() takes 1 positional argument but 2 were given` 的根因是调用与定义签名不一致，且 `TypeError` 不在 `execute` 捕获列表，故无 `result.json`；
5. 候选 Dockerfile 只加镜像源 RUN 行，`Dockerfile.broken` 保持纯净。
6. CI 失败定位：`prepare-real` 的 `Candidate changed required project/build/runtime instructions` 根因不是候选写错，而是新加的 `C1/Dockerfile.broken` 被组内脚本整目录复制覆盖（`WORKDIR` 不一致）；
7. 提醒 `validate` 默认探针会写 `VALUE 2`，对 `BASE/FEATURE` 项目必须显式传 `probe`，否则 `header_change` 必然失败。

- 采纳：按上述两条修 `prepare_real_241250052.py`（跳过 broken、候选源回退、补 probe）。
- 拒绝：把 `prepare_candidate` 的逐行校验放宽——那会放过"候选改了构建指令"的情况，等于废掉 DRAFT 判据。

## 采纳/拒绝及理由

- 采纳：`subdir` + 原 SHA（保留可追溯性）、`normalized(findings,targets)` 两参数、`probe` 参数化、候选换源（仅网络适配）。
- 未采纳：`subtree split`（重写 SHA，与仓库提交对不上）；在 `Dockerfile.broken` 里装工具链（会破坏 `MISSING_MAKE` 语义）。
- AI 未生成任何实验数据、日志或补丁；文中所有 SHA、job_id、trace_id、耗时、发现集合均来自本人机器实际运行输出。

## 人工修改

适配代码由本人按助手方案实改并逐处验证（`lab.py` 34 行、`pipeline.py` 28 行）；测试用例的输入与独立预期由本人确定；报告中的叙述、结论与故障记录由本人核对后撰写。

## 实际验证命令/输入/结果

- `python3 run_e11e12.py test` → `Ran 20 tests in 0.190s`、`OK`；
- 容器内 `python3 -m unittest discover -s labs/e8e10 -p test_profile.py` → `Ran 14 tests in 0.501s`、`OK`；
- `e11-a / e11-b / e12` 三条样例回归 → 退出码全 0；
- `work/e12-real-02` → `status=SUCCEEDED`、五阶段齐、`validation.accepted=true`、`final-full` 为空。
