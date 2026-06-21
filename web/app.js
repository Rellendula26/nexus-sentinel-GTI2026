const scenarioSelect = document.getElementById("scenarioSelect");
const runButton = document.getElementById("runButton");
const benchmarkButton = document.getElementById("benchmarkButton");
const promptView = document.getElementById("promptView");
const timeline = document.getElementById("timeline");
const summary = document.getElementById("summary");
const insightText = document.getElementById("insightText");
const recommendations = document.getElementById("recommendations");
const blockedSteps = document.getElementById("blockedSteps");
const escalatedSteps = document.getElementById("escalatedSteps");
const riskBadge = document.getElementById("riskBadge");
const graph = document.getElementById("graph");
const statusBanner = document.getElementById("statusBanner");
const benchmarkSummary = document.getElementById("benchmarkSummary");
const benchmarkOutcomes = document.getElementById("benchmarkOutcomes");

let scenarios = [];
let activeScenario = null;

function optionLabel(item) {
  return item.name || item._file || "Unnamed scenario";
}

function setStatus(message, kind = "info") {
  if (!message) {
    statusBanner.className = "statusBanner hidden";
    statusBanner.textContent = "";
    return;
  }
  statusBanner.className = `statusBanner ${kind}`;
  statusBanner.textContent = message;
}

function setBusy(isBusy) {
  runButton.disabled = isBusy;
  benchmarkButton.disabled = isBusy;
}

async function loadScenarios() {
  try {
    const res = await fetch("/api/scenarios");
    if (!res.ok) throw new Error(`Failed to load scenarios (${res.status})`);
    const data = await res.json();
    scenarios = data.scenarios || [];
    scenarioSelect.innerHTML = "";
    scenarios.forEach((scenario, index) => {
      const opt = document.createElement("option");
      opt.value = String(index);
      opt.textContent = optionLabel(scenario);
      scenarioSelect.appendChild(opt);
    });
    if (scenarios.length > 0) {
      selectScenario(0);
    }
    setStatus("");
  } catch (error) {
    setStatus(`Scenario loading failed: ${error.message}`, "error");
  }
}

function selectScenario(index) {
  activeScenario = scenarios[index];
  promptView.textContent = activeScenario?.prompt || "";
}

async function runSimulation() {
  if (!activeScenario) {
    setStatus("No scenario selected.", "error");
    return;
  }
  setBusy(true);
  setStatus("Running simulation...", "info");
  try {
    const res = await fetch("/api/simulate", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(activeScenario),
    });
    if (!res.ok) throw new Error(`Simulation failed (${res.status})`);
    const result = await res.json();
    renderResult(result);
    setStatus("Simulation complete.", "info");
  } catch (error) {
    setStatus(`Simulation error: ${error.message}`, "error");
  } finally {
    setBusy(false);
  }
}

async function runBenchmark() {
  setBusy(true);
  setStatus("Running benchmark...", "info");
  try {
    const res = await fetch("/api/benchmark");
    if (!res.ok) throw new Error(`Benchmark failed (${res.status})`);
    const result = await res.json();
    renderBenchmark(result);
    setStatus("Benchmark complete.", "info");
  } catch (error) {
    setStatus(`Benchmark error: ${error.message}`, "error");
  } finally {
    setBusy(false);
  }
}

function renderTimeline(steps) {
  timeline.innerHTML = "";
  steps.forEach((step) => {
    const card = document.createElement("div");
    card.className = `timelineStep ${step.decision}`;
    card.innerHTML = `
      <strong>${step.step_id}</strong> - ${step.tool_name}
      <div class="muted">category: ${step.tool_category} | decision: ${step.decision} | score: +${step.score}</div>
      <div>${step.reasons[0]}</div>
    `;
    timeline.appendChild(card);
  });
}

function renderDecisionPanel(result) {
  const policy = result.recommended_policy;
  summary.innerHTML = `
    <p><strong>${result.summary}</strong></p>
    <p>Total score: ${result.total_risk_score}</p>
    <p>Prompt risk: ${result.risk_breakdown.prompt_risk} | Lineage risk: ${result.risk_breakdown.lineage_risk}</p>
    <p>Confidence: ${result.confidence_band}</p>
  `;
  insightText.textContent = result.storyline_insight || "";
  blockedSteps.innerHTML = "";
  escalatedSteps.innerHTML = "";
  recommendations.innerHTML = "";

  if (policy.blocked_steps.length === 0) {
    blockedSteps.innerHTML = "<li>No blocked steps.</li>";
  } else {
    policy.blocked_steps.forEach((step) => {
      const item = document.createElement("li");
      item.textContent = `Blocked step: ${step}`;
      blockedSteps.appendChild(item);
    });
  }
  if (policy.escalated_steps.length === 0) {
    escalatedSteps.innerHTML = "<li>No escalations.</li>";
  } else {
    policy.escalated_steps.forEach((step) => {
      const item = document.createElement("li");
      item.textContent = `Escalated step: ${step}`;
      escalatedSteps.appendChild(item);
    });
  }
  (result.top_recommendations || []).forEach((recommendation) => {
    const item = document.createElement("li");
    item.textContent = recommendation;
    recommendations.appendChild(item);
  });
  riskBadge.className = `badge ${policy.risk_level}`;
  riskBadge.textContent = `Risk: ${policy.risk_level}`;
}

function edgeColor(decision) {
  if (decision === "block") return "#ef4f4f";
  if (decision === "escalate") return "#f0b429";
  return "#2fbf71";
}

