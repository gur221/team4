// 달력 보기: 마감일이 있는 할 일을 한 달 달력에 표시한다.
// app.js의 render()가 검색·필터 결과를 넘겨주면 drawCalendar()가 그린다.
const calendarEl = document.getElementById("calendar");
const calendarTitle = document.getElementById("calendar-title");
const calendarDays = document.getElementById("calendar-days");
const calendarNote = document.getElementById("calendar-note");
const selectedTitle = document.getElementById("selected-title");
const viewButtons = document.querySelectorAll("[data-view]");

const MAX_ITEMS = 2; // 하루 칸에 제목을 보여줄 최대 개수

let isCalendarView = false;
let selectedDate = toDateText(new Date());
let shownMonth = firstDayOfMonth(new Date());

// Date를 "2027-01-05" 형식으로 바꾼다. (마감일 저장 형식과 같게)
function toDateText(date) {
  const month = String(date.getMonth() + 1).padStart(2, "0");
  const day = String(date.getDate()).padStart(2, "0");
  return `${date.getFullYear()}-${month}-${day}`;
}

function firstDayOfMonth(date) {
  return new Date(date.getFullYear(), date.getMonth(), 1);
}

function drawCalendar(todos) {
  const year = shownMonth.getFullYear();
  const month = shownMonth.getMonth();
  calendarTitle.textContent = `${year}년 ${month + 1}월`;

  // 1일이 있는 주의 일요일부터, 말일이 있는 주의 토요일까지 그린다.
  const startOffset = shownMonth.getDay();
  const lastDate = new Date(year, month + 1, 0).getDate();
  const cellCount = Math.ceil((startOffset + lastDate) / 7) * 7;

  const hadFocus = calendarDays.contains(document.activeElement);
  const cells = [];
  for (let i = 0; i < cellCount; i++) {
    const date = new Date(year, month, 1 - startOffset + i);
    const dateText = toDateText(date);
    cells.push(createDay(date, todos.filter((t) => t.deadline === dateText)));
  }
  calendarDays.replaceChildren(...cells);
  if (hadFocus) calendarDays.querySelector(".selected")?.focus();

  const noDeadline = todos.filter((t) => !t.deadline).length;
  calendarNote.hidden = noDeadline === 0;
  calendarNote.textContent = `마감일이 없는 할 일 ${noDeadline}개는 목록에서 볼 수 있어요.`;

  const [, m, d] = selectedDate.split("-").map(Number);
  selectedTitle.textContent = `${m}월 ${d}일 할 일`;
}

function createDay(date, dayTodos) {
  const dateText = toDateText(date);
  const isSelected = dateText === selectedDate;

  const day = document.createElement("button");
  day.type = "button";
  day.className = "day";
  day.classList.toggle("other-month", date.getMonth() !== shownMonth.getMonth());
  day.classList.toggle("today", dateText === toDateText(new Date()));
  day.classList.toggle("selected", isSelected);
  day.setAttribute("aria-pressed", String(isSelected));
  day.setAttribute(
    "aria-label",
    `${date.getMonth() + 1}월 ${date.getDate()}일, 할 일 ${dayTodos.length}개`
  );

  const number = document.createElement("span");
  number.className = "day-number";
  number.textContent = date.getDate();
  day.append(number);

  for (const todo of dayTodos.slice(0, MAX_ITEMS)) {
    const item = document.createElement("span");
    item.className = "day-item";
    item.classList.toggle("done", todo.completed);
    item.classList.toggle("overdue", isOverdue(todo));
    item.textContent = todo.title;
    day.append(item);
  }

  if (dayTodos.length > MAX_ITEMS) {
    const more = document.createElement("span");
    more.className = "day-more";
    more.textContent = `+${dayTodos.length - MAX_ITEMS}`;
    day.append(more);
  }

  day.addEventListener("click", () => {
    selectedDate = dateText;
    shownMonth = firstDayOfMonth(date);
    render();
  });
  return day;
}

function moveMonth(amount) {
  shownMonth = new Date(shownMonth.getFullYear(), shownMonth.getMonth() + amount, 1);
  render();
}

document.getElementById("prev-month").addEventListener("click", () => moveMonth(-1));
document.getElementById("next-month").addEventListener("click", () => moveMonth(1));
document.getElementById("go-today").addEventListener("click", () => {
  selectedDate = toDateText(new Date());
  shownMonth = firstDayOfMonth(new Date());
  render();
});

viewButtons.forEach((btn) =>
  btn.addEventListener("click", () => {
    isCalendarView = btn.dataset.view === "calendar";
    calendarEl.hidden = !isCalendarView;
    viewButtons.forEach((b) => {
      b.classList.toggle("active", b === btn);
      b.setAttribute("aria-pressed", String(b === btn));
    });
    render();
  })
);
