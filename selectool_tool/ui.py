import maya.cmds as cmds

from .core import SelectionManager as SelectionManagerCore
from .constants import TOOL_AUTHOR, TOOL_DATE, TOOL_NAME, TOOL_VERSION, WINDOW_NAME


class SelectionManager(SelectionManagerCore):
	def setup_ui(self):
		"""Configures the graphical user interface"""
		if cmds.window(WINDOW_NAME, exists=True):
			cmds.deleteUI(WINDOW_NAME)

		riggingTool_window = cmds.window(
			WINDOW_NAME,
			title=f"{TOOL_NAME} V{TOOL_VERSION}",
			widthHeight=(250, 370),
			sizeable=False,
		)
		cmds.columnLayout(adjustableColumn=True)

		cmds.text(
			label=f"~{TOOL_NAME}~",
			annotation=f"{TOOL_AUTHOR} | {TOOL_DATE}",
			font="boldLabelFont",
		)
		cmds.separator(style='in', height=10)
		cmds.text(label="~Save Single Selection~")
		cmds.separator(style='in', height=10)

		#Layout of buttons to manage the selection
		cmds.rowLayout(numberOfColumns=2, adjustableColumn=2)
		cmds.button(label="Create Selection", command=self.selection_print, width=125)
		cmds.button(label="Call Selection", command=self.selection_select, width=125)
		cmds.setParent("..")
		cmds.separator(style='in', height=10)

		cmds.text(label="~Selection Dictionary~")
		cmds.text("<i>Selection options:</i>")
		cmds.separator(style='in', height=10)

		#Buttons for saving and deleting selections
		cmds.rowLayout(numberOfColumns=3, adjustableColumn=3)
		cmds.button(label="Save", command=self.save_selection, width=80)
		cmds.button(label="Remove", command=self.delete_selection, width=80)
		cmds.button(label="Rename", command=self.rename_selection, width=77)
		cmds.setParent("..")

		cmds.separator(style='in', height=10)

		#Drop-down menu to load saved selections
		cmds.optionMenu(self.dropdown_name, width=250, changeCommand=self.load_selection)
		cmds.separator(style='in', height=10)
		
		cmds.button(label="Load Selected", command=self.load_selected)
		cmds.separator(style='in', height=10)

		#Checkbox to keep the previous selection
		cmds.checkBox(self.checkbox_name, label="Maintain pre-selection", value=False)

		#Checkbox to create a Display Layer when saving a selection
		self.checkbox_layer_name = "createLayerCheckbox"
		cmds.checkBox(self.checkbox_layer_name, label="Create Display Layer", value=False)

		cmds.separator(style='in', height=10)
		cmds.button(label="Delete All Display Layers...", command=self.deletelayers)
		
		cmds.separator(style='in', height=10)
		cmds.text(label="~Save and Load Selections~")
		cmds.separator(style='in', height=10)

		cmds.rowLayout(numberOfColumns=2, adjustableColumn=2)
		cmds.button(label="Export Selections", command=self.export_selections, width=125)
		cmds.button(label="Import Selections", command=self.import_selections, width=125)
		cmds.setParent("..")
		cmds.separator(style='in', height=10)
		

		
		cmds.showWindow(riggingTool_window)

