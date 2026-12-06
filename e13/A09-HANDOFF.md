# B09 → A09 E13 交叉测试交接包

## 固定输入

| 项目 | 值 |
| --- | --- |
| B09 集成仓库 | `https://github.com/Lee-bx-06/devops-2026` |
| 最终主线 SHA | `f09958ffcfe5adf5c52b819eb037e4c18eb69a71` |
| B09 项目 bundle | `b09-project.bundle` |
| B09 base | `dddee0297412d1a7e0c3eadadca6e947b515fabb` |
| B09 target | `1829fa2593ab209f53beecc0f781f1b5e0ab5a9f` |
| profile | `E3_SINGLE_SOURCE_052` |
| 预期输出 | `12` |
| 候选 Dockerfile | `data/e3-real-241250052/candidate.Dockerfile` |

## A09 执行步骤

1. 从最终主线 SHA 建立独立仓库副本，不要修改共享生产目录。
2. 将本包的 `data/e3-real-241250052/` 放入仓库同名路径。
3. 执行 `python3 run_e11e12.py prepare`，确保固定样例依赖可用。
4. 使用全新目录运行：

```bash
python3 run_e11e12.py run \
  --request data/e3-real-241250052/e11-a.json \
  --out work/A09-on-B09-e11-a-01

python3 run_e11e12.py run \
  --request data/e3-real-241250052/e12.json \
  --out work/A09-on-B09-e12-01
```

5. 两次运行都应退出 0。E11-A 包含 `full-check`、`incremental-check`；E12 包含 `draft`、`full-check`、`incremental-check`、`repair`、`recheck`。

## A09 必须返回

- 两个请求的原始 `request.json`、`result.json` 和完整 stdout/stderr。
- `incremental-check.json`、全量 `findings.json`、补丁、`validation.json`、`recheck.json`。
- 每次运行的完整 job_id/trace_id、镜像 ID/digest 和产物 SHA 清单。
- C1、C5、C7 的结论；若执行 C2/C3/C4/C6/C8，也返回对应原始证据。
- 失败前后的项目完整 SHA，证明测试没有修改原仓库。
- A09 自己的实际项目 URL、base/target SHA、候选 Dockerfile、预期输出和适配范围，供 B09 反向执行。

## 完整性校验

在解包目录执行：

```bash
sha256sum -c SHA256SUMS
git -C data/e3-real-241250052/repo fsck --full
git -C data/e3-real-241250052/repo cat-file -e dddee0297412d1a7e0c3eadadca6e947b515fabb^{commit}
git -C data/e3-real-241250052/repo cat-file -e 1829fa2593ab209f53beecc0f781f1b5e0ab5a9f^{commit}
```

本交接包证明输入固定，不证明 A09 已验收。A09 的运行时结果必须另附原始目录和哈希。
