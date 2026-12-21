# Neon Vice Mods editor - a modified version of Save Garage by NotHGM (https://github.com/NotHGM/save-garage).
# GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
"""Neon Vice custom mods: our own one-click mods, kept apart from Save Garage's code so upstream updates merge cleanly.

Every file in engine/nvmods/mods/ whose name doesn't start with "_" is one mod. A mod module defines:

    ID = 'unlock_all_cheats'            # letters, digits, "_" and "-"; unique
    NAME = 'Unlock every cheat'         # shown in the Neon Vice Mods panel
    DESCRIPTION = 'One line on what it changes.'
    EXPERIMENTAL = False                # True puts an "Experimental" tag on it in the panel
    ORDER = 100                         # optional: lower comes first in the panel

    def apply(b, options):              # b: the decrypted save (bytes); options: dict from the page (usually {})
        ...                             # change b with featurelib / the engine's own feature modules
        return b, log                   # log: list of {'what', 'label', 'from', 'to'} rows, like every engine edit

A mod that can't apply raises featurelib.FeatureError('<code>') and the whole save edit is refused, nothing written.
See engine/nvmods/mods/_template.py, and NEONVICE.md.
"""
import importlib
import pkgutil
import re

import featurelib as fl

ID_RE = re.compile(r'^[a-z0-9_-]{1,48}$')
MAX_PICKS = 32
_REGISTRY = None


def registry():
    """{id: module} of every mod in nvmods/mods, loaded once."""
    global _REGISTRY
    if _REGISTRY is None:
        from . import mods as pkg
        reg = {}
        for info in pkgutil.iter_modules(pkg.__path__):
            if info.name.startswith('_'):
                continue
            mod = importlib.import_module('%s.%s' % (pkg.__name__, info.name))
            mid = getattr(mod, 'ID', None)
            if not (isinstance(mid, str) and ID_RE.match(mid) and callable(getattr(mod, 'apply', None))
                    and isinstance(getattr(mod, 'NAME', None), str)):
                raise RuntimeError('nvmods: %s is missing ID, NAME or apply()' % info.name)
            if mid in reg:
                raise RuntimeError('nvmods: two mods use the id %s' % mid)
            reg[mid] = mod
        _REGISTRY = reg
    return _REGISTRY


def catalog():
    """What GET /api/nv/mods answers: the mods in panel order."""
    rows = [{'id': m.ID, 'name': m.NAME, 'description': getattr(m, 'DESCRIPTION', ''),
             'experimental': bool(getattr(m, 'EXPERIMENTAL', False)), 'order': getattr(m, 'ORDER', 100)}
            for m in registry().values()]
    return sorted(rows, key=lambda r: (r['order'], r['name'].lower()))


def check(picks):
    """The page's picks, checked: a list of ids or {'id', 'options'}. Returns [(id, options)]; ValueError otherwise."""
    if not isinstance(picks, list) or len(picks) > MAX_PICKS:
        raise ValueError('nvMods must be a list')
    out, seen, reg = [], set(), registry()
    for p in picks:
        mid, opts = (p, {}) if isinstance(p, str) else (p.get('id'), p.get('options') or {}) if isinstance(p, dict) else (None, None)
        if mid not in reg or mid in seen or not isinstance(opts, dict):
            raise ValueError('unknown or repeated mod')
        seen.add(mid)
        out.append((mid, opts))
    return out


def apply(b, picks):
    """Applies the picked mods in panel order -> (new bytes, log)."""
    reg, log = registry(), []
    order = {r['id']: i for i, r in enumerate(catalog())}
    for mid, opts in sorted(check(picks), key=lambda p: order[p[0]]):
        b, mlog = reg[mid].apply(b, opts)
        for row in mlog or []:
            row = dict(row)
            row.setdefault('what', 'nvMods')
            row['label'] = 'Neon Vice: %s' % row.get('label', reg[mid].NAME)
            log.append(row)
    return b, log


FeatureError = fl.FeatureError
