def add_todo(todos, title, description, deadline):

    if not title.strip():
        return False

    new_id = max((todo["id"] for todo in todos), default=0) + 1

    todo = {
        "id": new_id,
        "title": title.strip(),
        "description": description,
        "deadline": deadline,
        "completed": False
    }

    todos.append(todo)

    return True

if __name__ == "__main__":
    todos = []

    title = input("제목: ")
    description = input("내용: ")
    deadline = input("마감일자: ")

    if add_todo(todos, title, description, deadline):
        print("추가 완료")
    else:
        print("제목을 입력해주세요.")

    print(todos)