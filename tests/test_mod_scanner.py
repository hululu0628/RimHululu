"""Tests for mod scanner and config service."""
import os
import tempfile
import pytest


def _make_mock_mod(path: str, package_id: str, name: str, **kwargs):
    """Create a minimal About/About.xml for testing."""
    about_dir = os.path.join(path, "About")
    os.makedirs(about_dir)

    xml = f'<?xml version="1.0"?>\n<ModMetaData>\n'
    xml += f'  <packageId>{package_id}</packageId>\n'
    xml += f'  <name>{name}</name>\n'

    if "supported_versions" in kwargs:
        xml += '  <supportedVersions>\n'
        for v in kwargs["supported_versions"]:
            xml += f'    <li>{v}</li>\n'
        xml += '  </supportedVersions>\n'

    if "dependencies" in kwargs:
        xml += '  <modDependencies>\n'
        for dep in kwargs["dependencies"]:
            xml += f'    <li><packageId>{dep}</packageId></li>\n'
        xml += '  </modDependencies>\n'

    if "load_after" in kwargs:
        xml += '  <loadAfter>\n'
        for la in kwargs["load_after"]:
            xml += f'    <li>{la}</li>\n'
        xml += '  </loadAfter>\n'

    if "load_before" in kwargs:
        xml += '  <loadBefore>\n'
        for lb in kwargs["load_before"]:
            xml += f'    <li>{lb}</li>\n'
        xml += '  </loadBefore>\n'

    if "incompatible_with" in kwargs:
        xml += '  <incompatibleWith>\n'
        for ic in kwargs["incompatible_with"]:
            xml += f'    <li>{ic}</li>\n'
        xml += '  </incompatibleWith>\n'

    xml += '</ModMetaData>'

    with open(os.path.join(about_dir, "About.xml"), "w") as f:
        f.write(xml)


class TestModScanner:
    def test_parse_about_xml(self):
        from src.services.mod_scanner import _parse_about_xml
        with tempfile.TemporaryDirectory() as tmp:
            mod_dir = os.path.join(tmp, "TestMod")
            os.makedirs(mod_dir)
            _make_mock_mod(mod_dir, "test.author.coolmod", "Cool Mod",
                           supported_versions=["1.4", "1.5"],
                           dependencies=["brrainz.harmony"],
                           load_after=["ludeon.rimworld"],
                           incompatible_with=["bad.mod"])

            about = os.path.join(mod_dir, "About", "About.xml")
            mod = _parse_about_xml(about, mod_dir, "local")

            assert mod.package_id == "test.author.coolmod"
            assert mod.name == "Cool Mod"
            assert mod.supported_versions == ["1.4", "1.5"]
            assert mod.dependencies == ["brrainz.harmony"]
            assert mod.load_after == ["ludeon.rimworld"]
            assert mod.incompatible_with == ["bad.mod"]
            assert mod.source == "local"
            assert mod.source_path == mod_dir

    def test_parse_malformed_about_xml(self):
        from src.services.mod_scanner import _parse_about_xml
        with tempfile.TemporaryDirectory() as tmp:
            mod_dir = os.path.join(tmp, "BadMod")
            os.makedirs(mod_dir)
            about_dir = os.path.join(mod_dir, "About")
            os.makedirs(about_dir)
            with open(os.path.join(about_dir, "About.xml"), "w") as f:
                f.write("this is not xml <<<<")

            mod = _parse_about_xml(os.path.join(about_dir, "About.xml"), mod_dir, "local")
            assert "BadMod" in mod.package_id
            assert mod.name == "BadMod"

    def test_filter_by_version(self):
        from src.services.mod_scanner import _filter_by_version
        from src.models.mod import ModInfo

        m1 = ModInfo("test.a", "A", "path", supported_versions=["1.4", "1.5"])
        m2 = ModInfo("test.b", "B", "path", supported_versions=["1.3"])
        m3 = ModInfo("test.c", "C", "path", supported_versions=[])

        result = _filter_by_version([m1, m2, m3], "1.5.4243")
        ids = {m.package_id for m in result}
        assert "test.a" in ids      # matches 1.5
        assert "test.b" not in ids  # only 1.3
        assert "test.c" in ids      # no version restriction


class TestConfigService:
    def test_write_and_read(self):
        from src.services.config_service import write_mods_config, read_mods_config
        from src.models.instance import GameInstance

        with tempfile.TemporaryDirectory() as tmp:
            inst = GameInstance(
                name="test", game_path="D:/fake",
                save_data_path=tmp, detected_version="1.5.4243"
            )

            os.makedirs(os.path.join(tmp, "Config"), exist_ok=True)
            write_mods_config(inst,
                              active_mods=["ludeon.rimworld", "hugslib", "mod.xyz"],
                              known_expansions=["Royalty"])

            cfg = read_mods_config(inst)
            assert cfg is not None
            assert cfg.game_version == "1.5.4243"
            assert cfg.active_mods == ["ludeon.rimworld", "hugslib", "mod.xyz"]
            assert cfg.known_expansions == ["Royalty"]
