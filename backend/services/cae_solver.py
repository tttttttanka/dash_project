import math
from pathlib import Path

from caeproject import CAEProject
from caetask import APDLTask


MODEL_FILE = Path(__file__).resolve().parents[1] / "models" / "square_compression.inp"
ANSYS_VERSION = "261"


class Task:
    def __init__(self, params: dict, index: int, log_path: str, results_path: str):
        self.params = params
        self.index = index
        self.log_path = Path(log_path)
        self.results_path = Path(results_path)
        self.log_path.parent.mkdir(parents=True, exist_ok=True)

    def log(self, text: str):
        with self.log_path.open("a", encoding="utf-8") as log_file:
            log_file.write(text + "\n")

    def _parameter(self, name: str) -> float:
        try:
            value = float(self.params[name])
        except (KeyError, TypeError, ValueError) as error:
            raise ValueError(f"Параметр {name} должен быть числом.") from error
        if not math.isfinite(value):
            raise ValueError(f"Параметр {name} должен быть конечным числом.")
        return value

    def _append_solver_diagnostics(self, log_path: Path | None):
        if log_path is None or not log_path.is_file():
            return
        lines = log_path.read_text(encoding="utf-8", errors="replace").splitlines()
        keywords = ("error", "license", "failed", "warning")
        diagnostics = [line for line in lines if any(word in line.casefold() for word in keywords)]
        excerpt = diagnostics[-30:] if diagnostics else lines[-40:]
        self.log("Фрагмент лога ANSYS:\n" + "\n".join(excerpt))

    def solve(self):
        self.log(f"Серия {self.index + 1}: подготавливаю расчёт ANSYS MAPDL.")
        h1 = self._parameter("H1")
        displacement = self._parameter("U")
        if h1 <= 0:
            raise ValueError("Размер стороны H1 должен быть больше нуля.")

        if not MODEL_FILE.is_file():
            raise FileNotFoundError(f"Не найден APDL-файл модели: {MODEL_FILE}")

        run_dir = self.log_path.parent
        project = CAEProject.from_existing_dir(run_dir)
        case = project.create_case()
        case.parameters.geometry.H1 = h1
        case.parameters.geometry.H1.units = "m"
        case.parameters.loads.U = displacement
        case.parameters.loads.U.units = "m"
        case.add_files_to_case([MODEL_FILE])

        parameters_file = case.parameters_save(
            filename="square_compression.parm",
            format_type="APDL",
            new_system="SI",
        )
        task = case.create_task(
            APDLTask,
            "square_compression",
            input_file=MODEL_FILE.name,
            parameters_file=parameters_file,
            log_file_name="log_square_compression.log",
            results_files_names=["RESULTS.csv"],
        )
        task.application_version = ANSYS_VERSION
        task.cores = 1
        case.save_config()

        solver_log = case.path / task.log_file_name
        self.log(
            f"Серия {self.index + 1}: запускаю ANSYS MAPDL "
            f"для H1={h1} м, U={displacement} м."
        )
        try:
            project.solve(max_workers=1)
            results = project.get_results()
            missing_columns = {"H1", "U", "S"} - set(results.columns)
            if results.empty or missing_columns:
                missing = ", ".join(sorted(missing_columns))
                raise RuntimeError(
                    "ANSYS не вернул ожидаемые результаты."
                    + (f" Не найдены столбцы: {missing}." if missing else "")
                )
            results.to_csv(self.results_path, index=False)
        except Exception:
            self._append_solver_diagnostics(solver_log)
            raise

        stress_values = ", ".join(f"{value:g}" for value in results["S"])
        self.log(f"Серия {self.index + 1} завершена. Напряжение S: {stress_values} Па.")
