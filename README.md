# TreePuzzle_V1 — Interactive Christmas Card RP2040 PCB

Single-sided SMD Christmas-tree interactive PCB (`97.3 × 139.6 mm`) sized for an A6 Christmas card (`105 × 148 mm`). Built around an **RP2040** (`U1`), **10× WS2812B** RGB LEDs (`D1..D10`), **10× tactile buttons** (`SW1..SW10`), USB-C (`J2`), and unpopulated `2.54 mm` expansion pads (`H2..H6`, `H18`).

| Front | Back |
| :---: | :---: |
| ![PCB Front](PCB/renders/pcb_front.png) | ![PCB Back](PCB/renders/pcb_back.png) |

## Quick Guide & Controls

Plug into any USB-C `5 V` power source. The goal of the puzzle is to turn **all 10 LEDs green** — pressing any button toggles itself and every LED connected by white silkscreen lines.

![Button Guide (EN)](PCB/guide/button_guide_en.png)

* **Editable button guides:** [English PNG](PCB/guide/button_guide_en.png) / [SVG](PCB/guide/button_guide_en.svg) · [German PNG](PCB/guide/button_guide_de.png) / [SVG](PCB/guide/button_guide_de.svg) · [generate_button_guide.py](PCB/guide/generate_button_guide.py)
* **Game levels (Hold ≈ `1.2 s`):**
  * `LVL 1`: Easy puzzle (2-move scramble; auto-cycles animations after `60 s` idle)
  * `LVL 2`: Hard puzzle (7-move scramble; auto-cycles animations after `60 s` idle)
  * `LVL 3`: Expert hardmode (7-move scramble with strict 7-move limit — failing blinks red 3×)
* **11 Light animations (Hold ≈ `1.2 s`):**
  * `MODE`: Toggle **Auto-Cycle** (smoothly cross-fades through all 11 animations, `20 s` each) ↔ `LVL 1`
  * `PULSE`: `pulse` · `rainbow` · `ripple`
  * `CASCADE`: `cascade` · `fill` · `gravity`
  * `SPARKLE`: `sparkle` · `twinkle`
  * `RADAR`: `ring` · `sweep` · `windmill`
* **In animation / cycle modes (Tap):** `MODE` skips to the next animation · `LVL 1` slows down · `LVL 2` changes color/palette · `LVL 3` speeds up.
* **Brightness (Hold):** `BRI −` dims / `BRI +` brightens smoothly (exponential ramp, saved automatically to RP2040 NVM; default `0.12`, max `0.80` to stay within USB `500 mA`).

## Flashing & Firmware (`code/`)

1. **Flash CircuitPython:** Hold `SW_BOOT` while plugging in USB-C so the `RPI-RP2` drive mounts, then copy [adafruit-circuitpython-raspberry_pi_pico-en_GB-10.3.2-xosc64.uf2](circuitpython/adafruit-circuitpython-raspberry_pi_pico-en_GB-10.3.2-xosc64.uf2) onto it. See [circuitpython/readme.md](circuitpython/readme.md) for why the `xosc64` build is used.
2. **Deploy firmware:** Copy all `.py` files from [code/](code/) onto the `CIRCUITPY` drive (`code.py` last).
3. **Optional `settings.toml`:** Set `BOARD_ID = "TREE-001"` and/or `DEFAULT_BRIGHTNESS = "0.12"` on `CIRCUITPY`.

### Firmware Architecture (`v2.2.0`)

| Module | Responsibility |
|---|---|
| [code.py](code/code.py) | Thin entry point + fatal exception handler (3× red blink on top LED + auto-reboot) |
| [controller.py](code/controller.py) | `TreeController` state machine, 100 FPS deadline loop, `Mode.CYCLE`, speed scaling |
| [input_ctrl.py](code/input_ctrl.py) | `ButtonPoller` (short vs `1.2 s` long press) and exponential `BrightnessRamp` |
| [animations.py](code/animations.py) | All 11 LED animations, cross-fades, win/fail effects, and `ModeTransition` |
| [game.py](code/game.py) | 2-state Self + Adjacent puzzle logic (`LVL 1` / `LVL 2` / `LVL 3`) |
| [modes.py](code/modes.py) | Shared `Mode` enumeration and NVM index mapping |
| [treeboard.py](code/treeboard.py) | RP2040 GPIO/keypad & WS2812B daisy-chain abstraction (`TreeBoard`, `TreeLEDs`) |
| [store.py](code/store.py) | 29-byte RP2040 NVM persistence (brightness, wins, moves, boots, last mode) + `settings.toml` |
| [telemetry.py](code/telemetry.py) | Aligned `[TELEM]` / `[RESP]` USB-serial protocol and `[CMD]` reader |
| [commands.py](code/commands.py) | Serial `[CMD]` command handlers (`set mode/brightness/speed/game/leds/led`, `reboot`) |
| [logger.py](code/logger.py) | Timestamped serial logging helper |

