# B09 对 A09 项目 E13 反向复测回执

## 接收与执行信息

| 项目 | 内容 |
| --- | --- |
| 接收方 | B09 / 李秉轩 / 241250052 |
| 执行时间 | 2026-12-06 20:40:03 +08:00 |
| 执行项目 | A09 `a09-project.bundle` |
| base | `0ef512bc6b3b4b4363045deb13033b2f7e28e692` |
| target | `62770bc46cf558cbbf5858bfc327ba04b7c8da42` |
| profile / 预期输出 | `course` / `1` |
| 原候选 SHA-256 | `584e5a98463d399c07a71fc8b8f3826e0369c4b773e825b3a1fb44b52b3bc521` |
| 环境适配候选 SHA-256 | `ad39886b02215f2825df4343f0a365f8d06dc5f9f07cef6b2c464048caa7ff2a` |
| 编译运行镜像 ID | `sha256:1d3a17ab5439c165270004ffff4c55726191ed2ec32e2e28a217ae0beea66ac5` |
| 结论 | **SUPPORTED；C1–C8 通过，非 UNSUPPORTED_PROJECT** |

## 环境适配与发现

1. A09 交付包的 `SHA256SUMS` 使用 CRLF 行尾，Linux 下直接执行 `sha256sum -c SHA256SUMS` 会把 `\r` 当作文件名的一部分，导致其自带 `verify.sh` 判定清单失败。去掉 CRLF 后，263 个文件全部 `OK`，内容哈希本身一致。
2. A09 原候选首次在 300 秒时停在 Debian 软件源安装 `build-essential`，真实状态为 `TIMED_OUT`，不是项目不支持。
3. 为排除网络源问题，适配候选只把 Debian 软件源替换为清华镜像；项目 COPY、构建、运行指令和预期行为未变。使用适配候选后 E12 五阶段成功。

## E12 反向运行

- job_id：`job-3b5125429d3947119e75fd5d9a258832`
- trace_id：`trace-01ea157159b7408ebc1d87a193dbf9cb`
- 阶段：`draft → full-check → incremental-check → repair → recheck`
- `incremental-check.json` SHA-256：`006af2dd9832ff2a0d0b2b57f3998a63a1b775b2fa4af872d6ccd5a6e9d5945c`
- 目标提交：`62770bc46cf558cbbf5858bfc327ba04b7c8da42`

## C1–C8

| 用例 | 结果 | 接收方证据 |
| --- | --- | --- |
| C1 正常 A→B | PASS | A-job `job-9ea283ff0b694caf911c2759ab02af7a` / `trace-591290200ef34f5f90f32b00fb70018f`；B-job `job-a5996b6a175f4ad5afb97962b4e8f610` / `trace-a6a3284295764b1980de88561e14388a`；增量报告 SHA-256 `1f3c26bbba59fd2e5f2789c322e823c8ac265b8a786be49113207264e362adcd`；交接信封 SHA-256 `8e63e60a91f3bc0946798f03b68888e6a8de5bdba86aed9f3a36df7886fa8f57`；补丁验证接受，复检无 MISSING |
| C2 旧报告 | PASS | `job-0593e1a8153d4e58a26c7af211629d03` / `trace-09df756c28a84c92b8875d47a43c0c5b`；`STALE_REPORT` |
| C3 报告字节篡改 | PASS | 原/改后 SHA-256 为 `8e63e60a…` / `26a8c70e…`；`job-22a43f1e0e0e4cdc8a69abd95fb472ae`；`ARTIFACT_HASH_MISMATCH` |
| C4 超时 | PASS | `job-f6be5f11a85047fdb893335c7f64a8cf` / `trace-b3f843fe786b4b72abc41d11ded07370`；内层 `TIMED_OUT`；无匹配 Docker build 客户端或残留容器 |
| C5 错误补丁 | PASS | `accepted=false`、`rollback=true`、`source_unchanged=true`；失败前后 HEAD 和工作区状态均一致 |
| C6 假 Key | PASS | 假值命中退出 1，清理后退出 0；A09 反向证据 625 个文本文件复扫 0 命中、0 错误 |
| C7 失败隔离 | PASS | 失败 `job-8692645b3ea64aac8e3a16cc5756cd1a` / `trace-193798098eaf40da8ad1d59302c67ff6`；成功 `job-a4f81e89bca64ca0b11f7a9eb3794804` / `trace-52178d17f556402584cea4a783507bb2`；成功任务 95 个产物 |
| C8 幂等冲突 | PASS | `test_same_key_same_request_same_job` 通过；同输入同 job，不同输入返回 `IDEMPOTENCY_CONFLICT` |

## 哈希核验

对上述 A09 反向运行目录中的 641 个产物/阶段哈希引用进行复算，错误数为 0。

## 仍需对方处理

- A09 应修复 `SHA256SUMS` 的 CRLF 行尾并重新运行 `verify.sh`。
- A09 对 B09 私有重建 target `1829fa2...` 的执行应改用随附的 `B09-A09-E13-Handoff.tar.gz`；其中含 base、target、候选和请求。
- 本回执证明 B09 能运行 A09 项目，并证明 B09 侧 C1–C8 行为；教师隐藏测试仍需单独完成。
