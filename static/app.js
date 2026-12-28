const form = document.getElementById("todo-form");
const titleInput = document.getElementById("title");
const descInput = document.getElementById("description");
const deadlineInput = document.getElementById("deadline");
const errorEl = document.getElementById("error");
const listEl = document.getElementById("todo-list");
const emptyEl = document.getElementById("empty");
const summaryEl = document.getElementById("summary");
const searchInput = document.getElementById("search");
const filterButtons = document.querySelectorAll(".filters button");

let todos = [];
let filter = "all";
let renderCount = 0;

async function api(path, options = {}) {
  const res = await fetch(path, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  if (!res.ok) {
    const data = await res.json().catch(() => ({}));
    throw new Error(data.error || "요청에 실패했습니다.");
  }
  return res.status === 204 ? null : res.json();
}

function showError(msg) {
  errorEl.textContent = msg;
  errorEl.hidden = !msg;
}

function isOverdue(todo) {
  if (!todo.deadline || todo.completed) return false;
  const today = new Date().toISOString().slice(0, 10);
  return todo.deadline < today;
}

// 검색과 필터는 서버의 read.py(find_todos)가 처리하고, 여기서는 결과만 그린다.
async function render() {
  const current = ++renderCount;
  const params = new URLSearchParams({ q: searchInput.value, status: filter });
  const visible = await api(`/api/todos?${params}`);
  if (current !== renderCount) return; // 더 최근 검색이 있으면 늦게 온 결과는 버린다.

  listEl.innerHTML = "";
  for (const todo of visible) {
    const li = document.createElement("li");
    li.className = "todo" + (todo.completed ? " done" : "");

    const checkbox = document.createElement("input");
    checkbox.type = "checkbox";
    checkbox.checked = todo.completed;
    checkbox.addEventListener("change", () => toggleTodo(todo));

    const body = document.createElement("div");
    body.className = "body";

    const title = document.createElement("div");
    title.className = "title";
    title.textContent = todo.title;
    body.appendChild(title);

    if (todo.description) {
      const desc = document.createElement("div");
      desc.className = "desc";
      desc.textContent = todo.description;
      body.appendChild(desc);
    }

    if (todo.deadline) {
      const dl = document.createElement("div");
      dl.className = "deadline" + (isOverdue(todo) ? " overdue" : "");
      dl.textContent = "마감: " + todo.deadline + (isOverdue(todo) ? " (지남)" : "");
      body.appendChild(dl);
    }

    const del = document.createElement("button");
    del.className = "delete";
    del.textContent = "삭제";
    del.addEventListener("click", () => deleteTodo(todo));

    li.append(checkbox, body, del);
    listEl.appendChild(li);
  }

  emptyEl.hidden = visible.length > 0;
  emptyEl.textContent =
    todos.length === 0 ? "할 일이 없습니다." : "조건에 맞는 할 일이 없습니다.";
  const remaining = todos.filter((t) => !t.completed).length;
  summaryEl.textContent = `남은 할 일 ${remaining}개 / 전체 ${todos.length}개`;
}

async function loadTodos() {
  todos = await api("/api/todos");
  render();
}

async function toggleTodo(todo) {
  const updated = await api(`/api/todos/${todo.id}`, {
    method: "PATCH",
    body: JSON.stringify({ completed: !todo.completed }),
  });
  todos = todos.map((t) => (t.id === updated.id ? updated : t));
  render();
}

async function deleteTodo(todo) {
  if (!confirm(`"${todo.title}"을(를) 삭제할까요?`)) return;
  await api(`/api/todos/${todo.id}`, { method: "DELETE" });
  todos = todos.filter((t) => t.id !== todo.id);
  render();
}

form.addEventListener("submit", async (e) => {
  e.preventDefault();
  try {
    const todo = await api("/api/todos", {
      method: "POST",
      body: JSON.stringify({
        title: titleInput.value,
        description: descInput.value,
        deadline: deadlineInput.value,
      }),
    });
    todos.push(todo);
    form.reset();
    showError("");
    render();
    titleInput.focus();
  } catch (err) {
    showError(err.message);
  }
});

searchInput.addEventListener("input", render);

filterButtons.forEach((btn) =>
  btn.addEventListener("click", () => {
    filter = btn.dataset.filter;
    filterButtons.forEach((b) => b.classList.toggle("active", b === btn));
    render();
  })
);

loadTodos();
