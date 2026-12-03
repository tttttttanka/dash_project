import json

import pytest

from backend.services import cae_solver


def test_task_configures_apdl_case_and_writes_history_csv(tmp_path, monkeypatch):
    def fake_solve(project, max_workers):
        assert max_workers == 1
        for case in project.cases.values():
            (case.path / "RESULTS.csv").write_text("S\n-4e10\n", encoding="utf-8")

    monkeypatch.setattr(cae_solver.CAEProject, "solve", fake_solve)
    run_dir = tmp_path / "run"
    task = cae_solver.Task(
        {"H1": 0.1, "U": 0.01},
        0,
        str(run_dir / "log.txt"),
        str(run_dir / "results.csv"),
    )

    task.solve()

    case_dir = next(path for path in run_dir.iterdir() if path.is_dir())
    config = json.loads((case_dir / "case_config.json").read_text(encoding="utf-8"))
    assert config["tasks"][0]["application_version"] == "261"
    assert config["tasks"][0]["results_files_names"] == ["RESULTS.csv"]
    assert (case_dir / "square_compression.inp").is_file()
    parameters = (case_dir / "square_compression.parm").read_text(encoding="utf-8")
    assert "H1=0.1" in parameters
    assert "U=0.01" in parameters

    result = (run_dir / "results.csv").read_text(encoding="utf-8")
    assert "H1,U,S,ID" in result
    assert "0.1,0.01,-40000000000.0" in result
    assert "завершена" in (run_dir / "log.txt").read_text(encoding="utf-8")


def test_task_rejects_nonpositive_model_width(tmp_path, monkeypatch):
    def fail_if_called(*_args, **_kwargs):
        pytest.fail("The solver must not start for an invalid width.")

    monkeypatch.setattr(cae_solver.CAEProject, "solve", fail_if_called)
    task = cae_solver.Task(
        {"H1": 0, "U": 0.01},
        0,
        str(tmp_path / "log.txt"),
        str(tmp_path / "results.csv"),
    )

    with pytest.raises(ValueError, match="H1"):
        task.solve()
