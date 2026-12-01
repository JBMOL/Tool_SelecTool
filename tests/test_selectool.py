import importlib.util
import json
from pathlib import Path
import sys
import tempfile
import types
import unittest
from unittest import mock


ROOT = Path(__file__).resolve().parents[1]


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class SelectionTests(unittest.TestCase):
    def setUp(self):
        self.cmds = mock.MagicMock()
        maya = types.ModuleType("maya")
        maya.cmds = self.cmds
        self.modules = mock.patch.dict(sys.modules, {"maya": maya, "maya.cmds": self.cmds})
        self.modules.start()
        self.addCleanup(self.modules.stop)
        package = types.ModuleType("selectool_tool")
        package.__path__ = [str(ROOT / "selectool_tool")]
        sys.modules["selectool_tool"] = package
        constants = load_module("selectool_tool.constants", ROOT / "selectool_tool" / "constants.py")
        sys.modules["selectool_tool.constants"] = constants
        core = load_module("selectool_tool.core", ROOT / "selectool_tool" / "core.py")

        class Manager(core.SelectionManager):
            def setup_ui(self):
                self.checkbox_layer_name = "layer"

            def update_dropdown(self):
                pass

        self.manager = Manager()
        self.cmds.workspace.return_value = str(ROOT)

    def test_import_validates_before_merging_and_cancel_is_silent(self):
        self.manager.stored_selections = {"old": ["cube"]}
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "selections.json"
            self.cmds.fileDialog2.return_value = [str(path)]
            path.write_text('{"new": ["sphere"]}', encoding="utf-8")
            self.manager.import_selections()
            self.assertEqual(self.manager.stored_selections, {"old": ["cube"], "new": ["sphere"]})
            path.write_text('{"bad": "not a list"}', encoding="utf-8")
            self.manager.import_selections()
            self.assertEqual(self.manager.stored_selections, {"old": ["cube"], "new": ["sphere"]})
            self.cmds.warning.assert_called_once()
            self.cmds.warning.reset_mock()
            self.cmds.fileDialog2.return_value = None
            self.manager.import_selections()
            self.cmds.warning.assert_not_called()

    def test_layer_collision_does_not_delete_existing_layer(self):
        self.cmds.ls.return_value = ["cube"]
        self.cmds.checkBox.return_value = True
        self.cmds.objExists.return_value = True
        self.manager.get_input_dialog = mock.Mock(return_value="Test")
        self.manager.save_selection()
        self.assertEqual(self.manager.stored_selections, {"Test": ["cube"]})
        self.cmds.delete.assert_not_called()
        self.cmds.createDisplayLayer.assert_not_called()
        self.cmds.warning.assert_called_once()

    def test_deleting_layers_requires_confirmation(self):
        self.cmds.ls.return_value = ["defaultLayer", "layer1"]
        self.cmds.confirmDialog.return_value = "Cancel"
        self.manager.deletelayers()
        self.cmds.delete.assert_not_called()
        self.cmds.confirmDialog.return_value = "Delete"
        self.manager.deletelayers()
        self.cmds.delete.assert_called_once_with(["layer1"])

    def test_load_skips_missing_objects_and_preserves_selection(self):
        self.manager.stored_selections = {"test": ["cube", "missing"]}
        self.cmds.checkBox.return_value = True
        self.cmds.objExists.side_effect = lambda name: name == "cube"
        self.manager.load_selection("test")
        self.cmds.select.assert_called_once_with(["cube"], add=True)
        self.cmds.warning.assert_called_once()

    def test_export_writes_portable_json(self):
        self.manager.stored_selections = {"rig": ["cube", "sphere"]}
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "selections.json"
            self.cmds.fileDialog2.return_value = [str(path)]
            self.manager.export_selections()
            self.assertEqual(json.loads(path.read_text(encoding="utf-8")), self.manager.stored_selections)


