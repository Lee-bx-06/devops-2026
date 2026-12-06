# A09 对 B09 交换项目复测回执

| 项目 | 内容 |
| --- | --- |
| provider | B09 |
| executor | A09 / 241250014 / 殷晓瑞 |
| executed_at | 2026-12-06 21:30–21:40 +08:00 |
| base | `c1df3fe91dbde25cc466a73278b7c8490151a473` |
| target | `fd712bafa8403f6073bed6297b4bf999b0b3de98` |
| profile / expected | `course` / `12` |
| A09 main evidence commit | `2b83dfceaef04b154a51845eeeb6c3be1661428d` |
| PR | https://github.com/Viyangle/devops-2026-a/pull/28 |

## 结果

- E11-A：`SUCCEEDED`，job `job-03ba411144124c39a9113ea3a4f765a9`，trace `trace-5b6039bfad264930a70528286e977348`，85 产物。
- E12：`SUCCEEDED`，job `job-7e53f4a4e1704ad290f281ac123db2b8`，trace `trace-9567b65d501d4fcc8c9cb18eaf29ca56`，161 产物，五阶段完整。
- E12 增量报告 SHA-256：`f98d25f564f4d14cef33fa18b1447100d48b5b9e15e0a1e994b3e529f599bea9`。
- C1–C8：8/8 PASS，`all_passed=true`、`source_unchanged=true`。

## 适配

A09 在接收侧增加了 `?=` 条件赋值解析、通用头文件重编译校验和可达镜像引用适配；均以 opt-in 请求字段启用，默认行为不变。详见 `e13/evidence/a09-return-20261206.tar.gz` 内 `README.md`。

## 证据完整性说明

关键请求、报告、日志和 C1–C8 结果已保存；E11-A/E12 result 中引用的部分 project/trace 产物本体没有进入 Git。如果教师要求逐字节复算全部 253 个引用，需要 A09 另外提供完整 `work/` 归档。该缺口不改变当前 C1–C8 摘要和关键报告结论。
