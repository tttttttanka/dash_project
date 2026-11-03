from backend.zadacha import WORKFLOW_TASKS


class WorkflowError(ValueError):
    # Ошибка некорректного графа или неподдерживаемой задачи workflow.
    pass


# Проверяет узлы и связи, определяет порядок задач и собирает их вывод.
def execute_workflow(nodes, edges):
    if not nodes:
        raise WorkflowError("Добавьте на canvas хотя бы один блок.")

    # Создаёт быстрый доступ к узлам и проверяет уникальность их идентификаторов.
    node_by_id = {}
    for node in nodes:
        node_id = node.get("id")
        if not node_id or node_id in node_by_id:
            raise WorkflowError("У блоков должны быть уникальные идентификаторы.")
        node_by_id[node_id] = node

    # Подготавливает граф для топологической сортировки и проверяет стрелки.
    outgoing = {node_id: [] for node_id in node_by_id}
    indegree = {node_id: 0 for node_id in node_by_id}
    seen_edges = set()
    for edge in edges or []:
        source = edge.get("source")
        target = edge.get("target")
        if source not in node_by_id or target not in node_by_id:
            raise WorkflowError("Стрелка ссылается на отсутствующий блок.")
        if source == target:
            raise WorkflowError("Блок нельзя соединить стрелкой с самим собой.")
        pair = (source, target)
        if pair in seen_edges:
            continue
        seen_edges.add(pair)
        outgoing[source].append(target)
        indegree[target] += 1

    # Выполняет узлы только после их предшественников; цикл делает запуск невозможным
    node_order = {node.get("id"): index for index, node in enumerate(nodes)}
    ready = sorted(
        (node_id for node_id, degree in indegree.items() if degree == 0),
        key=node_order.get,
    )
    execution_order = []
    while ready:
        node_id = ready.pop(0)
        execution_order.append(node_id)
        for target in outgoing[node_id]:
            indegree[target] -= 1
            if indegree[target] == 0:
                ready.append(target)
                ready.sort(key=node_order.get)

    if len(execution_order) != len(node_by_id):
        raise WorkflowError("В workflow есть цикл. Удалите одну из стрелок.")

    # Запускает действия из реестра задач и объединяет их вывод для интерфейса.
    console_output = []
    for node_id in execution_order:
        node_data = node_by_id[node_id].get("data") or {}
        operation = node_data.get("operation")
        operation_info = WORKFLOW_TASKS.get(operation)
        if operation_info is None:
            raise WorkflowError(f"Для блока «{node_data.get('label', node_id)}» не задано действие.")

        input_source = operation_info["input_source"]
        # Берёт входные данные, которые пользователь загрузил непосредственно в этот блок
        if node_data.get("inputSource") != input_source:
            raise WorkflowError(
                f"Для блока «{node_data.get('label', node_id)}» "
                "неверно настроен источник входных данных."
            )
        task_input = (node_data.get("inputs") or {}).get(input_source) if input_source else None
        if input_source and task_input is None:
            task_input = []
        task = operation_info.get("execute")
        if task is not None:
            console_output.extend(task(task_input))

    return console_output