class InstallerTests(unittest.TestCase):
    def test_existing_unrelated_package_is_not_overwritten(self):
        cmds = mock.MagicMock()
        maya = types.ModuleType("maya")
        maya.cmds = cmds
        maya.mel = mock.MagicMock()
        with tempfile.TemporaryDirectory() as temp, \
                mock.patch.dict(sys.modules, {"maya": maya, "maya.cmds": cmds, "maya.mel": maya.mel}):
            destination = Path(temp) / "selectool_tool"
            destination.mkdir()
            marker = destination / "__init__.py"
            marker.write_text("# another package\n", encoding="utf-8")
            cmds.internalVar.return_value = temp
            installer = load_module("selectool_installer_test", ROOT / "install_selectool.py")
            with self.assertRaises(RuntimeError):
                installer.onMayaDroppedPythonFile()
            self.assertEqual(marker.read_text(encoding="utf-8"), "# another package\n")
            self.assertEqual(cmds.confirmDialog.call_args.kwargs["title"], "SelecTool Installation Error")
            self.assertFalse((destination / "core.py").exists())

    def test_install_and_reinstall_update_shelf_and_launcher(self):
        cmds = mock.MagicMock()
        mel = mock.MagicMock()
        maya = types.ModuleType("maya")
        maya.cmds = cmds
        maya.mel = mel
        with tempfile.TemporaryDirectory() as temp, \
                mock.patch.dict(sys.modules, {"maya": maya, "maya.cmds": cmds, "maya.mel": mel}), \
                mock.patch.object(sys, "path", list(sys.path)):
            cmds.internalVar.return_value = temp
            cmds.shelfTabLayout.return_value = "Shelf1"
            mel.eval.return_value = "ShelfTop"
            cmds.window.return_value = False
            children = iter([[], ["button1"]])
            cmds.shelfLayout.side_effect = lambda *args, **kwargs: (
                True if kwargs.get("exists") or kwargs.get("edit") else next(children)
            )
            cmds.shelfButton.side_effect = lambda *args, **kwargs: (
                "Open SelecTool" if kwargs.get("query") else True
            )
            installer = load_module("selectool_installer_test", ROOT / "install_selectool.py")
            installer.onMayaDroppedPythonFile()
            installer.onMayaDroppedPythonFile()
            self.assertTrue((Path(temp) / "selectool_tool" / "ui.py").is_file())
            self.assertTrue((Path(temp) / "selectool_tool" / "constants.py").is_file())
            self.assertTrue((Path(temp) / "SelecTool_Launcher.py").is_file())
            self.assertTrue((Path(temp) / "selectool_tool" / "icons" / "selecTool.png").is_file())
            created = [call for call in cmds.shelfButton.call_args_list if call.kwargs.get("parent")]
            self.assertEqual(len(created), 2)
            self.assertEqual(created[-1].kwargs["image"], str(Path(temp) / "selectool_tool" / "icons" / "selecTool.png"))
            self.assertEqual(created[-1].kwargs["bgc"], (0.85, 0.85, 0.85))
            cmds.deleteUI.assert_called_once_with("button1")
            self.assertEqual(cmds.confirmDialog.call_args.kwargs["title"], "SelecTool Installer")
            exec(created[-1].kwargs["command"], {})
            cmds.showWindow.assert_called_once()

    def test_missing_shelf_reports_partial_installation(self):
        cmds = mock.MagicMock()
        maya = types.ModuleType("maya")
        maya.cmds = cmds
        maya.mel = mock.MagicMock()
        with tempfile.TemporaryDirectory() as temp, \
                mock.patch.dict(sys.modules, {"maya": maya, "maya.cmds": cmds, "maya.mel": maya.mel}), \
                mock.patch.object(sys, "path", list(sys.path)):
            cmds.internalVar.return_value = temp
            cmds.shelfTabLayout.return_value = None
            installer = load_module("selectool_installer_test", ROOT / "install_selectool.py")
            installer.onMayaDroppedPythonFile()
            self.assertTrue((Path(temp) / "SelecTool_Launcher.py").is_file())
            self.assertIn("Shelf button could not be created", cmds.confirmDialog.call_args.kwargs["message"])


if __name__ == "__main__":
    unittest.main()
