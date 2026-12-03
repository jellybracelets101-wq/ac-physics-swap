# AC Physics Swap

Make one Assetto Corsa car drive exactly like another, while it keeps its own looks.

## Download

Go to **Releases → Latest build** (right side of this page) and download:

- **AC_Physics_Swap_Setup.exe** – the installer (recommended). Adds a Start menu and desktop shortcut, no admin rights needed, uninstall from Windows *Apps*.
- **AC_Physics_Swap.exe** – a single file, no install. Just double-click it.

> Windows may say *"Windows protected your PC"* the first time, because the app is not code-signed.
> Click **More info → Run anyway**.

## What it does

- **Swap physics** – copy everything (or only engine, handling, or the parts you pick) from one car to another, or to a new copy of it. Keeps the car's own body position, wheel offsets, wheelbase, CG, track width, tyre size, cockpit view and lights, so it still looks right.
- **Preview** – see power, weight, gears, tyres and more before and after, with warnings if wheels would float or stick out.
- **Several cars at once**, **engine library** (with sound), **tyre library**.
- **Tune & tools** – sliders for power, weight, grip, brakes and steering lock; pack a car back into `data.acd`.
- **Backups** – every change is backed up first; restore any backup or go back to the original in one click.
- Packed cars (`data.acd`) are unpacked automatically.
- 6 languages (English, Français, Español, Italiano, Português, Русский) and colour themes.

Swapped cars won't pass the checksum on online servers unless the server has the same files.

## Running from source

Install Python 3 (tick *Add Python to PATH*), then double-click `START_APP.bat`,
or `BUILD_EXE.bat` to make the .exe yourself.

Every push to `main` builds a new .exe and installer automatically (see `.github/workflows/build.yml`).
