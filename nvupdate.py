# Neon Vice Mods editor - a modified version of Save Garage by NotHGM (https://github.com/NotHGM/save-garage).
# GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
"""The Neon Vice updater: run by "Start Neon Vice Mods.bat" before the editor starts.

It asks GitHub for the latest release of Neon Vice Mods' own repository. When that release is newer than NV_VERSION,
it downloads the release's small app update (NeonViceMods-app-<version>.zip, the app files only, no Python), checks its
SHA-256 against the .sha256 file published beside it, and puts the new files in place. Python, the private environment
(.venv) and the user's saves are never touched. Any problem (offline, GitHub down, a bad download) leaves the editor as it
is and it starts normally. Save Garage's own updater stays off (engine/updater.py): it would install Save Garage."""
import hashlib
import io
import json
import os
import re
import shutil
import sys
import tempfile
import urllib.request
import zipfile

REPO = 'alyjahdupree-hue/neon-vice-editor'
HERE = os.path.dirname(os.path.abspath(__file__))
KEEP = {'.venv', 'wheels'}           # never replaced or removed by an update
UA = {'User-Agent': 'NeonViceEditor-updater', 'Accept': 'application/vnd.github+json'}


def ver(s):
    m = re.fullmatch(r'v?(\d+)\.(\d+)\.(\d+)', (s or '').strip())
    return tuple(map(int, m.groups())) if m else None


def get(url, limit):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=20) as r:
        data = r.read(limit + 1)
    if len(data) > limit:
        raise ValueError('too big')
    return data


def main():
    try:
        with open(os.path.join(HERE, 'NV_VERSION')) as f:
            mine = ver(f.read())
        rel = json.loads(get('https://api.github.com/repos/%s/releases/latest' % REPO, 1 << 20))
        new = ver(rel.get('tag_name'))
        if not mine or not new or new <= mine:
            return
        tag = '%d.%d.%d' % new
        assets = {a['name']: a['browser_download_url'] for a in rel.get('assets', [])}
        name = 'NeonViceMods-app-%s.zip' % tag
        if name not in assets or name + '.sha256' not in assets:
            return
        print('Neon Vice Mods %s is out. Updating (your saves are kept)...' % tag, flush=True)
        want = get(assets[name + '.sha256'], 4096).decode().split()[0].lower()
        blob = get(assets[name], 200 << 20)
        if hashlib.sha256(blob).hexdigest() != want:
            print('The update didn\'t download correctly, so it was skipped. Starting the current version.')
            return
        z = zipfile.ZipFile(io.BytesIO(blob))
        names = z.namelist()
        if any(n.startswith(('/', '\\')) or '..' in n.replace('\\', '/').split('/') for n in names):
            return
        stage = tempfile.mkdtemp(prefix='nvupdate-', dir=HERE)
        try:
            z.extractall(stage)
            if not os.path.isfile(os.path.join(stage, 'engine', 'main.py')):
                return
            old_req = open(os.path.join(HERE, 'requirements.txt'), 'rb').read() if os.path.exists(os.path.join(HERE, 'requirements.txt')) else b''
            old = os.path.join(stage, '.old')
            os.mkdir(old)
            moved = []
            try:                             # the old files go aside first, so a failure puts them all back
                for item in [i for i in os.listdir(stage) if i not in KEEP and i != '.old']:
                    dst = os.path.join(HERE, item)
                    if os.path.exists(dst):
                        shutil.move(dst, os.path.join(old, item))
                    moved.append(item)
                    shutil.move(os.path.join(stage, item), dst)
            except Exception:
                for item in moved:
                    dst = os.path.join(HERE, item)
                    if os.path.isdir(dst):
                        shutil.rmtree(dst, ignore_errors=True)
                    elif os.path.exists(dst):
                        os.remove(dst)
                    if os.path.exists(os.path.join(old, item)):
                        shutil.move(os.path.join(old, item), dst)
                raise
            new_req = open(os.path.join(HERE, 'requirements.txt'), 'rb').read()
            if new_req != old_req:
                import subprocess
                subprocess.call([sys.executable, '-m', 'pip', 'install', '-q', '--disable-pip-version-check', '-r',
                                 os.path.join(HERE, 'requirements.txt')])
            print('Updated to Neon Vice Mods %s.' % tag, flush=True)
        finally:
            shutil.rmtree(stage, ignore_errors=True)
    except Exception:
        pass   # offline, rate-limited or anything else: start the version that is here


if __name__ == '__main__':
    main()
