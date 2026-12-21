# Neon Vice Mods editor - a modified version of Save Garage by NotHGM (https://github.com/NotHGM/save-garage).
# GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
"""Neon Vice Mods as a desktop app on Windows: no console window and no browser tab.

Started by "Neon Vice Mods.pyw" (pythonw: no console) or by the desktop shortcut it makes. It
  1. sets the app up the first time (its own Python environment, .venv), with a small "Setting up" window,
  2. runs the updater (nvupdate.py) silently,
  3. starts the editor's local service in the background (pythonw, no window),
  4. opens the editor in its own app window (Microsoft Edge's app mode: no tabs, no address bar; every Windows 10 and 11
     PC has Edge), and
  5. closes the service when that window is closed.
It also puts a "Neon Vice Mods" shortcut with the app's icon on the Desktop and in the Start menu, once.
Elsewhere than Windows, or without Edge, it opens the editor in the default browser instead."""
import json
import os
import shutil
import socket
import subprocess
import sys
import time
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
APP = os.path.dirname(HERE)                                   # the folder with engine/, ui/, nvupdate.py, .venv
WIN = os.name == 'nt'
VENV_PY = os.path.join(APP, '.venv', 'Scripts', 'pythonw.exe') if WIN else os.path.join(APP, '.venv', 'bin', 'python')
VENV_CON = os.path.join(APP, '.venv', 'Scripts', 'python.exe') if WIN else VENV_PY
NOWIN = 0x08000000 if WIN else 0                              # CREATE_NO_WINDOW
DETACH = 0x00000008 if WIN else 0                             # DETACHED_PROCESS
PORT = 7283
DATA = os.path.join(os.environ.get('LOCALAPPDATA') or os.path.expanduser('~'), 'NeonViceMods')
ICON = os.path.join(APP, 'ui', 'brand', 'icon.ico')


def run(cmd, **kw):
    return subprocess.call(cmd, creationflags=NOWIN, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                           stderr=subprocess.DEVNULL, **kw)


def in_venv():
    return os.path.normcase(os.path.abspath(sys.prefix)) == os.path.normcase(os.path.join(APP, '.venv'))


def message(text):
    try:
        import tkinter.messagebox as mb
        import tkinter as tk
        r = tk.Tk(); r.withdraw(); mb.showinfo('Neon Vice Mods', text); r.destroy()
    except Exception:
        pass


def setup():
    """The first start: the private environment and its libraries, with a small window that says so."""
    win = None
    try:
        import tkinter as tk
        win = tk.Tk(); win.title('Neon Vice Mods'); win.configure(bg='#08060f'); win.resizable(False, False)
        tk.Label(win, text='Setting up Neon Vice Mods...\nFirst start only, about a minute.', fg='#ffffff', bg='#08060f',
                 font=('Segoe UI', 12), padx=40, pady=30).pack()
        win.update()
    except Exception:
        win = None
    ok = run([sys.executable.replace('pythonw', 'python'), '-m', 'venv', os.path.join(APP, '.venv')]) == 0
    if ok:
        wheels = os.path.join(APP, 'wheels')
        req = os.path.join(APP, 'requirements.txt')
        ok = (os.path.isdir(wheels) and run([VENV_CON, '-m', 'pip', 'install', '-q', '--disable-pip-version-check',
                                              '--no-index', '--find-links', wheels, '-r', req]) == 0) \
            or run([VENV_CON, '-m', 'pip', 'install', '-q', '--disable-pip-version-check', '-r', req]) == 0
    if win:
        win.destroy()
    if not ok:
        shutil.rmtree(os.path.join(APP, '.venv'), ignore_errors=True)
        message('Setup didn\'t finish. Check your internet connection and open Neon Vice Mods again.')
    return ok


