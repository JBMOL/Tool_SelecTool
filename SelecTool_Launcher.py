"""Launcher for SelecTool."""

import os
import sys


def launch():
    scripts_dir = os.path.dirname(os.path.abspath(__file__))
    if scripts_dir not in sys.path:
        sys.path.insert(0, scripts_dir)
    from selectool_tool import show
    return show()


if __name__ == "__main__":
    launch()
