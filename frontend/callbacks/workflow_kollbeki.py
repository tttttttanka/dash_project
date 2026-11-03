import uuid

from dash import Input, Output, State, callback_context, no_update

from backend.zadacha import WORKFLOW_TASKS, workflow_format_parameters
from backend.services.workflow import WorkflowError, execute_workflow


# Связывает кнопки панели с типами добавляемых workflow-блоков.
ADD_BUTTON_OPERATIONS = {
    "workflow-add-one": "print_one",
    "workflow-add-ok": "print_ok",
    "workflow-add-parameters": "list_parameters",
}


# Создаёт узел canvas с подписью, входом 
def _make_workflow_node(operation, index):
    info = WORKFLOW_TASKS[operation]
    node_id = uuid.uuid4().hex
    node_data = {
        "label": info["label"],
        "sublabel": info["description"],
        "operation": operation,
    }
    if info["input_source"]:
        node_data["inputSource"] = info["input_source"]
    return {
        "id": node_id,
        "type": "default",
        "data": node_data,
        "position": {
            "x": 50 + (index % 4) * 250,
            "y": 45 + (index // 4) * 145,
        },
        "className": f"workflow-node workflow-node--{operation.replace('_', '-')}",
    }


def register_workflow_callbacks(app):
    # Добавляет выбранный тип блока на canvas.
    @app.callback(
        Output("workflow-canvas", "nodes"),
        Input("workflow-add-one", "n_clicks"),
        Input("workflow-add-ok", "n_clicks"),
        Input("workflow-add-parameters", "n_clicks"),
        State("workflow-canvas", "nodes"),
        prevent_initial_call=True,
    )
    def add_workflow_node(_one, _ok, _parameters, nodes):
        operation = ADD_BUTTON_OPERATIONS.get(callback_context.triggered_id)
        if operation is None:
            return no_update
        current_nodes = list(nodes or [])
        current_nodes.append(_make_workflow_node(operation, len(current_nodes)))
        return current_nodes

    # Сохраняет стрелки между существующими блоками без дублирующих связей.
    @app.callback(
        Output("workflow-canvas", "edges"),
        Input("workflow-canvas", "lastConnection"),
        State("workflow-canvas", "edges"),
        State("workflow-canvas", "nodes"),
        prevent_initial_call=True,
    )
    def add_workflow_connection(connection, edges, nodes):
        if not isinstance(connection, dict):
            return no_update
        source = connection.get("source")
        target = connection.get("target")
        node_ids = {node.get("id") for node in nodes or []}
        if source not in node_ids or target not in node_ids or source == target:
            return no_update

        current_edges = list(edges or [])
        if any(edge.get("source") == source and edge.get("target") == target for edge in current_edges):
            return no_update
        current_edges.append(
            {
                "id": f"edge-{uuid.uuid4().hex}",
                "source": source,
                "target": target,
            }
        )
        return current_edges

    # Удаляет выбранные блоки и стрелки, ведущие к ним или от них.
    @app.callback(
        Output("workflow-canvas", "nodes", allow_duplicate=True),
        Output("workflow-canvas", "edges", allow_duplicate=True),
        Input("workflow-delete-selected", "n_clicks"),
        State("workflow-canvas", "nodes"),
        State("workflow-canvas", "edges"),
        State("workflow-canvas", "selectedNodes"),
        prevent_initial_call=True,
    )
    def remove_selected_workflow_nodes(_n_clicks, nodes, edges, selected_nodes):
        if not selected_nodes:
            return no_update, no_update

        selected_ids = {
            item if isinstance(item, str) else item.get("id")
            for item in selected_nodes
            if isinstance(item, (str, dict))
        }
        selected_ids.discard(None)
        if not selected_ids:
            return no_update, no_update

        remaining_nodes = [
            node for node in nodes or [] if node.get("id") not in selected_ids
        ]
        remaining_ids = {node.get("id") for node in remaining_nodes}
        remaining_edges = [
            edge
            for edge in edges or []
            if edge.get("source") in remaining_ids and edge.get("target") in remaining_ids
        ]
        if len(remaining_nodes) == len(nodes or []):
            return no_update, no_update
        return remaining_nodes, remaining_edges

    # Копирует текущие серии в выбранные блоки параметров и показывает их внутри узла.
    @app.callback(
        Output("workflow-canvas", "nodes", allow_duplicate=True),
        Output("workflow-load-parameters-status", "children"),
        Input("workflow-load-parameters", "n_clicks"),
        State("workflow-canvas", "nodes"),
        State("workflow-canvas", "selectedNodes"),
        State("series-data", "data"),
        prevent_initial_call=True,
    )
    def load_parameters_into_selected_node(_n_clicks, nodes, selected_nodes, series_data):
        selected_ids = {
            item if isinstance(item, str) else item.get("id")
            for item in selected_nodes or []
            if isinstance(item, (str, dict))
        }
        selected_ids.discard(None)
        parameter_nodes = [
            node
            for node in nodes or []
            if node.get("id") in selected_ids
            and (node.get("data") or {}).get("operation") == "list_parameters"
        ]
        if not parameter_nodes:
            return no_update, "Выделите блок «Показать параметры»."

        parameter_node_ids = {node.get("id") for node in parameter_nodes}
        current_series = series_data or []
        display_text = workflow_format_parameters(current_series)
        updated_nodes = []
        for node in nodes or []:
            if node.get("id") not in parameter_node_ids:
                updated_nodes.append(node)
                continue
            updated_node = dict(node)
            node_data = dict(node.get("data") or {})
            node_inputs = dict(node_data.get("inputs") or {})
            node_inputs["generated_series"] = current_series
            node_data["inputs"] = node_inputs
            node_data["body"] = display_text
            updated_node["data"] = node_data
            updated_nodes.append(updated_node)
        return updated_nodes, ""

    # Запускает workflow и выводит ошибки отдельно от результата задач
    @app.callback(
        Output("workflow-run-status", "children"),
        Output("workflow-console", "children"),
        Input("workflow-run-button", "n_clicks"),
        State("workflow-canvas", "nodes"),
        State("workflow-canvas", "edges"),
        prevent_initial_call=True,
    )
    def run_workflow(_n_clicks, nodes, edges):
        try:
            workflow_nodes = nodes or []
            output = execute_workflow(workflow_nodes, edges or [])
        except WorkflowError as error:
            return f"Ошибка workflow: {error}", no_update
        return "", "\n".join(output)
