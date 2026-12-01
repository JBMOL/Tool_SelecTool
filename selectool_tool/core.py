import maya.cmds as cmds
import json

from .constants import CHECKBOX_NAME, DROPDOWN_NAME, LAYER_CHECKBOX_NAME, WINDOW_NAME


class SelectionManager:
	def __init__(self):
		"""Initializes the selection manager with an empty dictionary"""
		self.stored_selections = {}
		self.selected_elements = []
		self.window_name = WINDOW_NAME
		self.dropdown_name = DROPDOWN_NAME
		self.checkbox_name = CHECKBOX_NAME
		self.checkbox_layer_name = LAYER_CHECKBOX_NAME
		self.setup_ui()

	def selection_print(self, *args):
		"""Prints and saves the currently selected items"""
		self.selected_elements = cmds.ls(selection=True)
		if self.selected_elements:
			print("Selection created:", self.selected_elements)
		else:
			cmds.warning("No items selected")

	def selection_select(self, *args):
		"""Selects previously saved items"""
		if self.selected_elements:
			cmds.select(self.selected_elements)
			print("Selection loaded:", self.selected_elements)
		else:
			cmds.warning("No items selected for selection")

	def save_selection(self, *args):
		"""Saves the current selection and optionally creates a Display Layer"""
		current_selection = cmds.ls(selection=True)
		if not current_selection:
			cmds.warning("No objects selected to save")
			return

		#Generate default name
		base_name = "Selection"
		num = 1
		while f"{base_name}_{num:02d}" in self.stored_selections:
			num += 1
		default_name = f"{base_name}_{num:02d}"

		#Ask the user for a name with corrected formatting
		name = self.get_input_dialog("Save Selection", "Enter a name for the selection:", default_name)

		if name:
			self.stored_selections[name] = current_selection
			print(f"Selection '{name}' successfully saved: {current_selection}")
			self.update_dropdown()

			#Check if the user wants to create a Display Layer
			create_layer = cmds.checkBox(self.checkbox_layer_name, query=True, value=True)
			if create_layer:
				#Avoid gaps in the Display Layer
				layer_name = f"Layer_{name.replace(' ', '_')}"  

				if cmds.objExists(layer_name):
					cmds.warning(f"The selection was saved, but '{layer_name}' already exists. The layer was not changed.")
					return

				#Create the Display Layer
				try:
					new_layer = cmds.createDisplayLayer(name=layer_name, number=1, empty=True)
					print(f"Display Layer '{new_layer}' successfully created")
				except RuntimeError:
					cmds.warning(f"Display Layer could not be created '{layer_name}'.")
					return

				#Filters out valid objects before adding them
				valid_objects = [obj for obj in current_selection if cmds.objExists(obj)]
				if valid_objects:
					cmds.editDisplayLayerMembers(new_layer, valid_objects, noRecurse=True)
					print(f"Objects added to '{new_layer}': {valid_objects}")
				else:
					cmds.warning(f"There are no valid objects to add to '{layer_name}'.")

	def rename_selection(self, *args):
		"""Allows you to rename a saved selection"""
		if not self.stored_selections:
			cmds.warning("No saved selections to rename")
			return
		selected_name = cmds.optionMenu(self.dropdown_name, query=True, value=True)

		if selected_name not in self.stored_selections:
			cmds.warning(f"No '{selected_name}' selection found for renaming")
			return

		#Request a new name from the user
		new_name = self.get_input_dialog("Rename Selection", f"Enter a new name for '{selected_name}':", selected_name)

		if new_name and new_name != selected_name:
			if new_name in self.stored_selections:
				cmds.warning(f"The name  '{new_name}' already exists. Please choose another one")
			else:
				self.stored_selections[new_name] = self.stored_selections.pop(selected_name)
				print(f"Selection '{selected_name}' renamed to '{new_name}'.")
				self.update_dropdown()

	def load_selection(self, selection_name, *args):
		"""Loads a saved selection, checking if the objects still exist"""
		if selection_name not in self.stored_selections:
			cmds.warning(f"The selection '{selection_name}' was not found")
			return

		keep_selection = cmds.checkBox(self.checkbox_name, query=True, value=True)
		saved_objects = self.stored_selections[selection_name]

		#Filter out the objects that still exist in the scene.
		existing_objects = [obj for obj in saved_objects if cmds.objExists(obj)]

		if not existing_objects:
			cmds.warning(f"The selection '{selection_name}' cannot be loaded because all its objects have been deleted")
			return

		#Select only objects that still exist
		if keep_selection:
			cmds.select(existing_objects, add=True)
			print(f"Selection '{selection_name}' added: {existing_objects}")
		else:
			cmds.select(existing_objects)
			print(f"Selection '{selection_name}' loaded: {existing_objects}")

		#Notify if some objects have been deleted
		missing_objects = set(saved_objects) - set(existing_objects)
		if missing_objects:
			cmds.warning(f"The following objects of the selection '{selection_name}' no longer exist: {missing_objects}")

	def delete_selection(self, *args):
		"""Removes a saved selection from the dictionary."""
		if not self.stored_selections:
			cmds.warning("No saved selections to remove")
			return
		selected_name = cmds.optionMenu(self.dropdown_name, query=True, value=True)
		if selected_name in self.stored_selections:
			del self.stored_selections[selected_name]
			print(f"Selection '{selected_name}' deleted")
			self.update_dropdown()
		else:
			cmds.warning(f"Selection '{selected_name}' could not be found for deletion")

	def update_dropdown(self):
		"""Updates the drop-down menu with saved selections"""
		menu_items = cmds.optionMenu(self.dropdown_name, query=True, itemListLong=True)
		if menu_items:
			for item in menu_items:
				cmds.deleteUI(item)

		for name in self.stored_selections:
			cmds.menuItem(parent=self.dropdown_name, label=name)

	def get_input_dialog(self, title, message, default_text=""):
		"""Opens a dialog box for entering text with a default value"""
		result = cmds.promptDialog(
			title=title,
			message=message,
			button=["Save", "Cancel"],
			defaultButton="Save",
			cancelButton="Cancel",
			dismissString="Cancel",
			text=default_text  #Sets the default value
		)
		if result == "Save":
			return cmds.promptDialog(query=True, text=True)
		return None

	def export_selections(self, *args):
		"""Exports the saved selections to a JSON file."""
		if not self.stored_selections:
			cmds.warning("No saved selections for export")
			return

		default_folder = cmds.workspace(query=True, rootDirectory=True)
		file_path = cmds.fileDialog2(fileFilter="JSON Files (*.json)", dialogStyle=2, fileMode=0, dir=default_folder)

		if file_path:
			try:
				with open(file_path[0], 'w', encoding='utf-8') as file:
					json.dump(self.stored_selections, file, indent=4, ensure_ascii=False)
			except OSError as error:
				cmds.warning(f"Could not export selections: {error}")
				return
			print(f"Selections successfully exported to: {file_path[0]}")

	def import_selections(self, *args):
		"""Imports selections from a JSON file."""
		default_folder = cmds.workspace(query=True, rootDirectory=True)
		file_path = cmds.fileDialog2(fileFilter="JSON Files (*.json)", dialogStyle=2, fileMode=1, dir=default_folder)

		if not file_path:
			return
		try:
			with open(file_path[0], 'r', encoding='utf-8') as file:
				imported_data = json.load(file)
		except (OSError, UnicodeError, json.JSONDecodeError) as error:
			cmds.warning(f"Could not import selections: {error}")
			return
		if not isinstance(imported_data, dict) or not all(
			isinstance(name, str) and isinstance(objects, list)
			and all(isinstance(obj, str) for obj in objects)
			for name, objects in imported_data.items()
		):
			cmds.warning("Invalid selections file: expected an object mapping names to lists of strings.")
			return
		self.stored_selections.update(imported_data)
		print(f"Selections successfully imported from: {file_path[0]}")
		self.update_dropdown()
			
	def deletelayers(self, *args):
		layers = [layer for layer in (cmds.ls(type="displayLayer") or []) if layer != "defaultLayer"]
		if not layers:
			cmds.warning("No display layers to delete")
			return
		answer = cmds.confirmDialog(
			title="Delete Display Layers",
			message=f"Delete all {len(layers)} display layers in the scene?",
			button=["Delete", "Cancel"],
			defaultButton="Cancel",
			cancelButton="Cancel",
			dismissString="Cancel",
		)
		if answer == "Delete":
			cmds.delete(layers)
			print("Display layers deleted")

	def load_selected(self, *args):
		if not self.stored_selections:
			cmds.warning("No saved selections to load")
			return
		self.load_selection(cmds.optionMenu(self.dropdown_name, query=True, value=True))

		
