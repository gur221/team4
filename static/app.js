const form = document.getElementById("todo-form");
const titleInput = document.getElementById("title");
const descInput = document.getElementById("description");
const deadlineInput = document.getElementById("deadline");
const errorEl = document.getElementById("error");
const listEl = document.getElementById("todo-list");
const emptyEl = document.getElementById("empty");
const summaryEl = document.getElementById("summary");
const filterButtons = document.querySelectorAll(".filters button");
const searchInput = document.getElementById("search");

let todos = [];
let filter = "all";
let keyword = "";
let searchTimer = null;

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

function render(counts) {
  listEl.innerHTML = "";
  for (const todo of todos) {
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

  emptyEl.textContent = keyword.trim() || filter !== "all"
    ? "조건에 맞는 할 일이 없습니다."
    : "할 일이 없습니다.";
  emptyEl.hidden = todos.length > 0;
  summaryEl.textContent = `남은 할 일 ${counts.remaining}개 / 전체 ${counts.total}개`;
}

// 검색과 필터는 서버의 read.py(find_todos)가 처리한다.
async function loadTodos() {
  const params = new URLSearchParams({ q: keyword, status: filter });
  const data = await api(`/api/todos?${params}`);
  todos = data.todos;
  render(data);
}

async function toggleTodo(todo) {
  await api(`/api/todos/${todo.id}`, {
    method: "PATCH",
    body: JSON.stringify({ completed: !todo.completed }),
  });
  await loadTodos();
}

async function deleteTodo(todo) {
  if (!confirm(`"${todo.title}"을(를) 삭제할까요?`)) return;
  await api(`/api/todos/${todo.id}`, { method: "DELETE" });
  await loadTodos();
}

form.addEventListener("submit", async (e) => {
  e.preventDefault();
  try {
    await api("/api/todos", {
      method: "POST",
      body: JSON.stringify({
        title: titleInput.value,
        description: descInput.value,
        deadline: deadlineInput.value,
      }),
    });
    form.reset();
    showError("");
    await loadTodos();
    titleInput.focus();
  } catch (err) {
    showError(err.message);
  }
});

filterButtons.forEach((btn) =>
  btn.addEventListener("click", () => {
    filter = btn.dataset.filter;
    filterButtons.forEach((b) => b.classList.toggle("active", b === btn));
    loadTodos();
  })
);

searchInput.addEventListener("input", () => {
  clearTimeout(searchTimer);
  searchTimer = setTimeout(() => {
    keyword = searchInput.value;
    loadTodos();
  }, 200);
});

loadTodos();
