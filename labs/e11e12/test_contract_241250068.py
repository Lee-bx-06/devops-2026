"""E11-E12 个人契约与适配测试（学号 241250068）。

每个用例先写独立预期，再验证代码；预期不来自参考实现的计算结果。
覆盖范围：
  1. envelope 的 kind 不符必须拒绝——否则 MDFixer 会消费错类型产物；
  2. artifact URI 是 job 相对路径且带 64 位内容哈希——否则跨任务取产物会串号；
  3. snapshot 支持仓库子目录项目（subdir），且返回原始提交 SHA；
  4. snapshot 对缺少 Makefile 的项目显式拒绝，而不是静默通过；
  5. declarations 支持单目标项目、?= 赋值与 $(VAR) 展开；
  6. scan 接受「-O0 -DMODE=7」这类编译配置（原实现只认三个字面量）；
  7. API 拒绝 data/ 之外的仓库路径；
  8. API 拒绝超过 128 字符的幂等键。
"""
import subprocess
import tempfile
import unittest
from pathlib import Path

import pipeline
import server
from lab import declarations, scan


def make_repo(root: Path, files: dict) -> str:
    """把 files 写成真实 Git 仓库并返回 HEAD SHA。"""
    for name, text in files.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding='utf-8')
    for cmd in (['git', 'init', '-b', 'main'],
                ['git', 'config', 'user.name', 'test'],
                ['git', 'config', 'user.email', 'test@example.invalid'],
                ['git', 'add', '-A'],
                ['git', 'commit', '-m', 'baseline']):
        subprocess.run(cmd, cwd=root, check=True, capture_output=True)
    return subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=root, text=True).strip()


SINGLE_MAKEFILE = (
    "CFLAGS ?= -O0\n"
    "SOURCES = main.c\n"
    "\n"
    "all: app\n"
    "\n"
    "app: main.o\n"
    "\t$(CC) $(CFLAGS) -o $@ main.o\n"
    "\n"
    "main.o: $(SOURCES) config.h\n"
    "\t$(CC) $(CFLAGS) -c main.c -o main.o\n"
    "\n"
    "clean:\n"
    "\trm -f app main.o\n"
)


class Contracts241250068(unittest.TestCase):
    """公共契约：不依赖本机 Docker，只验证拒绝/标识规则。"""

    def report(self):
        return {'schema_version': 'e11e12-1', 'kind': 'incremental-check',
                'commit': 'a' * 40, 'status': 'SUCCEEDED'}

    def test_kind_mismatch_rejected(self):
        # 独立预期：kind 与消费者要求不一致时必须抛 ARTIFACT_TYPE_MISMATCH。
        with self.assertRaises(pipeline.Failure) as ctx:
            pipeline.check_envelope(self.report(), 'a' * 40, 'fixed-md')
        self.assertEqual(ctx.exception.code, 'ARTIFACT_TYPE_MISMATCH')

    def test_artifact_uri_is_job_relative(self):
        # 独立预期：URI 形如 artifact://<job>/<相对 out 的路径>，SHA256 为 64 位，bytes 为真实大小。
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / 'sub').mkdir()
            target = root / 'sub' / 'x.json'
            target.write_text('{}')
            meta = pipeline.artifact(target, root, 'job-1')
            self.assertEqual(meta['uri'], 'artifact://job-1/sub/x.json')
            self.assertEqual(len(meta['sha256']), 64)
            self.assertEqual(meta['bytes'], 2)


class Adapters241250068(unittest.TestCase):
    """本人新增的适配：子目录项目、单目标声明、编译配置。"""

    def test_snapshot_honours_project_subdir(self):
        # 独立预期：项目在 proj/ 子目录时 snapshot 返回 (原提交 SHA, proj 路径)，
        # 且不因仓库根没有 .c 文件而报 UNSUPPORTED_PROJECT。
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            repo = root / 'repo'
            repo.mkdir()
            sha = make_repo(repo, {
                'proj/main.c': '#include "config.h"\nint main(void){return BASE;}\n',
                'proj/config.h': '#define BASE 10\n',
                'proj/Makefile': SINGLE_MAKEFILE,
            })
<<<<<<< HEAD
            got, project = pipeline.snapshot(repo, sha, root/'snap', root/'logs',
                                             profile='E3_SINGLE_SOURCE', subdir='proj')
