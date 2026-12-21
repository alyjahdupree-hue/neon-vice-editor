# Neon Vice Mods editor - a modified version of Save Garage by NotHGM (https://github.com/NotHGM/save-garage).
# GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
"""The Neon Vice updater: run by "Start Neon Vice Mods.bat" before the editor starts.

It reads NV_VERSION on the main branch of Neon Vice Mods' own GitHub repository. When that is newer than the local
NV_VERSION, it asks GitHub for the list of files on main and downloads only the app files that changed, each checked
against GitHub's own hash of it, then puts them in place together (the old ones come back if anything fails). Python,
the private environment (.venv) and the user's saves are never touched. Offline, GitHub busy or anything else: the
editor starts as it is. Save Garage's own updater stays off (engine/updater.py): it would install Save Garage.

To ship an update: change the code, raise the number in NV_VERSION, and push to main."""
import hashlib
import json
import os
import re
import shutil
import sys
import tempfile
import urllib.request

REPO = 'alyjahdupree-hue/neon-vice-editor'
BRANCH = 'main'
HERE = os.path.dirname(os.path.abspath(__file__))
# what an update may change: the app's own files, as the Windows download ships them
DIRS = ('engine/', 'ui/', 'vendor/', 'docs/', 'scripts/', 'tests/')
FILES = {'requirements.txt', 'nvupdate.py', 'NV_VERSION', 'Neon Vice Mods.pyw', 'LICENSE', 'NOTICE', 'CREDITS.md', 'README.md', 'NEONVICE.md'}
SKIP = ('ui/mm-hq/',)               # files the player imported on this PC
UA = {'User-Agent': 'NeonViceEditor-updater'}


def ver(s):
    m = re.fullmatch(r'v?(\d+)\.(\d+)\.(\d+)', (s or '').strip())
    return tuple(map(int, m.groups())) if m else None


def get(url, limit):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
        data = r.read(limit + 1)
    if len(data) > limit:
        raise ValueError('too big')
    return data


def blob_sha(data):
    return hashlib.sha1(b'blob %d\0' % len(data) + data).hexdigest()


def wanted(path):
    return (path in FILES or path.startswith(DIRS)) and not path.startswith(SKIP) and '..' not in path.split('/')


def main():
    try:
        with open(os.path.join(HERE, 'NV_VERSION')) as f:
            mine = ver(f.read())
        raw = 'https://raw.githubusercontent.com/%s/%s/' % (REPO, BRANCH)
        new = ver(get(raw + 'NV_VERSION', 64).decode())
        if not mine or not new or new <= mine:
            return
        tree = json.loads(get('https://api.github.com/repos/%s/git/trees/%s?recursive=1' % (REPO, BRANCH), 32 << 20))
        if tree.get('truncated'):
            return
        todo = []
        for e in tree.get('tree', []):
            p = e.get('path', '')
            if e.get('type') != 'blob' or not wanted(p):
                continue
            local = os.path.join(HERE, *p.split('/'))
            try:
                with open(local, 'rb') as f:
                    if blob_sha(f.read()) == e['sha']:
                        continue
            except OSError:
                pass
            todo.append((p, e['sha']))
        tag = '%d.%d.%d' % new
        print('Neon Vice Mods %s is out. Updating %d file(s), your saves are kept...' % (tag, len(todo)), flush=True)
        stage = tempfile.mkdtemp(prefix='nvupdate-', dir=HERE)
        try:
            for p, sha in todo:                 # everything is downloaded and checked before anything changes
                data = get(raw + urllib.request.quote(p), 64 << 20)
                if blob_sha(data) != sha:
                    print('The update didn\'t download correctly, so it was skipped.')
                    return
                dst = os.path.join(stage, 'new', *p.split('/'))
                os.makedirs(os.path.dirname(dst), exist_ok=True)
                with open(dst, 'wb') as f:
                    f.write(data)
            old_req = open(os.path.join(HERE, 'requirements.txt'), 'rb').read()
            done = []
            try:
                for p, _ in todo:
                    local = os.path.join(HERE, *p.split('/'))
                    back = os.path.join(stage, 'old', *p.split('/'))
                    if os.path.exists(local):
                        os.makedirs(os.path.dirname(back), exist_ok=True)
                        shutil.move(local, back)
                    done.append(p)
                    os.makedirs(os.path.dirname(local), exist_ok=True)
                    shutil.move(os.path.join(stage, 'new', *p.split('/')), local)
            except Exception:
                for p in done:                  # put the old files back
                    local = os.path.join(HERE, *p.split('/'))
                    back = os.path.join(stage, 'old', *p.split('/'))
                    if os.path.exists(local):
                        os.remove(local)
                    if os.path.exists(back):
                        shutil.move(back, local)
                raise
            if open(os.path.join(HERE, 'requirements.txt'), 'rb').read() != old_req:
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
