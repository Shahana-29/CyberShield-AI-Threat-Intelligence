const $ = (id) => document.getElementById(id);
let selectedType = "message";

function escapeText(value) {
  return String(value).replace(/[&<>"']/g, c => ({
    "&":"&amp;", "<":"&lt;", ">":"&gt;", '"':"&quot;", "'":"&#039;"
  }[c]));
}

function setView(name) {
  document.querySelectorAll(".view").forEach(v => v.classList.remove("active"));
  document.querySelectorAll(".nav-item").forEach(v => v.classList.remove("active"));
  $(name + "View").classList.add("active");
  document.querySelector(`[data-view="${name}"]`).classList.add("active");
  $("pageName").textContent = name === "scanner" ? "Threat scanner" : name === "history" ? "Scan history" : "AI assistant";
  if (name === "history") loadHistory();
}

document.querySelectorAll(".nav-item").forEach(btn => btn.addEventListener("click", () => setView(btn.dataset.view)));
document.querySelectorAll(".type-tab").forEach(btn => btn.addEventListener("click", () => {
  document.querySelectorAll(".type-tab").forEach(t => t.classList.remove("active"));
  btn.classList.add("active");
  selectedType = btn.dataset.type;
  $("contentInput").placeholder = selectedType === "url" ? "Paste a URL or domain to inspect..." : selectedType === "email" ? "Paste the email subject and body..." : "Paste a suspicious message here...";
}));
$("todayLabel").textContent = new Intl.DateTimeFormat(undefined,{month:"short",day:"2-digit",year:"numeric"}).format(new Date());
$("contentInput").addEventListener("input", () => $("charCount").textContent = `${$("contentInput").value.length.toLocaleString()} / 12,000`);
$("clearButton").addEventListener("click", () => {
  $("contentInput").value = "";
  $("charCount").textContent = "0 / 12,000";
  $("resultPanel").classList.add("hidden");
});

$("scanButton").addEventListener("click", async () => {
  const content = $("contentInput").value.trim();
  if (!content) { alert("Enter content to analyze."); return; }
  const btn = $("scanButton");
  btn.disabled = true; btn.textContent = "Analyzing...";
  const panel = $("resultPanel"); panel.classList.remove("hidden"); panel.textContent = "Analyzing submitted content...";
  try {
    const response = await fetch("/api/analyze", {
      method:"POST", headers:{"Content-Type":"application/json"},
      body:JSON.stringify({content,scan_type:selectedType})
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.error || "Analysis failed");
    const cls = data.risk.toLowerCase();
    panel.innerHTML = `
      <div class="result-head"><h3>Analysis report</h3><span class="risk-pill risk-${cls}">${escapeText(data.risk)} RISK</span></div>
      <div class="score-row"><span class="score-number">${data.score}</span><span class="score-caption">/ 100 risk indicator score</span></div>
      <div class="score-track"><div class="score-fill ${cls}" style="width:${data.score}%"></div></div>
      <p class="result-summary">${escapeText(data.summary)}</p>
      <b style="font-size:10px">DETECTION INDICATORS</b>
      ${data.indicators.map(item => `<div class="indicator"><b>${escapeText(item.title)}</b><p>${escapeText(item.detail)}</p></div>`).join("")}
      ${data.urls.length ? `<div class="indicator"><b>URLS EXTRACTED</b><p>${data.urls.map(u=>escapeText(u.host)).join(", ")}</p></div>` : ""}
      <p class="disclaimer">${escapeText(data.disclaimer)}</p>`;
    $("scanCount").textContent = "Updated";
  } catch (err) {
    panel.textContent = "Error: " + err.message;
  } finally {
    btn.disabled = false; btn.innerHTML = "<span>⌕</span> Analyze threat <b>→</b>";
  }
});

async function loadHistory() {
  const box = $("historyList"); box.innerHTML = '<div class="empty-state">Loading scan history...</div>';
  try {
    const res = await fetch("/api/history"); const data = await res.json();
    $("scanCount").textContent = data.scans.length;
    if (!data.scans.length) { box.innerHTML = '<div class="empty-state">No scans yet. Run your first analysis to see it here.</div>'; return; }
    box.innerHTML = data.scans.map(scan => `
      <div class="history-row">
        <div class="history-content"><b>${escapeText(scan.content.slice(0,100))}</b><small>#${scan.id} · ${escapeText(scan.scan_type.toUpperCase())}</small></div>
        <span class="risk-pill risk-${scan.risk.toLowerCase()}">${escapeText(scan.risk)}</span>
        <span class="history-score">${scan.score}/100</span>
        <button class="delete-btn" data-delete="${scan.id}" title="Delete scan">×</button>
      </div>`).join("");
    box.querySelectorAll("[data-delete]").forEach(btn => btn.addEventListener("click", async () => {
      await fetch("/api/history/" + btn.dataset.delete,{method:"DELETE"}); loadHistory();
    }));
  } catch { box.innerHTML = '<div class="empty-state">Could not load history.</div>'; }
}
$("refreshHistory").addEventListener("click", loadHistory);

$("askButton").addEventListener("click", async () => {
  const question = $("questionInput").value.trim();
  if (!question) return;
  const answer = $("assistantAnswer"), btn = $("askButton");
  btn.disabled = true; answer.textContent = "Thinking...";
  try {
    const res = await fetch("/api/assistant",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({question})});
    const data = await res.json();
    if (!res.ok) throw new Error(data.error || "Request failed");
    answer.textContent = data.answer;
  } catch(e) { answer.textContent = "Error: " + e.message; }
  finally { btn.disabled = false; }
});
