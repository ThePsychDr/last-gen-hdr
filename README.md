# last-gen-hdr

## Start here

**What it does:** your PS3 or PS4 game shows as HDR on an HDR TV, using a Fire TV Cube and one script. No game patch.

**How to use it:** put the console into the Cube's HDMI input and switch the Cube to that input. Then run
`bash scripts/hdr-keeper.sh <cube-ip> start`. Check with `... status`, stop with `... stop`. Start it again whenever the
Cube sleeps or leaves the input. First time? Follow [docs/reproduce.md](docs/reproduce.md).

**What's live:** the scripts, the guide, the FAQ and troubleshooting. Seen working by eye on Black Ops II and RE6 (PS3) and
Black Ops III (PS4 on PS5), on a Samsung S95B.

**What's next:** per-game curves and native HDR from RE6 (see Roadmap).

PS3- and PS4-era games already pack HDR light into their SDR picture; this repo makes a Fire TV Cube
(3rd gen) flag that picture as HDR10, so an HDR TV reads the game's own values on the HDR curve. No
game patch, no root, no box to buy: the console goes into the Cube's HDMI input, and a small script
started over ADB holds the flag.

<!-- Picture slot: replace the diagram below with a photo of the setup if you like, e.g.
     ![PS3 into a Fire TV Cube into a Samsung S95B](docs/img/setup.jpg) -->
```
 PS3 / PS4 ──HDMI──▶ Fire TV Cube (3rd gen) ──HDMI──▶ HDR10 TV
 game output,        HDMI Input Passthrough on;       reads the same values
 unchanged           keeper holds the HDR10 flag      on the PQ (HDR10) curve
                              ▲
                              │ ADB over your network: start / status / stop
                          your computer
```

- **[Reproduce it yourself](docs/reproduce.md)**: hardware, setup, what you should see, and how to
  check the HDR10 flag.
