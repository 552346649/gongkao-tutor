# GongkaoTutor

GongkaoTutor 是一个面向 DeepTutor 的公务员与事业单位考试领域包原型。当前版本只展示 2026 年版事业单位分类考试大纲中的 A 类静态演示。

项目把考试规格、资料来源、示例题、结构化反馈和学习任务保存在 JSON 文件中，并通过一个无构建步骤的网页展示。DeepTutor 适配器位于 `adapters/deeptutor/`。

设计 RFC、里程碑、竞品对比和代码审查记录位于 `docs/`。

## 当前范围

- A 类职测与综应示例
- 官方大纲来源登记
- 10 道职测示例题和 1 道综应示例题
- 固定 7 天演示任务
- 结构化职测与综应反馈示例
- 同类再练和隔天复测任务示例
- 本地资料爬取和数据校验脚本

B、C、D、E 类，地方公告适配，商业题库，面试和远端账户暂不在本版本内。

## 本地运行

```bash
python3 scripts/validate_data.py
python3 scripts/serve.py
```

然后打开 `http://127.0.0.1:8000/web/`。

网页不需要模型密钥或远端账户。由于浏览器对 `file://` 的 fetch 有安全限制，推荐通过上面的本地 HTTP 服务器打开页面。

## 抓取公开资料

```bash
python3 scripts/crawl_sources.py --sources data/sources.json
```

爬虫只处理已登记的公开来源。它会遵守 `robots.txt`、超时和限速规则，并把 HTML 或文本快照写入 `data/snapshots/`。资料来源、版权和快照用途仍需要人工核验。

## DeepTutor 适配

`adapters/deeptutor/SKILL.md` 是一个领域 Skill 草案。它规定了 A 类路由、来源核验、题目反馈字段和复测任务格式。当前网页使用静态 JSON，尚未连接 DeepTutor 运行时。

## 仓库结构

```text
adapters/deeptutor/  DeepTutor 领域 Skill
data/                考试规格、来源、示例题、任务和研究快照
docs/                RFC、里程碑、竞品对比、代码审查记录
scripts/             爬虫、数据校验和本地静态服务
tests/               静态演示回归测试
web/                 无构建步骤的网页演示
```

## 设计边界

- 训练反馈不是官方阅卷结果。
- 示例题和解析只用于演示数据结构。
- 代码与题目内容的许可需要分别审查。
- 远端仓库发布不包含在本地 MVP 中。
