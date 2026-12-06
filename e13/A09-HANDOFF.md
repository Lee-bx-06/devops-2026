# B09 → A09 E13 交叉测试交接包

## 固定输入

| 项目 | 值 |
| --- | --- |
| B09 集成仓库 | `https://github.com/Lee-bx-06/devops-2026` |
| 交换材料目录 | `e13/exchange-b09/` |
| B09 项目 bundle | `e13/exchange-b09/b09-project.bundle` |
| course 双源 base | `c1df3fe91dbde25cc466a73278b7c8490151a473` |
| course 双源 target | `fd712bafa8403f6073bed6297b4bf999b0b3de98` |
| profile | `course` |
| 预期输出 | `12` |
| 预期增量发现 | `MISSING(main.o→feature.h)`、`MISSING(main.o→helper.h)` |
| 候选 Dockerfile | `e13/exchange-b09/candidate.Dockerfile` |

## A09 执行步骤

1. 从 B09 当前 `main` 建立独立仓库副本，不要修改共享生产目录。
2. 将 `e13/exchange-b09/` 复制为执行仓库的 `data/b09-exchange/`。
3. 克隆固定项目并执行 `python3 run_e11e12.py prepare`：

```bash
git clone data/b09-exchange/b09-project.bundle data/b09-exchange/repo
git -C data/b09-exchange/repo cat-file -e c1df3fe91dbde25cc466a73278b7c8490151a473^{commit}
git -C data/b09-exchange/repo cat-file -e fd712bafa8403f6073bed6297b4bf999b0b3de98^{commit}
```

4. 使用全新目录运行：

```bash
python3 run_e11e12.py run \
  --request data/b09-exchange/request-e11-a.json \
  --out work/A09-on-B09-e11-a-01

python3 run_e11e12.py run \
  --request data/b09-exchange/request-e12.json \
  --out work/A09-on-B09-e12-01
```

5. 两次运行都应退出 0。E11-A 包含 `full-check`、`incremental-check`；E12 包含 `draft`、`full-check`、`incremental-check`、`repair`、`recheck`。

## A09 必须返回

- 两个请求的原始 `request.json`、`result.json` 和完整 stdout/stderr。
- `incremental-check.json`、全量 `findings.json`、补丁、`validation.json`、`recheck.json`。
- 每次运行的完整 job_id/trace_id、镜像 ID/digest 和产物 SHA 清单。
- C1、C5、C7 的结论；若执行 C2/C3/C4/C6/C8，也返回对应原始证据。
- 失败前后的项目完整 SHA，证明测试没有修改原仓库。
- A09 自己的实际项目 URL、base/target SHA、候选 Dockerfile、预期输出和适配范围，供 B09 反向执行。B09 已对 A09 `a09-project` 完成反向复测，回执见 `e13/A09-REVERSE-TEST-RECEIPT.md`。

## 完整性校验

在解包目录执行：

```bash
sha256sum -c SHA256SUMS
cd data/b09-exchange
sha256sum -c SHA256SUMS
git -C repo fsck --full
git -C repo cat-file -e c1df3fe91dbde25cc466a73278b7c8490151a473^{commit}
git -C repo cat-file -e fd712bafa8403f6073bed6297b4bf999b0b3de98^{commit}
```

本交接包证明输入固定，不证明 A09 已验收。A09 的运行时结果必须另附原始目录和哈希。
