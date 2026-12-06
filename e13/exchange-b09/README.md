# B09 E13 反向执行交换包

本项目从 B09 原 target `1829fa2593ab209f53beecc0f781f1b5e0ab5a9f` 演进为两个合法的 `course` profile 双源提交：base `c1df3fe91dbde25cc466a73278b7c8490151a473`，target `fd712bafa8403f6073bed6297b4bf999b0b3de98`。target 故意漏声明 `feature.h`，保留增量发现与修复价值；程序输出仍为 `12`。

## 放置方式

将本目录放到执行方仓库的 `data/b09-exchange/`，然后执行：

```bash
git clone data/b09-exchange/b09-project.bundle data/b09-exchange/repo
git -C data/b09-exchange/repo cat-file -e c1df3fe91dbde25cc466a73278b7c8490151a473^{commit}
git -C data/b09-exchange/repo cat-file -e fd712bafa8403f6073bed6297b4bf999b0b3de98^{commit}
python3 run_e11e12.py run \
  --request data/b09-exchange/request-e11-a.json \
  --out work/a09-b09-exchange-e11-a-01
python3 run_e11e12.py run \
  --request data/b09-exchange/request-e12.json \
  --out work/a09-b09-exchange-e12-01
```

请求文件已经固定为上述 base/target，无需再改 SHA。

## 回执要求

返回每轮 job_id/trace_id、报告 SHA-256、五阶段状态、镜像 ID、C1–C8 结论、执行人和时间。失败时返回真实错误码，不得把 `UNSUPPORTED_PROJECT` 或网络超时写成通过。
