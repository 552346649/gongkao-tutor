const DATA_ROOT = "../data";

async function loadJson(path) {
  const response = await fetch(`${DATA_ROOT}/${path}`);
  if (!response.ok) throw new Error(`${path}: ${response.status}`);
  return response.json();
}

function el(id) { return document.getElementById(id); }
function safe(value) {
  return String(value ?? "").replace(/[&<>'"]/g, (character) => ({"&":"&amp;","<":"&lt;",">":"&gt;","'":"&#39;",'"':"&quot;"}[character]));
}

function renderSources(payload, snapshotPayload) {
  const sources = payload.sources || [];
  const snapshots = new Map((snapshotPayload.snapshots || []).map((item) => [item.source_id, item]));
  el("source-count").textContent = sources.length;
  el("sources").innerHTML = sources.map((source) => {
    const snapshot = snapshots.get(source.id);
    const snapshotText = snapshot ? ` · 快照 ${safe(snapshot.sha256.slice(0, 12))} · ${safe(snapshot.fetched_at)}` : " · 尚未抓取";
    return `<div class="source-item"><a href="${safe(source.url)}" target="_blank" rel="noreferrer">${safe(source.title)}</a><div class="source-meta">${safe(source.publisher)} · ${safe(source.published_at || "日期待核验")} · ${safe(source.kind)}</div><div class="source-meta">记录 ID：${safe(source.id)}${snapshotText}</div></div>`;
  }).join("");
}

function renderPlan(payload) {
  const plan = payload.tasks || [];
  el("task-count").textContent = plan.length;
  el("plan").innerHTML = plan.map((day) => `<li class="task"><div><strong>第 ${safe(day.day)} 天 · ${safe(day.title)}</strong><span class="muted">${(day.items || []).map(safe).join(" · ")}</span></div></li>`).join("");
}

function renderQuestions(payload, subjectivePayload) {
  const questions = payload.questions || [];
  const subjective = (subjectivePayload.examples || [])[0] || {};
  el("question-count").textContent = questions.length + (subjective.id ? 1 : 0);
  el("questions").innerHTML = questions.map((q) => `<div class="question-card"><span class="question-type">职测 · ${safe(q.module)}</span><strong>${safe(q.id)}</strong><span class="muted">${safe(q.prompt)}</span></div>`).join("") + (subjective.id ? `<div class="question-card"><span class="question-type">综应 · ${safe(subjective.module)}</span><strong>${safe(subjective.id)}</strong><span class="muted">${safe(subjective.prompt)}</span></div>` : "");
}

function renderObjectiveFeedback(payload) {
  const question = (payload.questions || [])[0] || {};
  const feedback = question.feedback || {};
  const rows = [
    ["参考答案", feedback.answer || question.answer],
    ["知识点", feedback.knowledge_point],
    ["错误原因", feedback.error_reason],
    ["下一次练习", feedback.next_practice],
  ];
  el("objective-feedback").innerHTML = rows.map(([label, value]) => `<div class="feedback-row"><strong>${safe(label)}</strong><span>${safe(value || "—")}</span></div>`).join("");
}

function renderFeedback(payload) {
  const example = (payload.examples || [])[0] || {};
  const feedback = example.feedback || {};
  const rows = [
    ["题干要求", (feedback.task_requirements || []).join("；")],
    ["材料证据", (feedback.material_evidence || []).map((item) => `${item.answer_fragment}（${item.evidence_ids.join("、")}）`).join("；")],
    ["覆盖状态", feedback.coverage_status],
    ["待改写句子", feedback.rewrite_prompt],
  ];
  el("feedback").innerHTML = rows.map(([label, value]) => `<div class="feedback-row"><strong>${safe(label)}</strong><span class="${label === "材料证据" ? "evidence" : ""}">${safe(value || "—")}</span></div>`).join("");
  const followups = feedback.followups || [
    {kind: "同类再练", when: "当前会话", reason: "巩固观点归纳题型"},
    {kind: "隔天复测", when: "+1 天", reason: "检查是否形成稳定掌握"},
  ];
  el("followups").innerHTML = followups.map((item) => `<div class="followup"><strong>${safe(item.kind)}</strong><span class="muted">${safe(item.when)} · ${safe(item.reason)}</span></div>`).join("");
}

async function main() {
  try {
    const [examPayload, sources, snapshots, questions, plan, feedback] = await Promise.all([
      loadJson("exam_specs.json"),
      loadJson("sources.json"),
      loadJson("snapshots/index.json"),
      loadJson("questions.json"),
      loadJson("demo_tasks.json"),
      loadJson("subjective_examples.json"),
    ]);
    const exam = (examPayload.specs || [])[0];
    el("exam-name").textContent = exam.name;
    el("exam-summary").textContent = `${exam.exam_family} · ${exam.routing_note}`;
    el("exam-year").textContent = exam.year;
    el("exam-category").textContent = `${exam.category}类`;
    renderSources(sources, snapshots);
    renderPlan(plan);
    renderQuestions(questions, feedback);
    renderObjectiveFeedback(questions);
    renderFeedback(feedback);
    el("load-status").textContent = "本地数据已加载";
  } catch (error) {
    el("load-status").textContent = "数据加载失败";
    console.error(error);
  }
}

main();
