# MVP 代码审查记录

## 审查范围

本次审查覆盖静态网页、领域 JSON、DeepTutor Skill、来源爬虫、数据校验脚本和本地测试。审查对象是 `feat/mvp-static-demo` 分支上的受控 A 类静态演示。

## 已修复问题

- DeepTutor Skill 的 `exam_spec_id` 与领域包统一为 `sydw-2026-national-a`。
- Skill 将客观题和综应反馈分型，并补齐客观题答案、知识点、错误原因和下一次练习字段。
- 反馈 JSON 增加 `exam_spec_id`、`feedback_type` 和 `item_type`，并由数据校验脚本检查。
- 网页从 JSON 读取综应题目、客观题反馈和复测任务，不再拼接固定题干。
- README 改为使用本地 HTTP 服务启动，避免 `file://` 的 fetch 限制。
- 爬虫 dry-run 不写入索引或错误文件。
- robots.txt 不可用或拒绝时默认停止抓取，并记录状态。
- 爬虫限制响应大小和文本类内容类型，避免把二进制文件当作 HTML 快照。
- 快照索引校验文件路径和 SHA-256，来源页面不覆盖已有同名快照。
- `.gitignore` 不再排除可审阅的研究快照。
- DeepTutor README 和 `kaogong-school` 仓库页面的来源类型与快照 URL 对齐。

## 验收命令

```bash
python3 scripts/validate_data.py
python3 -m unittest discover -s tests -v
node --check web/app.js
python3 scripts/crawl_sources.py --sources data/sources.json --dry-run --limit 2
```

预期结果是数据校验通过、5 个静态演示测试通过、JavaScript 语法检查通过，dry-run 只输出待抓取来源而不改写快照索引。

## 审查结论

在“维护者审阅用的 A 类静态演示”范围内通过。反馈字段已与 Skill 示例对齐，真实 DeepTutor 运行时仍需做端到端映射验证。dry-run 已纳入回归测试，robots、限速、超时和快照不覆盖行为仍主要依赖实现级模拟检查。终端用户走查、教研盲评和内容许可审计仍属于后续里程碑。
