SelecTool (Modular)

INSTALLATION IN MAYA
--------------------
1. Extract the ZIP file, keeping the installer, launcher and package together.
2. In Maya, drag install_selectool.py onto the viewport.
3. The installer copies SelecTool_Launcher.py and the selectool_tool package
   into Maya's user scripts folder.
4. A SelecTool button is added to the currently selected Shelf.

Requires Maya with Python 3 and its graphical interface.
The installer can be run again to update the installed files.
It will not overwrite an unrelated selectool_tool package or launcher.

MANUAL LAUNCH
-------------
If you prefer, add Maya's user scripts folder to sys.path and run:

    import SelecTool_Launcher
    SelecTool_Launcher.launch()

If the Shelf button cannot be created, use the same commands to launch.
To uninstall, remove SelecTool_Launcher.py and selectool_tool from Maya's user
scripts folder, and remove the Shelf button.

PACKAGE CONTENTS
----------------
- install_selectool.py  : drag-and-drop installer
- SelecTool_Launcher.py : launcher
- main.py               : manual entry point
- selectool_tool/       : modular tool package
  - constants.py        : tool metadata and Maya control names
  - styles.py           : dark UI theme

FEATURES
--------
- Stores and recalls a temporary selection.
- Saves, renames, removes and loads named selections.
- Adds saved objects to the current selection when requested.
- Creates display layers for saved selections without replacing existing layers.
- Deletes all display layers except defaultLayer after confirmation.
- Exports and imports selections as JSON; matching names are replaced on import.

Selections are kept in memory while the window is open. Export them before
closing or reinstalling. Objects that have been renamed, deleted or moved to
another scene may no longer be found.

LICENSE
-------
This project is licensed under the MIT License.

Copyright (c) 2026 JBMOL

See the LICENSE file for the full license text.
