def find_todos(todos, keyword="", status="all"):
    """검색어와 완료 여부에 맞는 할 일만 골라 새 리스트로 돌려준다.

    status: "all"(전체), "active"(진행중), "done"(완료)
    """
    words = keyword.lower().split()  # "과제 보고서" -> ["과제", "보고서"]
    result = []

    for todo in todos:
        if status == "active" and todo["completed"]:
            continue
        if status == "done" and not todo["completed"]:
            continue

        # 제목과 내용을 합친 글에 검색 단어가 모두 있으면 보여준다.
        text = (todo["title"] + "\n" + (todo.get("description") or "")).lower()
        if all(word in text for word in words):
            result.append(todo)

    return result


def show_todos(todos):
    """할 일 목록을 화면에 출력한다."""
    if not todos:
        print("보여줄 할 일이 없습니다.")
        return

    for todo in todos:
        mark = "완료" if todo["completed"] else "진행중"
        deadline = todo["deadline"] or "없음"
        print(f'{todo["id"]}. {todo["title"]} [{mark}] 마감일자: {deadline}')
        if todo["description"]:
            print(f'   {todo["description"]}')

    print(f"총 {len(todos)}개")


if __name__ == "__main__":
    # 조회 기능만 따로 확인하기 위한 가짜 데이터
    todos = [
        {"id": 1, "title": "과제 제출", "description": "보고서 PDF로 내기",
         "deadline": "2027-01-10", "completed": False},
        {"id": 2, "title": "Git 공부", "description": "",
         "deadline": "", "completed": True},
        {"id": 3, "title": "발표 준비", "description": "슬라이드 만들고 연습",
         "deadline": "2027-01-05", "completed": False},
    ]

    show_todos(todos)

    menu = {"1": "all", "2": "active", "3": "done"}
    choice = input("\n1.전체 2.진행중 3.완료: ").strip()
    keyword = input("검색어 (없으면 Enter): ")

    print()
    show_todos(find_todos(todos, keyword, menu.get(choice, "all")))
