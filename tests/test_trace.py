import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "app"))
import analyzer  # noqa: E402


def test_trace_records_normal_run():
    t = analyzer.trace_execution("x = 1\nprint('hi', x)\n")
    assert t["ok"] is True
    assert "".join(t["printed"]) == "hi 1\n"


def test_sys_exit_zero_is_a_successful_run():
    t = analyzer.trace_execution("import sys\nx = 1\nprint('hi', x)\nsys.exit(0)\n")
    assert t["ok"] is True
    assert t["error"] is None
    assert "".join(t["printed"]) == "hi 1\n"
    assert t["events"]


def test_bare_system_exit_is_a_successful_run():
    t = analyzer.trace_execution("print('done')\nraise SystemExit\n")
    assert t["ok"] is True
    assert "".join(t["printed"]) == "done\n"


def test_nonzero_exit_reports_the_status_but_keeps_the_trace():
    t = analyzer.trace_execution("print('bye')\nraise SystemExit(2)\n")
    assert t["ok"] is False
    assert t["error"] == "SystemExit: 2"
    assert "".join(t["printed"]) == "bye\n"
    assert t["events"]


def test_analyze_reports_output_for_script_that_exits():
    r = analyzer.analyze("import sys\nprint('hi')\nsys.exit()\n")
    assert r["ok"] is True
    assert r["meta"]["ranSuccessfully"] is True
    assert r["meta"]["programOutput"] == "hi"
