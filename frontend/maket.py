from dash import html, dcc
from dash_flows import DashFlows

from frontend.komponenty import build_plots_panel, create_history_table, series_data_table
from backend.zadacha import WORKFLOW_TASKS


# Собирает панель управления workflow, canvas и области сообщений/вывода.
def build_workflow_canvas():
    return html.Div(
        className="workflow-section section-block",
        children=[
            html.H2("Сценарий работы", className="section-title"),
            html.P(
                "Чтобы передать серии в блок, выделите «Показать параметры» "
                "и нажмите «Загрузить параметры в блок».",
                className="workflow-hint",
            ),
            html.Div(
                [
                    html.Button(
                        WORKFLOW_TASKS["print_one"]["label"],
                        id="workflow-add-one",
                        n_clicks=0,
                        className="btn workflow-add-one",
                    ),
                    html.Button(
                        WORKFLOW_TASKS["print_ok"]["label"],
                        id="workflow-add-ok",
                        n_clicks=0,
                        className="btn workflow-add-ok",
                    ),
                    html.Button(
                        WORKFLOW_TASKS["list_parameters"]["label"],
                        id="workflow-add-parameters",
                        n_clicks=0,
                        className="btn workflow-add-parameters",
                    ),
                    html.Button(
                        "Загрузить параметры в блок",
                        id="workflow-load-parameters",
                        n_clicks=0,
                        className="btn btn-blue",
                    ),
                    html.Button(
                        "Удалить выбранный блок",
                        id="workflow-delete-selected",
                        n_clicks=0,
                        className="btn btn-outline",
                    ),
                    html.Button(
                        "Запустить workflow",
                        id="workflow-run-button",
                        n_clicks=0,
                        className="btn btn-green",
                    ),
                ],
                className="button-row workflow-toolbar",
            ),
            html.Div(id="workflow-load-parameters-status", className="workflow-status"),
            html.Div(
                id="workflow-run-status",
                className="workflow-status workflow-run-status",
                role="alert",
            ),
            DashFlows(
                id="workflow-canvas",
                nodes=[],
                edges=[],
                fitView=True,
                showControls=True,
                showMiniMap=True,
                className="workflow-canvas",
            ),
            html.Pre(
                "Вывод",
                id="workflow-console",
                className="workflow-console",
                role="status",
            ),
        ],
    )


def build_layout(base_dir):
    # Разметка страницы: workflow, параметры, серии, лог, история, графики.
    return html.Div(
        className="app-shell",
        children=[
            html.H1("Расчёт параметров", className="page-title"),
            build_workflow_canvas(),
            html.Div(
                [
                    dcc.Upload(
                        id="upload-parameters",
                        multiple=False,
                        className="upload-box",
                        children=html.Div(["Перетащите файл или ", html.A("выберите", className="upload-link")]),
                    ),
                    html.Div(id="uploaded-parameters-info", className="upload-info"),
                ],
                className="section-block",
            ),
            html.Div(id="input-parameters-container", className="section-block"),
            html.Div(
                [html.Button("Сгенерировать серии", id="generate-series-btn", n_clicks=0, className="btn btn-orange")],
                className="button-row center",
            ),
            html.Div(id="series-generation-warning", className="text-error", role="alert"),
            html.H3("Сгенерированные серии", className="section-title"),
            html.Div("Сгенерировано серий: 0", id="generated-series-info", className="status-text"),
            html.Div(
                [
                    html.Button("Добавить строку", id="series-add-row", n_clicks=0, className="btn btn-blue"),
                    html.Button("Выбрать все", id="series-select-all", n_clicks=0, className="btn btn-blue"),
                    html.Button("Отменить выбор", id="series-clear-selection", n_clicks=0, className="btn btn-outline"),
                    html.Button("Удалить выбранные", id="series-delete-selected", n_clicks=0, className="btn btn-outline"),
                    html.Button("Удалить все серии", id="series-delete-all", n_clicks=0, className="btn btn-outline"),
                ],
                className="button-row",
            ),
            html.Div(series_data_table(), className="section-block"),
            html.Div(
                [html.Button("Запустить расчеты", id="run-btn", n_clicks=0, className="btn btn-green")],
                className="button-row center",
            ),
            html.H3("Лог вычислений", className="section-title"),
            html.Div("Лог появится здесь после запуска", id="log-container", className="log-box"),
            dcc.Store(id="current-run-id", data=None),
            dcc.Store(id="is-running", data=False),
            # Константы из файла — в каждую серию.
            dcc.Store(id="param-constants", data=None),
            dcc.Store(id="series-data", data=[]),
            dcc.Store(id="plot-specs", data=[]),
            dcc.Store(id="plots-scroll-sink", data=0),
            dcc.Interval(id="log-interval", interval=1000, disabled=True, n_intervals=0),
            # Периодически проверять папку runs (удаление вручную).
            dcc.Interval(id="history-sync-interval", interval=4000, n_intervals=0),
            dcc.Store(id="runs-signature", data=None),
            html.H3("История расчетов", className="section-title"),
            html.Div(id="table-container", children=create_history_table(base_dir), className="section-block"),
            html.H3("Графики результатов", className="section-title"),
            html.Div(id="plots-container", children=build_plots_panel(base_dir, [])),
        ],
    )