- **[FAQ](docs/faq.md)**: the skeptical questions, answered from the evidence here.
- **[Troubleshooting](docs/troubleshooting.md)**: every message the scripts print, and what to do.
- **[Send your results](https://github.com/ThePsychDr/last-gen-hdr/issues/new/choose)**: display,
  game and console, worked or not.

The why, in plain words: [thepsychdr.com/hdr](https://thepsychdr.com/hdr/).

Results below are labelled by where they come from: **measured** (read off the Cube), **by eye** (seen
on the tested TV), **computed** (from `tools/pq_read_closeness.py`) or **predicted** (expected, not yet
checked).

## Why it works

Games from the PS3 and PS4 era already light their scenes in HDR inside the engine. At the end of each
frame they squeeze that light down into an SDR picture (tone mapping), because that's what TVs took
at the time. The bright parts aren't thrown away; they're packed into the top of the signal.

HDR10 TVs use a different curve (PQ) to turn signal values into brightness. Flag the console's picture
as HDR10 and the TV reads those same values on the PQ curve, which unpacks the top of the range back
out toward the TV's peak brightness while keeping every tone in order.

How close it lands, computed for typical game tone-map curves (generic curves, not measured from any
one game; reproduce with `python3 tools/pq_read_closeness.py`):

| Tone-map curve | Mid-grey read as HDR10 | HDR reference for mid-grey |
|---|---|---|
| Hable filmic | 30 nits | 26 nits (ITU-R BT.2408) |
| ACES fit | 36 nits | 26 nits |
| Reinhard | 43 nits | 26 nits |

So mid-tones land close to where HDR content puts them (computed), and highlights get real HDR
headroom. It isn't mastered HDR (see [What's still off](#whats-still-off)), but by eye on the tested TV
it looks like HDR.

The Cube is what makes this possible without extra hardware. Its HDMI input can pass the console's
signal straight through, and from a plain ADB shell you can tell its HDMI driver to send the HDR10
flag. Fire OS puts SDR back about once a frame (measured), so the keeper re-sends the flag back to
back. Measured on the Cube with a PS3 game: the output read HDR10 in 97.6% of status reads over 12 minutes (lowest
one-second window 95%, longest SDR gap about 30 ms). By eye on the TV over the same run: no blink.

## What you need

- **Fire TV Cube, 3rd gen (2022)**, model AFTGAZL. This is the one with an HDMI input. Other Fire TV
  devices are untested and most have no HDMI input.
- **An HDR10 TV.** Tested on a Samsung S95B.
- **A console** on the Cube's HDMI input. Tested with a PS3, and a PS5 running a PS4 game.
- **A computer** on the same network as the Cube, with
  [Android platform-tools](https://developer.android.com/tools/releases/platform-tools) (`adb`) and a
  bash shell: Git Bash on Windows, Terminal on macOS, any shell on Linux.
- Optional, for the tool: Python 3.

## Setup (once)

1. **Get the scripts.** Download this repo (green Code button → Download ZIP, or `git clone`) and open
   a terminal in its folder. Check `adb version` works; if `adb` isn't on your PATH, put
   `ADB=/path/to/adb` in front of the commands below.
2. **Turn on Developer Options on the Cube.** Settings → My Fire TV → About → select the device name
   7 times.
3. **Turn on ADB.** Settings → My Fire TV → Developer Options → **ADB Debugging** on.
4. **Find the Cube's IP address.** Settings → My Fire TV → About → Network. It's used as `<cube-ip>`
   below.
5. **Turn on HDMI Input Passthrough.** Settings → Display & Sounds → **HDMI Input Passthrough** on.
   The Cube then sends the console's own signal (its resolution and colour format) instead of
   rescaling it. The keeper only works in passthrough.
6. **Set Dynamic Range to Adaptive.** Settings → Display & Sounds → Display → **Dynamic Range
   Settings** → **Adaptive**. (These menus may ask for your PIN.) In passthrough this setting doesn't
   touch the console's picture; Adaptive keeps the Fire TV home screen in SDR.
7. **Approve the computer.** Run `bash scripts/hdr-status.sh <cube-ip>` once. The TV shows "Allow USB
   debugging?" for your computer: choose **Always allow from this computer**, then run it again. You
   should get one line describing what the Cube is sending.

On the TV, if it never switches to HDR, check that HDR is enabled for the HDMI port the Cube is on (on
Samsung: Input Signal Plus). That's a general HDR tip, not something tested with this setup.

## Use

1. **Switch the Cube to its HDMI input** with the console on and its picture showing.
2. **Then start the keeper:**

   ```bash
   bash scripts/hdr-keeper.sh <cube-ip> start
   ```

   It prints `started`. If the HDMI input isn't on screen it refuses and tells you to switch first.
3. The TV should switch to HDR. Play.

**Start it again whenever the Cube sleeps or leaves the HDMI input.** The keeper doesn't survive
either one (by eye and in its status, in use; the cause hasn't been measured): if the Cube goes to sleep, or switches to the home screen or an app (it can
do that on its own), switch back to the HDMI input and run `start` again. It also stops by itself
after 4 hours. It does keep running if your computer sleeps or ADB disconnects.

**To tell it's running**, run `status`:

```bash
bash scripts/hdr-keeper.sh <cube-ip> status
```

While it's holding the flag you get `running (pid …)`, `HDMI input on screen: yes` and
`output: HDR10-GAMMA_ST2084`, and the log ends in `HDMI IN on screen: holding HDR10`. `not running` or
`output: SDR` means start it again (on the HDMI input).

```bash
bash scripts/hdr-keeper.sh <cube-ip> stop      # stop; Fire OS puts its own HDR state back
bash scripts/hdr-keeper.sh <cube-ip> remove    # stop and delete the keeper's files from the Cube
```

To watch what the Cube is sending, one line per change (Ctrl+C to stop):

```bash
bash scripts/hdr-status.sh <cube-ip> 1
```

With the keeper holding, the HDR field reads `HDR10-GAMMA_ST2084`; without it, `SDR`.

## What's still off

Flagging the picture gets close to HDR, not all the way. The first two points are computed for generic
tone-map curves, not yet measured per game:

- **Contrast is steeper than the engine's own light** (computed). Through the mid-tones, brightness changes
  about 1.5–2× faster than the scene does (up to 2.8× for an ACES-style curve). Deep shadows sit about
  1.3–2 stops darker than the HDR reference (3.5–4 for ACES), and upper mid-tones about 2 stops
  brighter.
- **Banding** (computed). The console sends 8-bit values. Read as HDR10, one step is about a 4% change in
  brightness, roughly twice the step in SDR, so smooth gradients (skies, fog) can band.
- **Colour** (not yet measured). The colour space the flag carries hasn't been read yet. If it says
  BT.2020 over a BT.709 game, colours come out oversaturated.
- **Sharpness** (by eye). On RE6, edges and texture can look crunchy, with the TV in Filmmaker Mode.
  Predicted cause, not yet measured: the same steep contrast showing at texture scale, since every
  edge gets about twice the contrast; the TV upscaling a 720p signal to 4K may add to it.
- **Rare blips** (measured on the Cube, not on the wire). In the 12-minute test the Cube's driver
  logged four 1.5-second off/on switch events. Whether the TV got SDR at those moments wasn't measured;
  none were seen on screen.

## Tested

| Game | Platform | Result (by eye) |
|---|---|---|
| Call of Duty: Black Ops II | PS3 | TV switches to HDR, looks like HDR |
| Resident Evil 6 | PS3 | TV switches to HDR, looks like HDR |
| Call of Duty: Black Ops III | PS4 version on PS5 | TV switches to HDR, looks like HDR |

All three were first seen with an earlier version of the keeper that re-sent the flag every 50 ms and
blinked (by eye; measured on the Cube as HDR10 in about 7% of status reads). The 12-minute hold test above
(measured, and by eye: no blink) was run with the current keeper on the PS3.

Chain: console → Fire TV Cube 3rd gen (Fire OS build PS7715.5585N, HDMI Input Passthrough on, Dynamic
Range Adaptive) → Samsung S95B. The PS3 arrived at the Cube as 720p60 RGB 12-bit. Fire OS updates can
change how the HDMI driver behaves; other builds are untested.

## Safety

- **What it writes.** While running, the keeper writes the word `hdr` to the Cube's HDMI output driver
  (`/sys/class/amhdmitx/amhdmitx0/config`). That's a live setting in the driver, not a file on
  storage; it doesn't survive a reboot. It also keeps three files in `/data/local/tmp`: the keeper
  script, its log, and a stop file. It doesn't root the Cube, flash anything or change any settings.
- **Cost.** One CPU core on the Cube while it holds the flag (measured: about 9,000 writes a
  second). Heat and wear over long sessions haven't been measured.
- **Undo.** `bash scripts/hdr-keeper.sh <cube-ip> stop`, or just reboot the Cube (unplug it, or
  `adb reboot`). `remove` also deletes its files.
- **ADB.** ADB Debugging lets any computer you approved control the Cube over your network. Turn it
  off in Developer Options when you're not using the keeper.
- **Your TV.** The TV receives a standard HDR10 signal and decodes it as it would any HDR10 source.
  The brightest values ask for more than any TV can show, so the TV tone-maps them to its own peak (the tested S95B peaks around 1,560 nits in Filmmaker mode with a 2% window, measured 2026-11-05).

## Roadmap

- **Per-game curves.** Measure each game's tone map, invert it back to scene light and re-encode to
  HDR10 properly. That fixes the steep contrast and the colour.
- **Native HDR from RE6.** A patch to Resident Evil 6's last render pass so the game itself outputs
  HDR10 values built from its internal HDR light.
- **Read the colour flag** the Cube sends, and fix it if it's wrong for these games.
- **More games**, with a table of engine, tone-map type and result.

## Related work

HDMI boxes (HDFury and similar) can inject HDR InfoFrames in hardware. RenoDX and Luma add HDR to PC
games by modding them. This project only sets the flag, on a Fire TV Cube, for console games, with no
change to the game.

## Tools

`tools/pq_read_closeness.py` (Python 3, no packages needed for the tables): for a tone-map curve, how
far each stop of scene light lands from the HDR reference when the game's output is read as HDR10.
Pass a measured curve with `--curve game.csv` (rows of `scene_x,code_v`). `--edge` compares texture
contrast on one frame patch and needs numpy and Pillow.

```bash
python3 tools/pq_read_closeness.py         # `python` on Windows
python3 -m unittest discover -s tests -v   # unit tests (stdlib only)
```
