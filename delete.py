def delete_todo(todos, todo_id):

    for index, todo in enumerate(todos):
        if todo["id"] == todo_id:
            del todos[index]
            return True

    return False

if __name__ == "__main__":
    todos = [
        {
            "id": 1,
            "title": "과제 제출",
            "description": "파이썬 과제",
            "deadline": "2026-12-30",
            "completed": False
        },
        {
            "id": 2,
            "title": "장보기",
            "description": "우유, 계란",
            "deadline": "2026-12-31",
            "completed": True
        }
    ]

    print(todos)

    try:
        todo_id = int(input("삭제할 번호: "))
    except ValueError:
        print("번호는 숫자로 입력해주세요.")
    else:
        if delete_todo(todos, todo_id):
            print("삭제 완료")
        else:
            print("해당 번호의 할 일이 없습니다.")

    print(todos)