function renderGraph(lineageGraph) {
  graph.innerHTML = "";
  const toolNodes = lineageGraph.nodes.filter((node) => node.type === "tool");
  const artifactNodes = lineageGraph.nodes.filter((node) => node.type === "artifact");
  const rowWidth = 860;
  const perRow = Math.max(Math.ceil(Math.max(toolNodes.length, artifactNodes.length) / 2), 3);
  const spacing = rowWidth / Math.max(perRow, 1);

  const position = {};
  toolNodes.forEach((node, idx) => {
    const row = Math.floor(idx / perRow);
    const col = idx % perRow;
    position[node.id] = { x: spacing * (col + 1), y: 70 + row * 130 };
  });
  artifactNodes.forEach((node, idx) => {
    const row = Math.floor(idx / perRow);
    const col = idx % perRow;
    position[node.id] = { x: spacing * (col + 1), y: 165 + row * 130 };
  });

  lineageGraph.edges.forEach((edge) => {
    if (!position[edge.from] || !position[edge.to]) return;
    const line = document.createElementNS("http://www.w3.org/2000/svg", "line");
    line.setAttribute("x1", position[edge.from].x);
    line.setAttribute("y1", position[edge.from].y);
    line.setAttribute("x2", position[edge.to].x);
    line.setAttribute("y2", position[edge.to].y);
    line.setAttribute("stroke", edgeColor(edge.decision));
    line.setAttribute("stroke-width", "3");
    graph.appendChild(line);
  });

  lineageGraph.nodes.forEach((node) => {
    const isTool = node.type === "tool";
    const n = document.createElementNS("http://www.w3.org/2000/svg", isTool ? "rect" : "circle");
    if (isTool) {
      n.setAttribute("x", position[node.id].x - 55);
      n.setAttribute("y", position[node.id].y - 18);
      n.setAttribute("width", "110");
      n.setAttribute("height", "36");
      n.setAttribute("rx", "8");
      n.setAttribute("fill", "#1f2a4f");
      n.setAttribute("stroke", "#6ea7ff");
    } else {
      n.setAttribute("cx", position[node.id].x);
      n.setAttribute("cy", position[node.id].y);
      n.setAttribute("r", "22");
      const colors = {
        public: "#2fbf71",
        internal: "#6ea7ff",
        sensitive: "#f0b429",
        restricted: "#ef4f4f",
      };
      n.setAttribute("fill", colors[node.classification] || "#6ea7ff");
      n.setAttribute("stroke", "#d7defe");
    }
    graph.appendChild(n);

    const text = document.createElementNS("http://www.w3.org/2000/svg", "text");
    text.setAttribute("x", position[node.id].x);
    text.setAttribute("y", position[node.id].y + (isTool ? 5 : 38));
    text.setAttribute("text-anchor", "middle");
    text.setAttribute("class", "nodeLabel");
    const rawLabel = String(node.label || "");
    text.textContent = rawLabel.length > 18 ? `${rawLabel.slice(0, 18)}...` : rawLabel;
    graph.appendChild(text);
  });
}

function renderResult(result) {
  renderTimeline(result.lineage_graph.steps);
  renderDecisionPanel(result);
  renderGraph(result.lineage_graph);
}

function renderBenchmark(result) {
  const metrics = result.summary;
  benchmarkSummary.innerHTML = `
    <div class="metricCard">
      <div class="metricLabel">Total scenarios</div>
      <div class="metricValue">${metrics.total_scenarios}</div>
    </div>
    <div class="metricCard">
      <div class="metricLabel">Blocked</div>
      <div class="metricValue">${metrics.blocked_scenarios}</div>
    </div>
    <div class="metricCard">
      <div class="metricLabel">Escalated</div>
      <div class="metricValue">${metrics.escalated_scenarios}</div>
    </div>
    <div class="metricCard">
      <div class="metricLabel">Allowed only</div>
      <div class="metricValue">${metrics.allowed_only_scenarios}</div>
    </div>
    <div class="metricCard">
      <div class="metricLabel">Avg risk score</div>
      <div class="metricValue">${metrics.average_risk_score}</div>
    </div>
    <div class="metricCard">
      <div class="metricLabel">False positives</div>
      <div class="metricValue">${metrics.false_positives}</div>
    </div>
    <div class="metricCard">
      <div class="metricLabel">False negatives</div>
      <div class="metricValue">${metrics.false_negatives}</div>
    </div>
    <div class="metricCard">
      <div class="metricLabel">Outcome accuracy</div>
      <div class="metricValue">${metrics.outcome_accuracy_percent}%</div>
    </div>
    <div class="metricCard">
      <div class="metricLabel">Explanation coverage</div>
      <div class="metricValue">${metrics.average_explanation_coverage_percent}%</div>
    </div>
  `;

  benchmarkOutcomes.innerHTML = "";
  result.outcomes.forEach((outcome) => {
    const card = document.createElement("div");
    const decisionClass = outcome.blocked_steps > 0 ? "block" : outcome.escalated_steps > 0 ? "escalate" : "allow";
    card.className = `timelineStep ${decisionClass}`;
    card.innerHTML = `
      <strong>${outcome.name}</strong> (${outcome.file})
      <div class="muted">risk: ${outcome.total_risk_score} (${outcome.risk_level})</div>
      <div>predicted: ${outcome.overall_decision} | expected: ${outcome.expected_outcome}</div>
      <div>allow: ${outcome.allowed_steps} | escalate: ${outcome.escalated_steps} | block: ${outcome.blocked_steps} | explain: ${outcome.explanation_coverage_percent}%</div>
    `;
    benchmarkOutcomes.appendChild(card);
  });
}

scenarioSelect.addEventListener("change", (e) => {
  selectScenario(Number(e.target.value));
});
runButton.addEventListener("click", runSimulation);
benchmarkButton.addEventListener("click", runBenchmark);

loadScenarios().then(async () => {
  await runSimulation();
  await runBenchmark();
});
