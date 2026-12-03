import json


# Задача workflow: возвращает число 1 для показа в консоли приложения
def workflow_print_one(_input=None):
    return ["1"]


# Задача workflow: возвращает строку ok для показа в консоли приложения
def workflow_print_ok(_input=None):
    return ["ok"]


# Формирует текст серий для содержимого блока и консоли workflow
def workflow_format_parameters(series):
    if not series:
        return ""
    return "\n".join(
        f"Серия {index}:\n{json.dumps(row, ensure_ascii=False, indent=2, sort_keys=True)}"
        for index, row in enumerate(series, start=1)
    )


def workflow_list_parameters(series):
    formatted = workflow_format_parameters(series)
    if not formatted:
        return []
    return [f"Сгенерировано серий: {len(series)}", formatted]


# Описание доступных блоков: подпись, ожидаемый вход и функция выполнения
WORKFLOW_TASKS = {
    "print_one": {
        "label": "Вывести 1",
        "description": "Выводит число 1",
        "input_source": None,
        "execute": workflow_print_one,
    },
    "print_ok": {
        "label": "Вывести ok",
        "description": 'Выводит строку "ok"',
        "input_source": None,
        "execute": workflow_print_ok,
    },
    "list_parameters": {
        "label": "Показать параметры",
        "description": "Серии и параметры",
        "input_source": "generated_series",
        "execute": workflow_list_parameters,
    },
}