def shortcuts():
    """A Desktop and Start menu shortcut, once, that starts this file windowless with the app's icon."""
    mark = os.path.join(DATA, 'shortcuts-made')
    if not WIN or os.path.exists(mark):
        return
    target = VENV_PY
    args = '"%s"' % os.path.abspath(__file__)
    places = [os.path.join(os.path.expanduser('~'), 'Desktop'),
              os.path.join(os.environ.get('APPDATA', ''), 'Microsoft', 'Windows', 'Start Menu', 'Programs')]
    ps = ''.join("$s=$w.CreateShortcut('%s');$s.TargetPath='%s';$s.Arguments='%s';$s.WorkingDirectory='%s';"
                 "$s.IconLocation='%s';$s.Description='Neon Vice Mods editor';$s.Save();" % (
                     os.path.join(p, 'Neon Vice Mods.lnk').replace("'", "''"), target.replace("'", "''"),
                     args.replace("'", "''"), APP.replace("'", "''"), ICON.replace("'", "''"))
                 for p in places if os.path.isdir(p))
    if ps and run(['powershell', '-NoProfile', '-WindowStyle', 'Hidden', '-Command',
                   '$w=New-Object -ComObject WScript.Shell;' + ps]) == 0:
        os.makedirs(DATA, exist_ok=True)
        open(mark, 'w').close()


def listening(port):
    with socket.socket() as s:
        s.settimeout(0.5)
        return s.connect_ex(('127.0.0.1', port)) == 0


def quit_service(port):
    req = urllib.request.Request('http://127.0.0.1:%d/api/quit' % port, data=b'{}', method='POST',
                                 headers={'Content-Type': 'application/json'})
    try:
        urllib.request.urlopen(req, timeout=5).read()
        return True
    except Exception:
        return not listening(port)


def edge():
    for base in (os.environ.get('ProgramFiles(x86)'), os.environ.get('ProgramFiles'), os.environ.get('LOCALAPPDATA')):
        if base:
            p = os.path.join(base, 'Microsoft', 'Edge', 'Application', 'msedge.exe')
            if os.path.isfile(p):
                return p
    return shutil.which('msedge')


def main():
    if not in_venv():                                      # started by the system's Python: set up, then hand over
        if not os.path.isfile(VENV_PY) and not setup():
            return
        subprocess.Popen([VENV_PY, os.path.abspath(__file__)], creationflags=DETACH | NOWIN, cwd=APP, close_fds=True)
        return
    run([sys.executable, os.path.join(APP, 'nvupdate.py')], cwd=APP)   # silent: offline or nothing new starts as is
    shortcuts()
    env = dict(os.environ, SAVEGARAGE_DESKTOP='1', NV_DESKTOP='1')
    service = None
    if not listening(PORT):                                # one already running (a second click): reuse it
        service = subprocess.Popen([sys.executable, os.path.join(APP, 'engine', 'main.py'), '--no-browser',
                                    '--port', str(PORT)], cwd=APP, env=env, creationflags=NOWIN,
                                   stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        for _ in range(240):                               # up to 60 s on a slow first start
            if listening(PORT) or service.poll() is not None:
                break
            time.sleep(0.25)
        if not listening(PORT):
            message('Neon Vice Mods couldn\'t start. Restart your PC and try again.')
            return
    url = 'http://127.0.0.1:%d/' % PORT
    e = edge()
    if e:
        os.makedirs(os.path.join(DATA, 'window'), exist_ok=True)
        subprocess.call([e, '--app=' + url, '--user-data-dir=' + os.path.join(DATA, 'window'), '--no-first-run',
                         '--no-default-browser-check', '--window-size=1400,900'], creationflags=NOWIN)
    else:
        import webbrowser
        webbrowser.open(url)
        return                                             # a browser tab: the service stays until Quit in the page
    if service is not None:                                # the window is closed: stop the service, once it may
        for _ in range(360):                               # (it refuses while a save is moving to or from the PS5)
            if quit_service(PORT):
                break
            time.sleep(10)


if __name__ == '__main__':
    main()
