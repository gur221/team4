// 조회 담당: 저장된 할 일을 불러와서 검색/필터 후 화면에 보여준다.
// 할 일 데이터: { id, title, content, dueDate, done }
//   번호 id(1, 2, 3 같은 숫자), 제목 title, 내용 content(없으면 ""), 마감일자 dueDate("2027-01-10" 또는 null), 완료 여부 done(true/false)

const STORAGE_KEY = "todos";
let todos = loadTodos();
let currentFilter = "all"; // all | active | done
let searchText = "";

function loadTodos() {
  try {
    const saved = JSON.parse(localStorage.getItem(STORAGE_KEY));
    return Array.isArray(saved) ? saved : [];
  } catch {
    return []; // 저장된 값이 깨져 있으면 빈 목록으로 시작
  }
}

// 추가/삭제/변경 담당은 todos를 바꾼 뒤 saveTodos(); render(); 를 호출한다.
function saveTodos() {
  localStorage.setItem(STORAGE_KEY, JSON.stringify(todos));
}

// 필터와 검색어에 맞는 할 일만 골라 새 배열로 돌려준다.
function getVisibleTodos(list) {
  // "과제 보고서" → ["과제", "보고서"]
  const keywords = searchText.toLowerCase().split(/\s+/).filter(Boolean);
  return list.filter((todo) => {
    if (currentFilter === "active" && todo.done) return false;
    if (currentFilter === "done" && !todo.done) return false;
    // 제목과 내용을 합친 글에 검색 단어가 모두 있으면 보여준다.
    const text = `${todo.title}\n${todo.content ?? ""}`.toLowerCase();
    return keywords.every((keyword) => text.includes(keyword));
  });
}

function render() {
  const listEl = document.querySelector("#todo-list");
  const visible = getVisibleTodos(todos);
  listEl.replaceChildren(...visible.map(createTodoItem));

  document.querySelector("#todo-count").textContent =
    `${visible.length}개 표시 / 전체 ${todos.length}개`;

  const emptyEl = document.querySelector("#todo-empty");
  emptyEl.hidden = visible.length > 0;
  emptyEl.textContent =
    todos.length === 0 ? "할 일이 없습니다." : "조건에 맞는 할 일이 없습니다.";
}

function createTodoItem(todo) {
  const li = document.createElement("li");
  li.dataset.id = todo.id; // 변경/삭제 담당이 어떤 할 일인지 찾을 때 사용
  li.classList.toggle("done", todo.done);

  const number = document.createElement("span");
  number.className = "todo-id";
  number.textContent = todo.id;

  // innerHTML 대신 textContent를 써서 제목에 태그를 넣어도 실행되지 않게 한다.
  const title = document.createElement("span");
  title.className = "todo-title";
  title.textContent = todo.title;

  const content = document.createElement("span");
  content.className = "todo-content";
  content.textContent = todo.content ?? "";

  const due = document.createElement("span");
  due.className = "todo-due";
  due.textContent = todo.dueDate ?? "";

  // 변경/삭제 담당이 버튼을 넣을 자리
  const actions = document.createElement("span");
  actions.className = "todo-actions";
  if (typeof updateTodo === "function") {
    actions.append(createButton("수정", () => updateTodo(todo.id)));
  }
  if (typeof deleteTodo === "function") {
    actions.append(createButton("삭제", () => deleteTodo(todo.id)));
  }

  li.append(number, title, content, due, actions);
  return li;
}

function createButton(text, onClick) {
  const button = document.createElement("button");
  button.type = "button";
  button.textContent = text;
  button.addEventListener("click", onClick);
  return button;
}

document.addEventListener("DOMContentLoaded", () => {
  document.querySelector("#search").addEventListener("input", (event) => {
    searchText = event.target.value;
    render();
  });

  document.querySelectorAll("[data-filter]").forEach((button) => {
    button.addEventListener("click", () => {
      currentFilter = button.dataset.filter;
      document.querySelectorAll("[data-filter]").forEach((other) => {
        other.setAttribute("aria-pressed", String(other === button));
      });
      render();
    });
  });

  render();
});
