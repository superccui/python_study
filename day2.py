tasks: list[dict] = []
next_id = 1
while True:
    print("\n1. 新增任务 2. 查看任务 3. 完成任务 4. 删除任务 0. 退出")
    choice = input("请选择操作: ").strip()
    if choice == "1":
        title = input("请输入任务标题: ").strip()
        if title:
            tasks.append({"id": next_id, "title": title, "completed": False})
            next_id += 1
            print("新增成功！")
        else:
            print("任务标题不能为空！")
    elif choice == "2":
        if not tasks:
            print("当前没有任务。")
        for task in tasks:
            status = "已完成" if task["completed"] else "未完成"
            print(f"[{status}] {task['id']}. {task['title']}")
    elif choice == "3":
        if not tasks:
            print("当前没有任务。")
        x = input("请输入要完成的任务ID: ").strip()
        for task in tasks:
            if task["id"] == int(x):
                task["completed"] = True
                print("任务已标记为完成。")
                break
        else:
            print("未找到该任务ID。")
    elif choice == "4":
        if not tasks:
            print("当前没有任务。")
        x = input("请输入要删除的任务ID: ").strip()
        for task in tasks:
            if task["id"] == int(x):
                tasks.pop(tasks.index(task))
                print("任务已删除。")
                break
        else:
            print("未找到该任务ID。")
    elif choice == "0":
        print("退出程序。")
        break
    else:
        print("无效的选择，请重新输入。")




