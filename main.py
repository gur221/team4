from add import add_todo
from read import find_todos, show_todos

# 변경, 삭제 파일이 아직 없어도 나머지 메뉴는 쓸 수 있게 한다.
try:
    from update import update_todo
except ModuleNotFoundError:
    update_todo = None

try:
    from delete import delete_todo
except ModuleNotFoundError:
    delete_todo = None


def find_by_input(todos):
    """번호를 입력받아 해당하는 할 일을 돌려준다. 없으면 None."""
    text = input("번호: ").strip()
    for todo in todos:
        if str(todo["id"]) == text:
            return todo
    print("그 번호의 할 일이 없습니다.")
    return None


def add_menu(todos):
    title = input("제목: ")
    description = input("내용: ")
    deadline = input("마감일자 (예: 2027-01-10): ")

    if add_todo(todos, title, description, deadline):
        print("추가했습니다.")
    else:
        print("제목을 입력해주세요.")


def read_menu(todos):
    status_menu = {"1": "all", "2": "active", "3": "done"}
    choice = input("1.전체 2.진행중 3.완료: ").strip()
    keyword = input("검색어 (없으면 Enter): ")

    print()
    show_todos(find_todos(todos, keyword, status_menu.get(choice, "all")))


def update_menu(todos):
    if update_todo is None:
        print("변경 기능은 아직 준비 중입니다.")
        return

    show_todos(todos)
    todo = find_by_input(todos)
    if todo is None:
        return

    # 그냥 Enter를 누르면 원래 값을 그대로 쓴다.
    print("바꾸지 않을 항목은 Enter를 누르세요.")
    title = input(f'제목 ({todo["title"]}): ').strip() or todo["title"]
    description = input(f'내용 ({todo["description"]}): ') or todo["description"]
    deadline = input(f'마감일자 ({todo["deadline"]}): ') or todo["deadline"]
    answer = input("완료했나요? (y/n): ").strip().lower()
    completed = {"y": True, "n": False}.get(answer, todo["completed"])

    if update_todo(todos, todo["id"], title, description, deadline, completed):
        print("변경했습니다.")
    else:
        print("변경하지 못했습니다.")


def delete_menu(todos):
    if delete_todo is None:
        print("삭제 기능은 아직 준비 중입니다.")
        return

    show_todos(todos)
    todo = find_by_input(todos)
    if todo is None:
        return

    if delete_todo(todos, todo["id"]):
        print("삭제했습니다.")
    else:
        print("삭제하지 못했습니다.")


def main():
    todos = []
    menus = {"1": add_menu, "2": read_menu, "3": update_menu, "4": delete_menu}

    while True:
        print("\n===== 할 일 관리 =====")
        choice = input("1.추가 2.조회 3.변경 4.삭제 0.종료: ").strip()

        if choice == "0":
            print("종료합니다.")
            break
        if choice in menus:
            menus[choice](todos)
        else:
            print("메뉴에 있는 번호를 입력해주세요.")


if __name__ == "__main__":
    main()
