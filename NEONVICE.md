# Neon Vice Mods editor

**Based on Save Garage by NotHGM (https://github.com/NotHGM/save-garage)**

This is a **modified version of Save Garage, not the official one**. NotHGM doesn't make, check or support it.
Official Save Garage releases are only at https://github.com/NotHGM/save-garage/releases. If you like the original,
support it at https://savegarage.dev/support.

It is free software under the GNU GPL v3 with the additional terms in [NOTICE](NOTICE), like Save Garage itself. Anyone
we give a copy to gets this source with it (or a written offer of it), and may share and change it under the same terms.

## What we changed from Save Garage 1.67.0

| Change | Where |
|---|---|
| Name, logo, colours (Neon Vice pink, violet, cyan) | `ui/brand/` (`neonvice.css`, `icon.svg`, `brand.js`), `ui/index.html` |
| "Neon Vice Mods" shown in place of "Save Garage" in every language, except credits and text about Save Garage's own support, Discord, VIP, website and releases | `ui/brand/brand.js` |
| Credit line and "modified version" notice in the footer and at the top of Credits (NOTICE terms 1 and 2) | `ui/index.html`, `ui/brand/brand.js` |
| Save Garage's Discord, Support and VIP buttons taken out of the header (the footer keeps the credit and a link to support the original) | `ui/brand/neonvice.css` |
| The PS5 lists **Neon Vice Mods Pairing** and **Neon Vice Mods** under Data Transfer | `vendor/poc/dt_pair.py`, `vendor/poc/dt_source.py`, `engine/app.py` |
| GarlicSaves sees this app as "Neon Vice Editor" | `engine/garlic.py` |
| Never updates itself to Save Garage's official releases | `engine/updater.py` (`NV_NO_UPSTREAM_UPDATES`) |
| Neon Vice custom mods: a mods folder, an API route and a panel | `engine/nvmods/`, `engine/app.py` (`/api/nv/mods`, `nvMods` in `/api/patch`), `engine/savedit.py`, `ui/app.js` (`window.NV`), `tests/test_nvmods.py` |
| Tests that check the old names updated; updater tests skipped | `tests/` |

Every Save Garage feature is still there and works the same way.

## Run it

Python 3.10 or newer and `curl`:

```sh
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt          # Windows: .venv\Scripts\pip install -r requirements.txt
.venv/bin/python engine/main.py --open             # Windows: .venv\Scripts\python engine\main.py --open
```

It opens at http://127.0.0.1:7283. The computer must be on the **same home network as the PS5**: the save moves over
the PS5's Data Transfer. Linux needs ports 1004 to 1006 (see "Linux notes" in README.md).

## Adding our own mods

1. Copy `engine/nvmods/mods/_template.py` to a new file, for example `engine/nvmods/mods/max_ammo_pack.py`.
2. Set `ID`, `NAME`, `DESCRIPTION`, `EXPERIMENTAL` and `ORDER`, and write `apply(b, options)`: it gets the decrypted save
   as bytes and returns `(new_bytes, log_rows)`. Use `featurelib` and Save Garage's own feature modules
   (`challenges`, `money`, `guns`, `garage`, ...) to make the change, as `unlock_all_cheats.py` does.
3. Restart the editor. The mod shows in the **Neon Vice mods** panel (header). Ticked mods go into the open save's edits
   and are written with **Save edits**, then sent back like every other edit.
4. Keep `EXPERIMENTAL = True` until the mod has loaded fine in game on a real PS5.

Mods we give out to anyone are covered by the GPL too: whoever gets them gets their source and may share them.

## Desktop app (1.1.0)

On Windows, `Neon Vice Mods.pyw` (or the old .bat) opens the editor in its own window with no console: `engine/nvdesktop.py` sets up `.venv` the first time, updates silently, adds Desktop and Start menu shortcuts (icon `ui/brand/icon.ico`), runs the server in the background and stops it when the window closes. Old installs that start the .bat are handed over by `engine/main.py`.

## Updates

The Windows launcher runs `nvupdate.py` before the editor starts. It compares `NV_VERSION` with the one on the main branch
of https://github.com/alyjahdupree-hue/neon-vice-editor and downloads only the files that changed. To ship an update:
change the code, raise the number in `NV_VERSION` (for example 1.0.0 to 1.0.1), and push to main.

## What still depends on others

- **GarlicSaves** decrypts and re-encrypts every PS5 save. Each user signs in with their own GarlicSaves account (free
  queue, optional paid priority at GarlicSaves). A build like this one never uses Save Garage's own backup service,
  community PS5 pool or "Save Garage line"; those are for official releases only.
- **3D views** load Save Garage's models from savegarage.dev, which grants them to official releases only, so 3D may
  not load in this build.
- A jailbroken PS5 running GarlicTransfer's helper can give the transfer keys, but in this build GarlicSaves still does
  the save decrypt and encrypt.
- The GTA VI artwork in `ui/art` and the weapon and vehicle pictures are Rockstar Games' and not covered by the GPL.
