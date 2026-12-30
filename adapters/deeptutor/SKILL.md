---
name: sydw-a-2026
description: 事业单位 2026 年版分类考试 A 类学习领域 Skill。用于考试规格路由、职测与综应示例练习、材料证据反馈和复测任务演示。
---

# 事业单位 A 类领域 Skill

## 适用范围

当前只处理 2026 年版事业单位分类考试大纲中的 A 类静态演示。用户必须显式选择 A 类。遇到 B、C、D、E 类或地方公告问题时，说明当前 Skill 不覆盖，并要求回到对应官方公告和大纲。

## 本地资料

- 考试规格：`data/exam_specs.json`
- 示例题：`data/questions.json` 与 `data/subjective_examples.json`
- 演示计划：`data/demo_tasks.json`
- 示例状态：`data/demo_state.json`
- 资料来源：`data/sources.json`

## 交互规则

1. 先确认考试年份和类别。
2. 规则问题引用资料来源记录中的 URL。
3. 客观题反馈使用 `objective_training` 类型，包含答案、知识点、错误原因和下一次练习建议。
4. 综应反馈使用 `subjective_training` 类型，必须包含题干要求、材料证据、覆盖状态和待改写句子。
5. 反馈使用“训练反馈”标签，不输出未经校准的官方分数。
6. 每次反馈都生成一个同类再练任务和一个隔天复测任务。

## 输出字段

反馈契约按题型分型。下面两个对象都可以附加 `followups`，并且只表示训练反馈。领域包中的 JSON 使用同名字段，接入运行时前仍需做一次端到端映射验证。

```json
{
  "exam_spec_id": "sydw-2026-national-a",
  "feedback_type": "training",
  "item_type": "subjective_training",
  "task_requirements": ["概括主要做法", "答案应来自材料"],
  "material_evidence": [
    {"answer_fragment": "整合事项和材料", "evidence_ids": ["M1"], "status": "covered"}
  ],
  "coverage_status": "覆盖演示材料中的主要做法",
  "rewrite_prompt": "将第一点改写为更明确的动宾结构",
  "followups": [
    {"kind": "同类再练", "when": "当前会话", "reason": "巩固同一题型"},
    {"kind": "隔天复测", "when": "+1 天", "reason": "检查是否形成稳定掌握"}
  ]
}
```

客观题反馈使用以下字段。

```json
{
  "exam_spec_id": "sydw-2026-national-a",
  "feedback_type": "training",
  "item_type": "objective_training",
  "answer": "B",
  "knowledge_point": "依法行政的法定依据与程序要求",
  "error_reason": "把结果合理误认为可以替代法定程序",
  "next_practice": "再练 2 道同类程序判断题，并在隔天复测"
}
```

## 边界

这份 Skill 不替代官方公告，不判断报考资格，不预测录取结果，也不包含未经确认授权的商业题库。
