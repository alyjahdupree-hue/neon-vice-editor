# Neon Vice Mods: double-click to open the editor as a desktop app (no console window). Needs Python 3.10 or newer.
import os
import runpy
runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'engine', 'nvdesktop.py'), run_name='__main__')
