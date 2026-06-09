const attractionForm = document.getElementById("attractionForm");
const knowledgeForm = document.getElementById("knowledgeForm");
const adminAttractionList = document.getElementById("adminAttractionList");
const adminKnowledgeList = document.getElementById("adminKnowledgeList");

async function fetchJson(url, options = {}) {
  const response = await fetch(url, options);
  if (!response.ok) {
    const error = await response.json().catch(() => ({}));
    throw new Error(error.error || response.statusText);
  }
  return response.json();
}

function renderAdminAttractions(items) {
  adminAttractionList.innerHTML = items.map(item => `
    <div class="admin-card">
      <h3>${item.name}</h3>
      <p>${item.description}</p>
      <p class="badge">${item.highlights.join("、")}</p>
      <button onclick="deleteAttraction(${item.id})">删除景点</button>
    </div>
  `).join("");
}

function renderAdminKnowledge(items) {
  adminKnowledgeList.innerHTML = items.map(item => `
    <div class="admin-card">
      <h3>${item.question}</h3>
      <p>${item.answer}</p>
      <button onclick="deleteKnowledge(${item.id})">删除条目</button>
    </div>
  `).join("");
}

async function loadAdminData() {
  const [attractions, knowledge] = await Promise.all([
    fetchJson("/api/attractions"),
    fetchJson("/api/knowledge")
  ]);
  renderAdminAttractions(attractions);
  renderAdminKnowledge(knowledge);
}

async function deleteAttraction(id) {
  if (!confirm("确认删除此景点吗？")) return;
  await fetchJson(`/api/attractions/${id}`, { method: "DELETE" });
  loadAdminData();
}

async function deleteKnowledge(id) {
  if (!confirm("确认删除此知识库条目吗？")) return;
  await fetchJson(`/api/knowledge/${id}`, { method: "DELETE" });
  loadAdminData();
}

attractionForm.addEventListener("submit", async event => {
  event.preventDefault();
  const formData = new FormData(attractionForm);
  const payload = {
    name: formData.get("name").trim(),
    description: formData.get("description").trim(),
    highlights: formData.get("highlights").split(",").map(tag => tag.trim()).filter(Boolean),
    duration_minutes: Number(formData.get("duration_minutes")) || 60
  };
  try {
    await fetchJson("/api/attractions", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload)
    });
    attractionForm.reset();
    loadAdminData();
    alert("景点保存成功");
  } catch (err) {
    alert(`保存失败：${err.message}`);
  }
});

knowledgeForm.addEventListener("submit", async event => {
  event.preventDefault();
  const formData = new FormData(knowledgeForm);
  const payload = {
    question: formData.get("question").trim(),
    answer: formData.get("answer").trim()
  };
  try {
    await fetchJson("/api/knowledge", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload)
    });
    knowledgeForm.reset();
    loadAdminData();
    alert("知识库条目保存成功");
  } catch (err) {
    alert(`保存失败：${err.message}`);
  }
});

window.deleteAttraction = deleteAttraction;
window.deleteKnowledge = deleteKnowledge;
loadAdminData();
