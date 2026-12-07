// Minimal frontend for the TaskFlow API. No frameworks — fetch + DOM.
"use strict";

const api = {
  async health() {
    const res = await fetch("/api/health");
    return res.json();
  },
  async list() {
    const res = await fetch("/api/tasks");
    return (await res.json()).tasks;
  },
  async next() {
    const res = await fetch("/api/tasks/next");
    return (await res.json()).task;
  },
  async create(payload) {
    const res = await fetch("/api/tasks", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.error || "Request failed");
    return data.task;
  },
  async complete(id) {
    await fetch("/api/tasks/complete", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ id }),
    });
  },
};

const el = (id) => document.getElementById(id);

function showError(message) {
  const box = el("error");
  box.textContent = message;
  box.hidden = !message;
}

function render(tasks, nextTask) {
  el("next").textContent = nextTask
    ? `${nextTask.title}  (${nextTask.priority})`
    : "Nothing queued — you're all caught up.";

  const list = el("tasks");
  list.innerHTML = "";
  tasks.forEach((task) => {
    const li = document.createElement("li");
    li.className = `task task--${task.priority} task--${task.status}`;

    const label = document.createElement("span");
    label.className = "task__label";
    label.textContent = task.title;

    const badge = document.createElement("span");
    badge.className = "task__badge";
    badge.textContent = task.priority;

    li.append(badge, label);

    if (task.status !== "done") {
      const btn = document.createElement("button");
      btn.textContent = "Done";
      btn.className = "task__done";
      btn.addEventListener("click", async () => {
        await api.complete(task.id);
        await refresh();
      });
      li.append(btn);
    } else {
      const check = document.createElement("span");
      check.className = "task__check";
      check.textContent = "✓";
      li.append(check);
    }
    list.append(li);
  });
}

async function refresh() {
  try {
    const [tasks, nextTask] = await Promise.all([api.list(), api.next()]);
    render(tasks, nextTask);
    showError("");
  } catch (err) {
    showError(err.message);
  }
}

async function init() {
  try {
    const h = await api.health();
    el("health").textContent = `service ${h.status} • ${h.active_tasks} active`;
  } catch {
    el("health").textContent = "service unreachable";
  }

  el("task-form").addEventListener("submit", async (event) => {
    event.preventDefault();
    const title = el("title").value.trim();
    const priority = el("priority").value;
    if (!title) return;
    try {
      await api.create({ title, priority });
      el("title").value = "";
      await refresh();
    } catch (err) {
      showError(err.message);
    }
  });

  await refresh();
}

init();
