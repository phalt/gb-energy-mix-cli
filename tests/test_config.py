import json

from gbeng import config


def test_load_without_file_is_empty():
    assert config.load() == {}


def test_save_then_load(config_home):
    config.save(theme="nord")
    assert config.load() == {"theme": "nord"}
    assert config.config_path() == config_home / "gbeng" / "config.json"


def test_save_keeps_other_settings():
    config.save(theme="nord", other=1)
    config.save(theme="dracula")
    assert config.load() == {"theme": "dracula", "other": 1}


def test_broken_file_is_ignored():
    path = config.config_path()
    path.parent.mkdir(parents=True)
    path.write_text("{not json")
    assert config.load() == {}
    path.write_text(json.dumps(["a list"]))
    assert config.load() == {}


def test_failed_write_is_ignored(config_home):
    (config_home / "gbeng").write_text("a file where the folder should be")
    config.save(theme="nord")
    assert config.load() == {}