=======
            got, project = pipeline.snapshot(repo, sha, root / 'snap', root / 'logs', profile='E3_SINGLE_SOURCE', subdir='proj')
>>>>>>> 958b4e378c68abad9defe9743daf32cfedc555fd
            self.assertEqual(got, sha)
            self.assertEqual(project.name, 'proj')
            self.assertTrue((project / 'main.c').is_file())
            self.assertTrue((project / 'Makefile').is_file())

    def test_snapshot_rejects_project_without_makefile(self):
        # 独立预期：子目录里只有源文件、没有 Makefile 时显式拒绝，避免后续静默失败。
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            repo = root / 'repo'
            repo.mkdir()
            sha = make_repo(repo, {'proj/main.c': 'int main(void){return 0;}\n'})
            with self.assertRaises(pipeline.Failure) as ctx:
                pipeline.snapshot(repo, sha, root / 'snap', root / 'logs', 'proj')
            self.assertEqual(ctx.exception.code, 'UNSUPPORTED_PROJECT')

    def test_declarations_single_target_with_question_assignment(self):
        # 输入：E3 形态的 Makefile（单目标 main.o、CFLAGS ?= -O0、SOURCES 变量）。
        # 独立预期：目标图只有 main.o，依赖展开为 config.h + main.c，CFLAGS 取到 -O0。
        with tempfile.TemporaryDirectory() as d:
            project = Path(d)
            (project / 'main.c').write_text('#include "config.h"\n')
            (project / 'config.h').write_text('#define BASE 10\n')
            (project / 'Makefile').write_text(SINGLE_MAKEFILE, encoding='utf-8')
            graph, flags = declarations(project)
            self.assertEqual(graph, {'main.o': ['config.h', 'main.c']})
            self.assertEqual(flags, '-O0')

    def test_scan_accepts_define_flag(self):
        # 输入：main.c 新增 feature.h 引用，但 Makefile 仍只声明 config.h。
        # 独立预期：编译配置 -O0 -DMODE=7 被接受；main.o 实际依赖三元组；
        #           报告给出唯一 MISSING feature.h，且本目标被刷新、无复用。
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            repo = root / 'sample'
            repo.mkdir()
            make_repo(repo, {
                'main.c': ('#include <stdio.h>\n#include "config.h"\n#include "feature.h"\n'
                           'int main(void){printf("%d\\n", BASE + FEATURE + MODE);return 0;}\n'),
                'config.h': '#define BASE 10\n',
                'feature.h': '#define FEATURE 2\n',
                'Makefile': SINGLE_MAKEFILE.replace('CFLAGS ?= -O0',
                                                    'CFLAGS ?= -O0 -DMODE=7'),
            })
            report = scan(repo)
            self.assertEqual(report['actual']['main.o'], ['config.h', 'feature.h', 'main.c'])
            self.assertEqual(
                {(f['type'], f['target'], f['dependency']) for f in report['findings']},
                {('MISSING', 'main.o', 'feature.h')})
            self.assertEqual(report['refreshed'], ['main.o'])
            self.assertEqual(report['reused'], [])


class ApiBoundaries241250068(unittest.TestCase):
    """API 边界：路径与幂等键。"""

    def test_repo_outside_data_rejected(self):
        # 独立预期：repo 不在 /course/data 下时在入队前被拒绝（ValueError → HTTP 400）。
        with tempfile.TemporaryDirectory() as d:
            store = server.Store(Path(d) / 'jobs')
            try:
                with self.assertRaises(ValueError):
                    store.submit({'mode': 'e11-a', 'repo': d, 'base': 'a', 'target': 'b'}, 'k')
            finally:
                store.pool.shutdown()

    def test_oversized_idempotency_key_rejected(self):
        # 独立预期：幂等键超过 128 字符直接拒绝，不进入队列。
        with tempfile.TemporaryDirectory() as d:
            store = server.Store(Path(d) / 'jobs')
            try:
                with self.assertRaises(ValueError):
                    store.submit({'mode': 'e11-a',
                                  'repo': str(pipeline.ROOT / 'data/p'),
                                  'base': 'a', 'target': 'b'}, 'k' * 129)
            finally:
                store.pool.shutdown()


if __name__ == '__main__':
    unittest.main()
