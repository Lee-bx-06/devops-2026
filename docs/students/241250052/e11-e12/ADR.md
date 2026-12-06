# ADR：E11–E12 B 组集成接口决策

编号、日期、作者：ADR-E11E12-052、2026-12-02、李秉轩（241250052）

问题：如何在不破坏 E8–E10 双源 C/Make 样例的前提下，消费团队 E3 的真实单源 C/Make 快照，并保证版本、哈希和修复验收可追溯。

候选方案：

1. 修改原 `scan`/`validate`，使双源和单源共用一套隐式分支。
2. 在请求中显式选择项目 profile，通过独立适配器处理单源规则。
3. 把团队 E3 源文件改造成双源样例再运行。

采用方案与原因：

- 采用方案 2。原 E8–E10 行为保持不变，单源请求必须明确写 `profile=E3_SINGLE_SOURCE_052`，不会因自动猜测而误处理。
- 快照步骤按 profile 校验 `main.c` 与 `config.h`；单源适配器只接受 `SOURCES=main.c` 和显式 `main.o` 规则，其他布局返回 `UNSUPPORTED_PROJECT`/`UNSUPPORTED_RULE`。
- 方案 1 会把两个项目的边界混在核心算法内；方案 3 会改变真实源文件，不能满足来源可追溯要求。

输入输出字段：

- 请求：`mode`、`profile`、`repo`、`base`、`target`、`candidate`、`fixed_report`、`expected_output`、`build_timeout`。
- 报告：`schema_version`、`job_id`、`trace_id`、`kind`、`commit`、`status`、`data`、`artifacts[uri,sha256,bytes]`。
- 真实项目验收：`patch_applies`、`build`、`test`、`header_change`、`no_missing`、`accepted`、`source_unchanged`、`rollback`。

兼容性与测试：

- 固定样例 E11-A、E11-B、E12 在 profile 为空时走原双源路径并全部重新通过。
- 团队 E3 E11-B/E12 走单源 profile 并通过。
- 新增测试覆盖真实项目的 `feature.h` 缺失、补丁接受、BASE 变化后的增量输出，以及服务重启状态恢复。
- 修复前要求报告 commit 与目标 commit 一致；产物内容 SHA 与清单不一致时拒绝消费。
- 修复只在独立沙箱中执行，未全部通过时不写回项目；通过后仅写回已验证的 `Makefile`。
