let sessionId = null;
const apiBaseUrl = (window.APP_CONFIG?.API_BASE_URL || "").replace(/\/+$/, "");

const messages = document.querySelector("#messages");
const status = document.querySelector("#status");
const trace = document.querySelector("#trace");
const traceList = document.querySelector("#traceList");
const plansView = document.querySelector("#plansView");
const logsView = document.querySelector("#logsView");
const movieScreen = document.querySelector("#movieScreen");
const plansScreen = document.querySelector("#plansScreen");
const cinemaNav = document.querySelector("#cinemaNav");
const plansNav = document.querySelector("#plansNav");
const chatForm = document.querySelector("#chatForm");
const messageInput = document.querySelector("#message");
const sendButton = chatForm.querySelector('button[type="submit"]');

function openCurtains() {
  const entrance = document.querySelector("#curtainEntrance");
  if (!entrance) return;

  const finishOpening = () => {
    document.body.classList.add("curtains-open");
    entrance.addEventListener("transitionend", () => {
      document.body.classList.add("curtains-done");
      entrance.remove();
    }, { once: true });
    window.setTimeout(() => {
      if (entrance.isConnected) {
        document.body.classList.add("curtains-done");
        entrance.remove();
      }
    }, 1900);
  };

  if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
    document.body.classList.add("curtains-open", "curtains-done");
    entrance.remove();
    return;
  }

  window.requestAnimationFrame(() => window.requestAnimationFrame(finishOpening));
}

function showView(view) {
  const showPlans = view === "plans";
  movieScreen.classList.toggle("hidden", showPlans);
  plansScreen.classList.toggle("hidden", !showPlans);
  movieScreen.setAttribute("aria-hidden", String(showPlans));
  plansScreen.setAttribute("aria-hidden", String(!showPlans));
  cinemaNav.classList.toggle("active", !showPlans);
  plansNav.classList.toggle("active", showPlans);
  cinemaNav.setAttribute("aria-selected", String(!showPlans));
  plansNav.setAttribute("aria-selected", String(showPlans));
  if (showPlans) {
    plansScreen.scrollIntoView({ behavior: "smooth", block: "nearest" });
  }
}

function selectPlanTab(name) {
  const showPlans = name === "plans";
  document.querySelectorAll(".tab").forEach((tab) => {
    const active = tab.dataset.tab === name;
    tab.classList.toggle("active", active);
    tab.setAttribute("aria-selected", String(active));
  });
  plansView.classList.toggle("hidden", !showPlans);
  logsView.classList.toggle("hidden", showPlans);
}

function addMessage(text, who) {
  const row = document.createElement("div");
  row.className = `message-row ${who === "user" ? "user-row" : "bot-row"}`;

  const mark = document.createElement("span");
  mark.className = "speaker-mark";
  mark.setAttribute("aria-hidden", "true");
  mark.textContent = who === "user" ? "나" : "동";

  const content = document.createElement("div");
  const message = document.createElement("div");
  message.className = `message ${who}`;
  message.textContent = text;
  const time = document.createElement("span");
  time.className = "message-time";
  time.textContent = who === "user" ? "나" : "동네극장";
  content.append(message, time);
  row.append(mark, content);
  messages.appendChild(row);
  scrollToLatestMessage();
  return row;
}

function scrollToLatestMessage() {
  window.requestAnimationFrame(() => {
    messages.scrollTop = messages.scrollHeight;
  });
}

function setStatus(text = "", state = "") {
  status.textContent = text;
  if (state) status.dataset.state = state;
  else delete status.dataset.state;
}

