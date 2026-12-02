"""selectool_tool.styles

Dark theme for SelecTool, following UI_COLORS.md.
"""
from __future__ import annotations

try:
	from maya import OpenMayaUI as omui
	try:
		from PySide6 import QtWidgets
		from shiboken6 import wrapInstance
	except ImportError:
		from PySide2 import QtWidgets
		from shiboken2 import wrapInstance
except ImportError:
	omui = None

STYLE = """
QWidget { background-color: #0F1012; color: #F7F8F8; font-size: 11px; font-weight: 400; }
QLabel#appName { font-size: 14px; font-weight: 700; }
QLabel#sectionLabel { color: #8A8F98; font-size: 9px; font-weight: 600; }
QLabel#hint { color: #8A8F98; font-size: 10px; }

QPushButton { background-color: #1F2126; border: 1px solid #2C2E34; border-radius: 6px; padding: 0px 8px; min-height: 28px; }
QPushButton:hover { background-color: #26282D; }
QPushButton:pressed { border: 2px solid #828FFF; }

QPushButton#accent { background-color: #5E6AD2; border: none; color: #FFFFFF; font-weight: 600; min-height: 30px; }
QPushButton#accent:hover { background-color: #4F5BC0; }
QPushButton#confirm { background-color: #59D498; border: none; color: #0B0C0E; font-weight: 600; min-height: 30px; }
QPushButton#confirm:hover { background-color: #6BDDA8; }
QPushButton#danger { background-color: #FF6161; border: none; color: #0B0C0E; font-weight: 600; min-height: 30px; }
QPushButton#danger:hover { background-color: #FF7A7A; }

QComboBox { background-color: #17181B; border: 1px solid #2C2E34; border-radius: 6px; padding: 0px 8px; min-height: 28px; }
QComboBox QAbstractItemView { background-color: #1F2126; selection-background-color: #252840; selection-color: #F7F8F8; }
QCheckBox::indicator { width: 14px; height: 14px; background-color: #17181B; border: 1px solid #6B6F78; border-radius: 3px; }
QCheckBox::indicator:checked { background-color: #5E6AD2; border: 1px solid #5E6AD2; }
"""


def _widget(control):
	pointer = omui.MQtUtil.findControl(control)
	return wrapInstance(int(pointer), QtWidgets.QWidget) if pointer else None


def tag(control, role):
	"""Gives a Maya control the Qt object name used by STYLE"""
	if omui and (widget := _widget(control)):
		widget.setObjectName(role)


def apply(window):
	"""Applies the dark theme to the window; Maya's default look stays if Qt is unavailable"""
	if omui and (widget := _widget(window)):
		widget.setStyleSheet(STYLE)
