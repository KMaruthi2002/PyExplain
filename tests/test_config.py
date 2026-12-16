import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "app"))
import config  # noqa: E402


def _use_tmp_config(monkeypatch, tmp_path):
    path = tmp_path / "config.json"
    monkeypatch.setattr(config, "CONFIG_PATH", str(path))
    return path


def test_load_returns_defaults_when_file_missing(monkeypatch, tmp_path):
    _use_tmp_config(monkeypatch, tmp_path)
    assert config.load() == config.DEFAULTS


def test_load_survives_corrupt_file(monkeypatch, tmp_path):
    path = _use_tmp_config(monkeypatch, tmp_path)
    path.write_text("{not json", encoding="utf-8")
    assert config.load() == config.DEFAULTS


def test_save_ignores_unknown_keys_and_blank_values(monkeypatch, tmp_path):
    path = _use_tmp_config(monkeypatch, tmp_path)
    config.save({"anthropic_key": "sk-test", "style": "", "engine": None, "bogus": 1})
    saved = json.loads(path.read_text(encoding="utf-8"))
    assert saved["anthropic_key"] == "sk-test"
    assert saved["style"] == config.DEFAULTS["style"]
    assert saved["engine"] == config.DEFAULTS["engine"]
    assert "bogus" not in saved


def test_save_keeps_existing_values_when_updating_another_field(monkeypatch, tmp_path):
    _use_tmp_config(monkeypatch, tmp_path)
    config.save({"anthropic_key": "sk-test"})
    cfg = config.save({"target_sec": 120})
    assert cfg["anthropic_key"] == "sk-test"
    assert cfg["target_sec"] == 120


def test_status_never_exposes_keys(monkeypatch, tmp_path):
    _use_tmp_config(monkeypatch, tmp_path)
    config.save({"anthropic_key": "sk-secret", "elevenlabs_key": "el-secret"})
    st = config.status()
    assert st["has_anthropic"] is True
    assert st["has_elevenlabs"] is True
    assert "sk-secret" not in json.dumps(st)
    assert "el-secret" not in json.dumps(st)
