# ADR：E11–E12 集成接口决策

编号：ADR-E11E12-01　日期：2026-12-02　作者：赵心泉 / 241250068（B09，B 轨道）

## 问题

把组内既有产物接成一条可复现链路：DRAFT 真实构建 → BuildChecker 全量图 → EChecker 增量报告 → MDFixer 补丁 → 复验，并让两个轨道通过任务 API 共享同一 `job_id/trace_id`。真实项目放在仓库子目录（`e3/fixtures/commits/C0|C1`），与课程参考实现假定的“仓库根 = 项目根、`main.c+helper.c` 双源”不一致。

## 候选方案

1. **subtree split**：把 `e3` 提为独立历史再接入——保留代码但**重写提交 SHA**，与仓库真实提交对不上。
2. **复制项目到 `data/` 再建两个提交**：不动代码，但产生一份与仓库无关的“合成历史”，来源说服力弱。
3. **本项目采用：`subdir` 适配 + 保留原提交 SHA**，并把目标/变量解析泛化到“任意 `*.o` 显式规则”，验证判据参数化。

## 采用方案与原因

- `pipeline.snapshot()` 增加 `subdir`（可为字符串或 `{base,target}`），返回 `(sha, project)`，项目检查放宽为“至少一个 `.c` + `Makefile`”。→ 提交 SHA 与仓库完全一致，报告可追溯到 `de31c63…` 与 `ee53cb8…`。
- `lab.declarations()` 改为扫描所有 `^[\w][\w./-]*\.o:` 规则，变量支持 `=`/`:=`/`?=`/`+=`；`scan()` 的源文件由声明依赖里唯一的 `.c` 推导，CFLAGS 白名单改为 `-O[0-3]( -D\w+=\w+)*`。→ 同时支持双文件 profile 与单目标项目。
- `lab.validate()` 增加 `expected_output` 与 `probe={file,text,expected}`，默认仍为 `1/2+VALUE`。→ 真实项目用“12 → 改 BASE 后 13”证明头文件变化会触发重编译。
- `pipeline.normalized()` 由硬编码目标改为按 `old['declared']` 过滤。→ 避免 `app` 等链接目标进入发现比较。
- 环境与组内 fixture 兼容（补充）：
  - apt 源改为"国内源优先、探测失败回退上游"：`apt-get update` 对部分索引失败只告警（退出码 0），因此用 `apt-cache policy <pkg> | grep -q 'Candidate: [0-9]'` 判断索引是否真可用；代价是境外环境多一次约 20–40 秒的失败探测。
  - 组内 `prepare_real_241250052.py` 会整目录复制 `e3/fixtures/commits/C1`，本轮新增的 `Dockerfile.broken` 会覆盖 fixture 自带 broken；改为复制时跳过该文件，并要求候选从 broken 派生（COPY/CMD 原样、仅在 `RUN make app` 前加工具链 RUN）。
  - 未采用"把 broken 迁到 `labs/e11e12/fixtures/` 并给 pipeline 加 `broken` 字段"（更干净）：会让 target 提交与已有证据 `work/e12-real-02`（target=`ee53cb8`）不一致，需要重跑并更换全部 job_id/trace_id，收益不足以抵消返工。
  - `validate` 探针策略：显式 `probe` 优先；含 `VALUE` 的项目沿用旧判据；其余项目用"重编译证据"而非"输出值"判定头文件变化，避免要求每个 profile 都自定义输出常量，也避免为 `E3_SINGLE_SOURCE*` 逐个改 prepare 脚本。

## 代价与覆盖范围

- 接口多出 `subdir`、`probe`、`expected_output` 三个可选字段，需同步契约文档与测试（已补 8 项）。
- `declarations` 的强约束从“必须恰好两个目标”变为“至少一条显式 `.o` 规则”，改由 `UNSUPPORTED_DECLARATION/UNSUPPORTED_SOURCE/UNSUPPORTED_FLAGS` 兜底；隐式规则、模式规则、多源单目标仍不支持。
- 真实项目的 base/target 快照是整仓库 checkout，产物数 1770（样例 156），归档体积增大。
- 候选 Dockerfile 增加 TUNA 源与 `ForceIPv4`，属于**本机网络适配**，`Dockerfile.broken` 未改（仍只 `RUN make app`），因此 `MISSING_MAKE` 语义不变。

## 兼容性与测试

- 契约测试 `Ran 23 tests OK`（基线 10 + 组员 5 + 本人 8）；E8–E10 回归 `Ran 14 tests OK`；固定样例 `e11-a / e11-b / e12` 三条回归退出码 0。
- 真实项目 `work/e12-real-02` 五阶段 SUCCEEDED，`final-full/findings.json` 为空。
- 回滚方式：`git revert` 对应提交即可恢复原双文件 profile（新参数均为可选、默认值等于旧行为）。
