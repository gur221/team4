# team4
부트캠프 팀 4


## 투두리스트 웹사이트 실행

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

브라우저에서 http://localhost:8000 접속. 할 일은 `todos.json`에 저장됩니다.

## 파일 구조

| 파일 | 하는 일 |
|---|---|
| `app.py` | 사이트 서버. 요청을 받아 아래 함수들을 연결 |
| `storage.py` | `todos.json`에 저장하고 불러오기, 할 일 형태 설명 |
| `add.py` | 추가: `add_todo(todos, title, description, deadline)` |
| `read.py` | 조회: `find_todos(todos, keyword, status)` |
| `update.py` | 변경: `update_todo(todos, todo_id, ...)` |
| `delete.py` | 삭제: `delete_todo(todos, todo_id)` |
| `static/` | 화면 (HTML, CSS, JS) |

기능 함수는 모두 할 일 목록 `todos`를 첫 번째로 받고, 파일 저장은 `app.py`가 `storage.py`로 한다.
