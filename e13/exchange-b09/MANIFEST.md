# B09 exchange manifest

| 项目 | 固定值 |
| --- | --- |
| course 双源 base | `c1df3fe91dbde25cc466a73278b7c8490151a473` |
| course 双源 target（漏声明 feature.h） | `fd712bafa8403f6073bed6297b4bf999b0b3de98` |
| 原 B09 target 祖先 | `1829fa2593ab209f53beecc0f781f1b5e0ab5a9f` |
| profile | `course` |
| 预期输出 | `12` |
| 项目格式 | `main.c` + `helper.c` + `config.h` + `feature.h` + `helper.h` + GNU Make |
| 候选 Dockerfile | `candidate.Dockerfile` |

解包后，`b09-project.bundle` 可解析上述两个提交。请求文件中的仓库定位为 `/course/data/b09-exchange/repo`，执行方应按 README 把包放到该路径。
