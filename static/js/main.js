const chatList = document.getElementById("chatList");
const chatInput = document.getElementById("chatInput");
const sendChatButton = document.getElementById("sendChatButton");
const answerBlock = document.getElementById("answerBlock");
const attractionList = document.getElementById("attractionList");
const routeList = document.getElementById("routeList");
const knowledgeList = document.getElementById("knowledgeList");

const chatMessages = [
  { role: "ai", content: "您好，我是 A5 景区数字人，欢迎与我对话，您可以问我景区服务、路线推荐等问题。" }
];

async function fetchJson(url, options = {}) {
  const response = await fetch(url, options);
  if (!response.ok) {
    const error = await response.json().catch(() => ({}));
    throw new Error(error.error || response.statusText);
  }
  return response.json();
}

function renderChat() {
  chatList.innerHTML = chatMessages.map(message => `
    <div class="chat-message ${message.role === 'user' ? 'message-user' : 'message-ai'}">
      <div class="message-role">${message.role === 'user' ? '您' : '数字人'}</div>
      <div class="message-content">${message.content}</div>
    </div>
  `).join("");
  chatList.scrollTop = chatList.scrollHeight;
}

function appendChatMessage(role, content) {
  chatMessages.push({ role, content });
  renderChat();
}

function renderAttractions(items) {
  attractionList.innerHTML = items.map(item => `
    <div class="attraction-card">
      <h3>${item.name}</h3>
      <p>${item.description}</p>
      <p class="badge">推荐时长：${item.duration_minutes} 分钟</p>
      <p>${item.highlights.map(tag => `<span class="badge">${tag}</span>`).join(" ")}</p>
    </div>
  `).join("");
}

function renderRoutes(items) {
  routeList.innerHTML = items.map(item => `
    <div class="route-card">
      <h3>${item.name}</h3>
      <p>${item.description}</p>
      <p class="badge">总时长：${item.total_minutes} 分钟</p>
      <p>包含：${item.items.join("、")}</p>
    </div>
  `).join("");
}

function renderKnowledge(items) {
  knowledgeList.innerHTML = items.map(item => `
    <div class="knowledge-card">
      <h3>${item.question}</h3>
      <p>${item.answer}</p>
    </div>
  `).join("");
}

async function loadData() {
  try {
    const [attractions, routes, knowledge] = await Promise.all([
      fetchJson("/api/attractions"),
      fetchJson("/api/routes"),
      fetchJson("/api/knowledge")
    ]);
    renderAttractions(attractions);
    renderRoutes(routes);
    renderKnowledge(knowledge);
  } catch (err) {
    answerBlock.classList.remove("hidden");
    answerBlock.innerHTML = `<p>加载数据失败：${err.message}</p>`;
  }
}

async function sendChatMessage() {
  const message = chatInput.value.trim();
  if (!message) {
    answerBlock.classList.remove("hidden");
    answerBlock.textContent = "请输入对话内容后再发送。";
    return;
  }
  appendChatMessage("user", message);
  chatInput.value = "";
  answerBlock.classList.add("hidden");

  try {
    const result = await fetchJson("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message })
    });
    appendChatMessage("ai", result.reply);
  } catch (err) {
    answerBlock.classList.remove("hidden");
    answerBlock.textContent = `对话失败：${err.message}`;
  }
}

sendChatButton.addEventListener("click", sendChatMessage);
chatInput.addEventListener("keydown", event => {
  if (event.key === "Enter" && !event.shiftKey) {
    event.preventDefault();
    sendChatMessage();
  }
});

renderChat();
loadData();
