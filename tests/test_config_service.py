"""Tests for config store JSON persistence."""
import tempfile
import os


class TestConfigStore:
    def test_save_and_load_instance(self):
        from src.data import config_store
        from src.models.instance import GameInstance

        inst = GameInstance(
            name="TestInstance",
            game_path="D:/Games/RimWorld",
            instance_type="local",
            detected_version="1.5.4243",
        )

        config_store.save_instance(inst)
        loaded = config_store.load_instance(inst.id)

        assert loaded is not None
        assert loaded.id == inst.id
        assert loaded.name == "TestInstance"
        assert loaded.game_path == "D:/Games/RimWorld"
        assert loaded.detected_version == "1.5.4243"

        # Cleanup
        config_store.delete_instance_file(inst.id)

    def test_list_instances(self):
        from src.data import config_store
        from src.models.instance import GameInstance

        i1 = GameInstance(name="A", game_path="D:/a")
        i2 = GameInstance(name="B", game_path="D:/b")

        config_store.save_instance(i1)
        config_store.save_instance(i2)

        ids = config_store.list_instance_ids()
        assert i1.id in ids
        assert i2.id in ids

        config_store.delete_instance_file(i1.id)
        config_store.delete_instance_file(i2.id)

    def test_settings_roundtrip(self):
        from src.data import config_store
        from src.models.config import AppSettings

        s = AppSettings(language="zh_CN", theme="dark", instances=["abc", "def"])
        config_store.save_settings(s)

        loaded = config_store.load_settings()
        assert loaded.language == "zh_CN"
        assert loaded.theme == "dark"
        assert loaded.instances == ["abc", "def"]
