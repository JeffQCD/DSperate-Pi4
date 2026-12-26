# DSperate-Pi4

*[Português](README.pt-BR.md)*

A Nintendo DS emulator for the **Raspberry Pi 4**: 3D at three times the DS's
resolution, textures redrawn at up to four times their size, and a picture sent
straight to the screen (KMS).

It is a fork of [DSperate](https://github.com/beebono/DSperate) by beebono,
based on its **v4.6.0**. The emulator is theirs; what is here is what a Pi 4
needs. Everything the original does is described in
[README.upstream.md](README.upstream.md).

> [!IMPORTANT]
> Tested on one Pi 4, **overclocked**: `arm_freq=2100`, `v3d_freq=850`,
> `core_freq=850`. At stock speed, start with the 3D at 2x and go up from there.
> An overclock needs good cooling and is at your own risk.

Like the original, this was written with a lot of AI help.

## What is new

| | What it does | How to turn it off |
|---|---|---|
| **GPU 3D on the Pi 4** | The original's Vulkan 3D does not start on the Pi 4. Here it does, with a path made for its GPU | menu: `GPU 3D` · `gpu3d = false` |
| **3D at up to 4x** | 3x holds 60 fps in the games measured | menu: `GPU 3D SCALE` · `gpu3d_scale = 1` |
| **Textures at up to 4x** | Any game's, with nothing to prepare. Each is redrawn once and kept in memory | menu: `3D TEXTURES` · `gpu3d_textures = 1` |
| **2D filter** | Smooths the steps of what is not 3D: text, backgrounds, characters. Live, in any game | menu: `FILTER` · `filter_2d = off` |
| **Screen filters** | Instead of the 2D filter, the look of a screen: two LCDs and two flat televisions. In every layout | menu: `FILTER` · `filter_2d = off` |
| **Scaling by the display controller** | The GPU draws a smaller picture and KMS stretches it to the TV | `DS_KMS_SCALE=0` |
| **Each screen on its own KMS plane** | With screens of different sizes (`side`, `dominant`, `pip`) the GPU draws each at the size that suits it and KMS puts each in its place | `DS_KMS_PARTS=0` |
| **`SIDE` layout** | The main screen at full height, the other one small beside it, covering nothing | menu: `LAYOUT` · `layout = vertical` |
| **Per-game settings in sight** | The menu says whether each setting is for all games or only this one, and the top face button moves it | |
| **Upright menu** | With the game turned for a console held sideways, the menu stays readable | `DS_UI_UPRIGHT=0` |

The keys go under `[video]` in `~/.config/dsperate/dsperate.ini`; the menu
changes the same things with the game running. Names in capitals with an `=`
are environment variables. To compare with the original's own GPU code:
`DS_LEAN_V3D=0` (3D) and `DS_PRESENT_V3D=0` (final picture).

### Textures at 4x

Off on the left, 4x on the right. Bushes, path and signs lose their steps:

![New Super Mario Bros., the map, without and with 4x textures](docs/pi4/textures-off-4x-nsmb.png)

It smooths outlines, it does not invent detail: grass or fur that is mostly
noise hardly changes. Only the **3D** is redrawn here; the rest is the 2D
filter's.

### 2D filter

Off on the left, `2D STRONG` on the right. `2D LIGHT` takes the 45 degree edges
alone, at the same cost:

![Sonic Rush and Phantom Hourglass, without and with the 2D filter](docs/pi4/filter-2d.png)

It takes 1 to 3.5 ms of GPU time a frame. Dithered art, such as the grass of
Kirby: Squeak Squad, turns into small strokes: `OFF` is better there.

### Screen filters

They are in the same `FILTER` option, one or the other: a screen's pattern is
drawn over the game's own pixels, not over smoothed ones.

![Kirby Super Star Ultra without a filter and with each of the four](docs/pi4/screen-filters.png)

| Menu | `filter_2d =` | What it is | GPU time a frame, over no filter |
|---|---|---|---|
| `LCD GRID` | `lcd_grid` | A dark line round each pixel | 2.7 ms |
| `DS LITE` | `ds_lite` | Red, green and blue stripes in each pixel, and that screen's softer colours | 2.8 ms |
| `CRT PI` | `crt_pi` | Soft scanlines, after crt-pi without its darkening | 2.2 ms |
| `CRT ROYALE` | `crt_royale` | Beams that widen with the brightness, a slot mask and a faint glow, after crt-royale | 3.1 ms |

Measured on the world map of New Super Mario Bros., the heaviest scene tried
here, with 3D at 3x and textures at 4x: 60 fps with all four, no frame missed.
They are drawn at the TV's own resolution, every line of it. On a small second screen the pattern is fainter,
for lack of pixels to draw it with.

### This game or all of them

The foot of each menu page says `ALL GAMES` or `ONLY THIS GAME`, and a `*`
marks the settings this game has to itself. The top face button (X on the
keyboard's DS keys) moves a setting from one to the other. A setting with a `*`
is always changed for the game alone; the others change for all games, or for
this one with `NEW CHANGES FOR < THIS GAME >` on the `OPTIONS` page.

### Thin polygons at high resolution

The DS draws a polygon thinner than a pixel as a line. Above 1x that broke
faces made of many such polygons. Before and after:

![Style Savvy, a face before and after](docs/pi4/narrow-polygons-style-savvy.png)

More pictures in [docs/pi4](docs/pi4/README.md).

## Speed

GPU time a frame, 3D at 3x on a 1080p output, `timing = exact`. A frame at
60 fps has 16.7 ms.

| Scene | Before the Pi 4 path | Now |
|---|---|---|
| Nintendogs, three dogs | 31.1 ms | 10.9 ms |
| Mario Kart DS, demo race | 22.1 ms | 7.9 ms |
| New Super Mario Bros., map | not measured | 12.4 to 12.8 ms |

Textures at 4x add up to about 0.5 ms. Measured off-screen on the overclocked
Pi 4 above. A game that draws only 20 or 30 new pictures a second on a DS still
does: Animal Crossing: Wild World runs at full speed and draws 20.

## Install

Needs a 64-bit Raspberry Pi OS based on **Debian 13** (Lite, or RetroPie on
top of it).

```bash
sudo apt install libsdl2-2.0-0 libvulkan1 mesa-vulkan-drivers
```

RetroAchievements also needs `libcurl4t64`.

Download the archive from the
[releases](https://github.com/JeffQCD/DSperate-Pi4/releases), then:

```bash
tar xf dsperate-pi4-v1.0.0-linux-aarch64.tar.gz
cd dsperate-pi4-v1.0.0-linux-aarch64
mkdir -p ~/.config/dsperate
cp -n dsperate.ini ~/.config/dsperate/
```

Run it from a console (not from inside a desktop):

```bash
./dsperate-kms.sh "/path/to/game.nds"
```

Your user must be in the `video`, `render` and `input` groups. No BIOS files
are needed. If something fails, the reason is in `/tmp/dsperate-<your uid>.log`.

### RetroPie

Add to `/opt/retropie/configs/nds/emulators.cfg`, with your own path:

```
dsperate-kms = "/path/to/dsperate-kms.sh %ROM%"
dsperate-kms-vertical = "/path/to/dsperate-kms.sh %ROM% vertical"
default = "dsperate-kms"
```

`vertical` is for games played with the DS held sideways, such as Style Savvy.
If the picture comes out upside down, put `DS_ROTATE=90` in front of the command.

## Controls

The modifier is the controller's Home button (`modifier` under `[padhotkeys]`
changes it).

| Buttons | What they do |
|---|---|
| Home + Start | menu |
| Home + Select | next layout |
| Home + X | previous layout |
| Home + Y | swap which screen is the main one |
| Home + Start + Select | quit |

## If a game is slow or looks wrong

1. Lower `GPU 3D SCALE` to 2.5 or 2.
2. Set `FILTER` to `OFF`, and `3D TEXTURES` to `2X` or `OFF`.
3. Keep `ANTI-ALIASING` off: at 2x and above it does not fit in a frame.
4. Under `[emu]`, `timing = fast` is lighter on the CPU and less accurate.
5. Set `GPU 3D` to `OFF`: the CPU draws the 3D, at the DS's resolution. If the
   problem goes away, it is in this fork's code. Please say so in a report.

The menu can save each of these for one game alone.

## Build

### What you need

| Package (Debian 13) | What for | On the PC | On the Pi |
|---|---|---|---|
| `git` | the source, and the version it shows | yes | to build there |
| `cmake` (3.16 or newer), `ninja-build` | the build | yes | to build there |
| `pkg-config` | finds SDL2 | yes | to build there |
| `g++-aarch64-linux-gnu` | compiler for the Pi, of the **same GCC version as the Pi's** (14.2) | yes | no |
| `g++` | compiler | no | to build there |
| `libsdl2-dev` | SDL2 headers and library | no | always |
| `libvulkan-dev` | Vulkan headers | no | always |
| `rsync` | copies the Pi's libraries to the PC | yes | to build on the PC |

Everything else is in this repository. Without the Vulkan headers it still
builds, but with no GPU 3D: check that the first lines say
`Vulkan presenter and 3D raster enabled`. `glslang-tools` is needed only to
change the shaders, which come compiled.

### On a PC, for the Pi

About a minute on an eight-core PC.

On the Pi:

```bash
sudo apt install rsync libsdl2-dev libvulkan-dev
```

On the PC, the tools:

```bash
sudo apt install git cmake ninja-build pkg-config rsync g++-aarch64-linux-gnu
```

Then a copy of the Pi's libraries (about 2.5 GB) and the build:

```bash
rsync -a --relative pi@raspberrypi:/usr/include pi@raspberrypi:/usr/lib/aarch64-linux-gnu pi@raspberrypi:/usr/share/pkgconfig ~/pi-sysroot/
git clone -b v1.0.0 https://github.com/JeffQCD/DSperate-Pi4
cd DSperate-Pi4
PI_SYSROOT=~/pi-sysroot tools/pi4/build.sh
```

The emulator is `build/pi4/src/frontend/sdl/dsperate`. A folder and a number of
threads can follow: `tools/pi4/build.sh /tmp/build 10`.

### On the Pi

About ten minutes, and it gets hot.

```bash
sudo apt install git cmake ninja-build g++ pkg-config libsdl2-dev libvulkan-dev
git clone -b v1.0.0 https://github.com/JeffQCD/DSperate-Pi4
cd DSperate-Pi4
cmake --preset host
cmake --build --preset host --target dsperate
```

The emulator is `build/host/src/frontend/sdl/dsperate`. Put it beside
`tools/pi4/dsperate-kms.sh` to use that script.

## Licence and credits

GPLv3, as the original: see [LICENSE](LICENSE) and the
[original's notes](README.upstream.md#licence) on the parts with their own
terms. [DSperate](https://github.com/beebono/DSperate) is by beebono and its
contributors. The texture filter follows the idea of Hyllian's xBR.

No games, BIOS files or saves are here or in the releases. The pictures are
small excerpts that show what a change does; the games and their art belong to
their owners. Not affiliated with Nintendo or Raspberry Pi.
