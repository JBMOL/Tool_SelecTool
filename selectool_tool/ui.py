import maya.cmds as cmds

from .core import SelectionManager as SelectionManagerCore
from .constants import TOOL_AUTHOR, TOOL_DATE, TOOL_NAME, TOOL_VERSION, WINDOW_NAME
from . import styles


class SelectionManager(SelectionManagerCore):
	def setup_ui(self):
		"""Configures the graphical user interface"""
		if cmds.window(WINDOW_NAME, exists=True):
			cmds.deleteUI(WINDOW_NAME)

		riggingTool_window = cmds.window(
			WINDOW_NAME,
			title=f"{TOOL_NAME} V{TOOL_VERSION}",
			widthHeight=(284, 450),
			sizeable=False,
		)
		cmds.columnLayout(adjustableColumn=True, columnOffset=("both", 12))
		cmds.separator(style='none', height=8)

		cmds.rowLayout(numberOfColumns=2, adjustableColumn=1)
		styles.tag(cmds.text(
			label=TOOL_NAME,
			annotation=f"{TOOL_AUTHOR} | {TOOL_DATE}",
			align="left",
		), "appName")
		styles.tag(cmds.text(label=f"V{TOOL_VERSION}", align="right"), "hint")
		cmds.setParent("..")
		cmds.separator(style='none', height=12)
		styles.tag(cmds.text(label="SAVE SINGLE SELECTION", align="left"), "sectionLabel")
		cmds.separator(style='none', height=8)

		#Layout of buttons to manage the selection
		cmds.rowLayout(numberOfColumns=2, adjustableColumn=2)
		cmds.button(label="Create Selection", command=self.selection_print, width=125)
		cmds.button(label="Call Selection", command=self.selection_select, width=125)
		cmds.setParent("..")
		cmds.separator(style='none', height=12)

		styles.tag(cmds.text(label="SELECTION DICTIONARY", align="left"), "sectionLabel")
		cmds.separator(style='none', height=8)

		#Buttons for saving and deleting selections
		cmds.rowLayout(numberOfColumns=3, adjustableColumn=3)
		styles.tag(cmds.button(label="Save", command=self.save_selection, width=80), "accent")
		cmds.button(label="Remove", command=self.delete_selection, width=80)
		cmds.button(label="Rename", command=self.rename_selection, width=77)
		cmds.setParent("..")

		cmds.separator(style='none', height=8)

		#Drop-down menu to load saved selections
		cmds.optionMenu(self.dropdown_name, width=250, changeCommand=self.load_selection)
		cmds.separator(style='none', height=8)

		styles.tag(cmds.button(label="Load Selected", command=self.load_selected), "confirm")
		cmds.separator(style='none', height=16)

		#Checkbox to keep the previous selection
		cmds.checkBox(self.checkbox_name, label="Maintain pre-selection", value=False)
		cmds.separator(style='none', height=6)

		#Checkbox to create a Display Layer when saving a selection
		cmds.checkBox(self.checkbox_layer_name, label="Create Display Layer", value=False)

		cmds.separator(style='none', height=16)
		styles.tag(cmds.button(label="Delete All Display Layers...", command=self.deletelayers), "danger")
		cmds.separator(style='none', height=12)

		styles.tag(cmds.text(label="SAVE AND LOAD SELECTIONS", align="left"), "sectionLabel")
		cmds.separator(style='none', height=8)

		cmds.rowLayout(numberOfColumns=2, adjustableColumn=2)
		cmds.button(label="Export Selections", command=self.export_selections, width=125)
		cmds.button(label="Import Selections", command=self.import_selections, width=125)
		cmds.setParent("..")
		cmds.separator(style='none', height=18)

		styles.apply(riggingTool_window)
		cmds.showWindow(riggingTool_window)