**USB-Serial Commands:** Open the USB CDC serial port and send lines prefixed with `[CMD] `: `ping`, `get info`, `get stats`, `get state`, `reset stats`, `set mode <name>`, `set brightness <0.01..0.8>`, `set speed <0.1..5.0>`, `set game <10 bits>`, `set leds <r,g,b>`, `set led <0..9> <r,g,b>`, `reboot`.

## Hardware Overview (`PCB/`)

* **Design files:** [TreePuzzle_V1.kicad_sch](PCB/TreePuzzle_V1.kicad_sch), [leds.kicad_sch](PCB/leds.kicad_sch), [TreePuzzle_V1.kicad_pcb](PCB/TreePuzzle_V1.kicad_pcb)
* **Components:** `59` populated SMD parts on `F.Cu` only (`0603` passives, `18` unique LCSC parts, including `U4` `74AHCT1G125` `3.3 V → 5 V` LED level shifter) + `6` DNP `2.54 mm` bare solder pads (`H2..H6`, `H18`). See [bom.csv](PCB/production/bom.csv), [devices.md](PCB/devices.md), and [doc/](PCB/doc/).
* **Fabrication & Cost:** Schematic ERC passes (`0` violations) and PCB has `0` unconnected nets. JLCPCB Gerbers, drill files, BOM, and CPL (`TreePuzzle_V1.zip`) are in [production/](PCB/production/). Cost breakdown (~€10/PCB for a batch of 30) is shown in [pcb_cost_sunburst.png](PCB/doc/pcb_cost_sunburst.png).
* **Power & Flashing:** USB-C `5 V` (`5.1 kΩ` `CC1`/`CC2`) with `AMS1117-3.3` LDO (`U2`) and `W25Q32JVSS` 32 Mbit flash (`U3`). Flash via USB-C UF2 bootloader (hold `SW_BOOT` while plugging in); no Reset button or SWD header (`RUN` floats on internal pull-up).
* **Firmware note:** `SW1..SW10` pull directly to `GND` — internal pull-ups are enabled on `GPIO0..GPIO9`.

### RP2040 GPIO & Expansion Pinout

| Signal / Ref | RP2040 Pin | Function |
|---|---|---|
| `SW10` | `GPIO0` (Pin 2) | Button 10 — `RADAR` (active low to `GND`) |
| `SW9` | `GPIO1` (Pin 3) | Button 9 — `SPARKLE` (active low to `GND`) |
| `SW4` | `GPIO2` (Pin 4) | Button 4 — `LVL 3` (active low to `GND`) |
| `SW3` | `GPIO3` (Pin 5) | Button 3 — `BRI +` (active low to `GND`) |
| `SW1` | `GPIO4` (Pin 6) | Button 1 — `MODE` (active low to `GND`) |
| `SW5` | `GPIO5` (Pin 7) | Button 5 — `LVL 2` (active low to `GND`) |
| `SW2` | `GPIO6` (Pin 8) | Button 2 — `BRI −` (active low to `GND`) |
| `SW6` | `GPIO7` (Pin 9) | Button 6 — `LVL 1` (active low to `GND`) |
| `SW8` | `GPIO8` (Pin 11) | Button 8 — `CASCADE` (active low to `GND`) |
| `SW7` | `GPIO9` (Pin 12) | Button 7 — `PULSE` (active low to `GND`) |
| `H2`, `H3`, `H18` | `GPIO10..12` (Pins 13–15) | `2.54 mm` bare solder pads (DNP) |
| `U4` → `R6` → `D1..D10` | `GPIO16` (Pin 27) | `WS2812B` data (`3.3 V → 5 V` via `74AHCT1G125`, `330 Ω`) |
| `H4`, `H5`, `H6` | — | `+5V`, `+3V3`, `GND` `2.54 mm` bare solder pads (DNP) |