async function api(path, options = {}) {
  const res = await fetch(`${apiBaseUrl}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...options
  });
  if (!res.ok) {
    const detail = await res.text();
    throw new Error(detail || `요청에 실패했습니다 (${res.status})`);
  }
  return res.json();
}

function makeEmptyState(title, description, icon = "✳") {
  const empty = document.createElement("div");
  empty.className = "empty-state";

  const iconElement = document.createElement("div");
  iconElement.className = "empty-icon";
  iconElement.setAttribute("aria-hidden", "true");
  iconElement.textContent = icon;

  const titleElement = document.createElement("strong");
  titleElement.textContent = title;
  const descriptionElement = document.createElement("span");
  descriptionElement.textContent = description;

  empty.append(iconElement, titleElement, descriptionElement);
  return empty;
}

function makeCard(title, details, actions = []) {
  const card = document.createElement("article");
  card.className = "card";

  const heading = document.createElement("h3");
  heading.textContent = title;
  card.appendChild(heading);

  details.forEach(({ text, className = "" }) => {
    const paragraph = document.createElement("p");
    paragraph.textContent = text;
    if (className) paragraph.className = className;
    card.appendChild(paragraph);
  });

  if (actions.length) {
    const actionGroup = document.createElement("div");
    actionGroup.className = "card-actions";
    actions.forEach(({ label, action, id, danger = false }) => {
      const button = document.createElement("button");
      button.type = "button";
      button.textContent = label;
      button.dataset.action = action;
      button.dataset.id = id;
      if (danger) button.classList.add("danger");
      actionGroup.appendChild(button);
    });
    card.appendChild(actionGroup);
  }

  return card;
}

async function submitMessage(text) {
  if (!text || sendButton.disabled) return;
  addMessage(text, "user");
  const pendingMessage = addMessage("지금 찾아보고 있어…", "bot");
  pendingMessage.setAttribute("aria-busy", "true");
  messageInput.value = "";
  sendButton.disabled = true;
  setStatus("잠깐만, 지금 상영작부터 볼게.");
  trace.classList.add("hidden");
  document.querySelector("#theater").classList.add("has-search");

  try {
    const data = await api("/api/chat", {
      method: "POST",
      body: JSON.stringify({ message: text, session_id: sessionId })
    });
    sessionId = data.session_id;
    pendingMessage.querySelector(".message").textContent = data.answer;
    pendingMessage.removeAttribute("aria-busy");
    scrollToLatestMessage();

    if (data.plan) {
      const plan = data.plan;
      const saved = await api("/api/plans", {
        method: "POST",
        body: JSON.stringify({
          title: plan.title,
          date: plan.date,
          start_time: plan.start_time,
          end_time: plan.end_time,
          movie_id: plan.movie_id,
          theater: plan.theater
        })
      });
      const conflictNote = saved.conflicts.length
        ? `같은 날 시간이 겹치는 계획이 ${saved.conflicts.length}개 있네.`
        : "같은 날 겹치는 계획은 없어.";
      addMessage(`이 영화 메모해 뒀어. ${conflictNote}`, "bot");
    }

    const log = await api(`/api/logs/${encodeURIComponent(sessionId)}`);
    renderTrace(log);
    trace.classList.remove("hidden");
    if (data.intent === "greeting") {
      setStatus();
    } else {
      const movieSourceNote = data.source
        ? data.source.startsWith("DEMO_FAKE_KOBIS")
          ? "가상 영화 목록으로 연습 중이야. 실제 상영 정보가 아니야."
          : data.source.startsWith("KOBIS")
          ? "KOBIS 최근 박스오피스 정보야. 오늘 실제 상영 여부는 극장 예매 페이지에서 확인해 줘."
          : "TMDB에서 한국 현재 상영작을 확인했어."
        : data.candidate_error_code === "API_KEY_MISSING"
          ? "영화 API 키가 백엔드에 없어. KOBIS_API_KEY 또는 TMDB_API_KEY를 설정해 줘."
          : "영화 정보를 가져오지 못했어. 백엔드 API 연결을 확인해 줘.";
      const replySourceNote = data.assistant_mode === "gms"
        ? "답은 SSAFY GMS가 정리했어."
        : data.assistant_mode === "fake"
          ? "가짜 LLM 체험 모드야. 실서비스 답변이 아니라 연습용 문장이야."
          : "이번 답은 GMS 없이 앱 기본 문장으로 안내했어.";
      const scheduleNote = data.source ? "실제 상영 시간은 극장 예매 페이지에서 확인해 줘." : "";
      setStatus(
        [movieSourceNote, replySourceNote, scheduleNote].filter(Boolean).join(" "),
        data.source ? "" : "error"
      );
    }
  } catch (error) {
    console.error("영화 계획 요청 실패:", error);
    const message = error instanceof Error ? error.message : "알 수 없는 오류";
    pendingMessage.querySelector(".message").textContent = "답을 가져오지 못했어. 화면 아래 안내를 확인하고 다시 시도해 줘.";
    pendingMessage.removeAttribute("aria-busy");
    setStatus(`잠깐, 요청이 안 됐어. ${message}`, "error");
    scrollToLatestMessage();
  } finally {
    sendButton.disabled = false;
    messageInput.focus();
    await Promise.allSettled([loadPlans(), loadLogs()]);
  }
}

function renderTrace(items) {
  traceList.replaceChildren();
  items.forEach((item) => {
    const step = document.createElement("span");
    step.className = "trace-item";
    const order = document.createElement("strong");
    order.textContent = String(item.order).padStart(2, "0");
    const type = document.createElement("span");
    type.textContent = item.type;
    step.append(order, type);
    traceList.appendChild(step);
  });
}

async function loadPlans() {
  try {
    const plans = await api("/api/plans");
    document.querySelector("#planCount").textContent = String(plans.length);
    document.querySelector("#planCountInScreen").textContent = String(plans.length);
    plansView.replaceChildren();

    if (!plans.length) {
      plansView.appendChild(makeEmptyState("아직 적어둔 영화가 없어", "영화 하나 고르면 여기에 메모해 둘게.", "▤"));
      return;
    }

    plans.forEach((plan) => {
      const details = [
        { text: `${plan.date} · ${plan.start_time}–${plan.end_time}`, className: "card-time" },
        { text: plan.theater || "영화관 미정" }
      ];
      plansView.appendChild(makeCard(plan.title, details, [
        { label: "계획 수정", action: "edit-plan", id: plan.id },
        { label: "계획 삭제", action: "delete-plan", id: plan.id, danger: true }
      ]));
    });
  } catch (error) {
    console.error("관람 계획을 불러오지 못했습니다:", error);
    plansView.replaceChildren(makeEmptyState("메모를 못 가져왔어", "서버가 잠깐 쉬는 중인가 봐. 조금 뒤에 다시 와줘.", "!"));
    document.querySelector("#planCount").textContent = "!";
    document.querySelector("#planCountInScreen").textContent = "!";
  }
}

async function loadLogs() {
  try {
    const logs = await api("/api/logs");
    logsView.replaceChildren();
    if (!logs.length) {
      logsView.appendChild(makeEmptyState("아직 남은 기록이 없어", "영화 찾아본 기록은 여기에 모아둘게.", "◷"));
      return;
    }

    logs.forEach((log) => {
      logsView.appendChild(makeCard(`영화 탐색 · ${log.session_id.slice(0, 8)}`, [
        { text: `실행 이벤트 ${log.event_count}건` },
        { text: log.updated_at ? `최근 활동 ${log.updated_at.replace("T", " ").slice(0, 16)}` : "최근 활동 기록" }
      ], [
        { label: "기록 보기", action: "show-log", id: log.session_id },
        { label: "기록 삭제", action: "delete-log", id: log.session_id, danger: true }
      ]));
    });
  } catch (error) {
    console.error("활동 기록을 불러오지 못했습니다:", error);
    logsView.replaceChildren(makeEmptyState("기록을 못 가져왔어", "서버가 잠깐 쉬는 중인가 봐. 조금 뒤에 다시 와줘.", "!"));
  }
}

async function showLog(id) {
  try {
    const log = await api(`/api/logs/${encodeURIComponent(id)}`);
    renderTrace(log);
    showView("cinema");
    trace.classList.remove("hidden");
    trace.scrollIntoView({ behavior: "smooth", block: "nearest" });
  } catch (error) {
    console.error("활동 기록 상세 조회 실패:", error);
    setStatus("기록이 안 열리네. 잠깐 뒤에 다시 해볼래?", "error");
  }
}

async function deletePlan(id) {
  try {
    await api(`/api/plans/${encodeURIComponent(id)}`, { method: "DELETE" });
    await loadPlans();
  } catch (error) {
    console.error("관람 계획 삭제 실패:", error);
    setStatus("메모를 지우지 못했어. 한 번만 더 해볼래?", "error");
  }
}

async function editPlan(id) {
  try {
    const plan = await api(`/api/plans/${encodeURIComponent(id)}`);
    const card = [...plansView.querySelectorAll(".card")]
      .find((item) => item.querySelector('[data-action="edit-plan"]')?.dataset.id === id);
    if (!card) return;

    const form = document.createElement("form");
    form.className = "plan-editor";
    form.innerHTML = `
      <label>영화 <input name="title" required maxlength="200"></label>
      <label>날짜 <input name="date" type="date" required></label>
      <label>시작 <input name="start_time" type="time" required></label>
      <label>종료 <input name="end_time" type="time" required></label>
      <label>영화관 <input name="theater" maxlength="200"></label>
      <div class="card-actions">
        <button type="submit">저장</button>
        <button type="button" data-cancel>취소</button>
      </div>`;
    for (const [name, value] of Object.entries(plan)) {
      const input = form.elements.namedItem(name);
      if (input) input.value = value || "";
    }

    form.addEventListener("submit", async (event) => {
      event.preventDefault();
      const values = Object.fromEntries(new FormData(form).entries());
      try {
        const updated = await api(`/api/plans/${encodeURIComponent(id)}`, {
          method: "PUT",
          body: JSON.stringify({ ...values, theater: values.theater || null })
        });
        await loadPlans();
        setStatus(updated.conflicts.length
          ? `수정했어. 같은 날짜에 시간이 겹치는 계획이 ${updated.conflicts.length}개 있어.`
          : "계획을 수정했어.");
      } catch (error) {
        console.error("관람 계획 수정 실패:", error);
        setStatus("계획을 수정하지 못했어. 입력한 날짜와 시간을 확인해 줘.", "error");
      }
    });
    form.querySelector("[data-cancel]").addEventListener("click", loadPlans);
    card.replaceChildren(form);
    form.elements.namedItem("title").focus();
  } catch (error) {
    console.error("관람 계획을 불러오지 못했습니다:", error);
    setStatus("수정할 계획을 불러오지 못했어. 잠시 뒤 다시 해볼래?", "error");
  }
}

async function deleteLog(id) {
  try {
    await api(`/api/logs/${encodeURIComponent(id)}`, { method: "DELETE" });
    await loadLogs();
  } catch (error) {
    console.error("활동 기록 삭제 실패:", error);
    setStatus("기록을 지우지 못했어. 한 번만 더 해볼래?", "error");
  }
}

chatForm.addEventListener("submit", (event) => {
  event.preventDefault();
  submitMessage(messageInput.value.trim());
});

document.querySelectorAll(".example").forEach((button) => {
  button.addEventListener("click", () => submitMessage(button.dataset.prompt || ""));
});

document.querySelectorAll(".tab").forEach((tab) => {
  tab.addEventListener("click", () => {
    selectPlanTab(tab.dataset.tab);
  });
});

document.querySelector("#plansScreen").addEventListener("click", (event) => {
  const button = event.target.closest("button[data-action]");
  if (!button) return;
  const { action, id } = button.dataset;
  if (action === "edit-plan") editPlan(id);
  if (action === "delete-plan") deletePlan(id);
  if (action === "show-log") showLog(id);
  if (action === "delete-log") deleteLog(id);
});

function clearConversation() {
  sessionId = null;
  showView("cinema");
  messages.replaceChildren();
  addMessage("자, 새로 골라보자. 어디서 몇 시쯤 볼까?", "bot");
  trace.classList.add("hidden");
  document.querySelector("#theater").classList.remove("has-search");
  setStatus();
  messageInput.focus();
}

document.querySelector("#clearBtn").addEventListener("click", clearConversation);
document.querySelector("#cinemaNav").addEventListener("click", () => showView("cinema"));
document.querySelector("#plansNav").addEventListener("click", () => {
  selectPlanTab("plans");
  showView("plans");
});
document.querySelector("#backToCinema").addEventListener("click", () => showView("cinema"));

openCurtains();
addMessage("오늘 영화 볼 거야? 어느 동네에서 몇 시쯤 볼지만 알려줘.", "bot");
loadPlans();
loadLogs();
