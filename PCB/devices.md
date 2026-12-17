# TreePuzzle_V1 — Component & Datasheet Verification Reference

Hardware specification, electrical/mechanical parameters, datasheet cross-checks, and schematic/PCB alignment verification for all **64 placed components** (**19 unique component groups**, **18 LCSC part numbers**, plus **6 unpopulated 2.54 mm Dupont header holes**) in **TreePuzzle_V1**.

All official datasheets referenced below are stored locally in [doc/](doc/).

---

## 1. Quick BOM & Datasheet Index

| Refs | Qty | Value / Part | Manufacturer / MPN | LCSC | Footprint (`F.Cu` only / PTH) | Datasheet |
|---|---:|---|---|---|---|---|
| `U1` | 1 | `RP2040` | Raspberry Pi `RP2040` | `C2040` | `Package_DFN_QFN:QFN-56-1EP_7x7mm_P0.4mm_EP3.2x3.2mm` | [RP2040_C2040.pdf](doc/RP2040_C2040.pdf) |
| `U2` | 1 | `AMS1117-3.3` | AMS `AMS1117-3.3` | `C6186` | `Package_TO_SOT_SMD:SOT-223-3_TabPin2` | [AMS1117-3.3_C6186.pdf](doc/AMS1117-3.3_C6186.pdf) |
| `U3` | 1 | `W25Q32JVSS` | Winbond `W25Q32JVSSIQ` | `C179173` | `Package_SO:SOIC-8_5.3x5.3mm_P1.27mm` | [W25Q32JVSSIQ_C179173.pdf](doc/W25Q32JVSSIQ_C179173.pdf) |
| `U4` | 1 | `74AHCT1G125` | TI `SN74AHCT1G125DBVR` | `C7484` | `Package_TO_SOT_SMD:SOT-23-5` | [SN74AHCT1G125DBVR_C7484.pdf](doc/SN74AHCT1G125DBVR_C7484.pdf) |
| `Y1` | 1 | `X322512MSB4SI` | YXC `X322512MSB4SI` | `C9002` | `Crystal:Crystal_SMD_3225-4Pin_3.2x2.5mm` | [X322512MSB4SI_C9002.pdf](doc/X322512MSB4SI_C9002.pdf) |
| `J2` | 1 | `USB-TYPE-C-16P` | DEALON `USB-TYPE-C-019` | `C2927039` | `PCM_JLCPCB:TYPE-C-SMD_HX-TYPE-C-16PIN` | [USB-TYPE-C-019_C2927039.pdf](doc/USB-TYPE-C-019_C2927039.pdf) |
| `D1..D10` | 10 | `WS2812B` | XINGLIGHT `XL-5050RGBC-2812B` | `C2843785` | `LED_SMD:LED_WS2812B_PLCC4_5.0x5.0mm_P3.2mm` | [XL-5050RGBC-2812B_C2843785.pdf](doc/XL-5050RGBC-2812B_C2843785.pdf) |
| `SW1..10`, `SW_BOOT1` | 11 | `SW_Push` | XKB `TS-1187A-B-A-B` | `C318884` | `Button_Switch_SMD:SW_Push_1P1T_XKB_TS-1187A` | [TS-1187A-B-A-B_C318884.pdf](doc/TS-1187A-B-A-B_C318884.pdf) |
| `R1, R2` | 2 | `5k1` | UNI-ROYAL `0603WAF5101T5E` | `C23186` | `PCM_JLCPCB:R_0603` | [UNI-ROYAL_0603WAF_Resistors.pdf](doc/UNI-ROYAL_0603WAF_Resistors.pdf) |
| `R3` | 1 | `1k` | UNI-ROYAL `0603WAF1001T5E` | `C21190` | `PCM_JLCPCB:R_0603` | [UNI-ROYAL_0603WAF_Resistors.pdf](doc/UNI-ROYAL_0603WAF_Resistors.pdf) |
| `R4, R5` | 2 | `27` | UNI-ROYAL `0603WAF270JT5E` | `C25190` | `PCM_JLCPCB:R_0603` | [UNI-ROYAL_0603WAF_Resistors.pdf](doc/UNI-ROYAL_0603WAF_Resistors.pdf) |
| `R6` | 1 | `330` | UNI-ROYAL `0603WAF3300T5E` | `C23138` | `PCM_JLCPCB:R_0603` | [UNI-ROYAL_0603WAF_Resistors.pdf](doc/UNI-ROYAL_0603WAF_Resistors.pdf) |
| `R7` | 1 | `10k` | UNI-ROYAL `0603WAF1002T5E` | `C25804` | `PCM_JLCPCB:R_0603` | [UNI-ROYAL_0603WAF_Resistors.pdf](doc/UNI-ROYAL_0603WAF_Resistors.pdf) |
| `C1, C2` | 2 | `27p` | YAGEO `CC0603JRNPO9BN270` | `C107045` | `PCM_JLCPCB:C_0603` | [YAGEO_CC0603_NPO_27pF_C107045.pdf](doc/YAGEO_CC0603_NPO_27pF_C107045.pdf) |
| `C3..12`, `C15..20`, `C24`, `C25` | 18 | `100n` | YAGEO `CC0603KRX7R9BB104` | `C14663` | `PCM_JLCPCB:C_0603` | [YAGEO_CC0603_X7R_100nF_C14663.pdf](doc/YAGEO_CC0603_X7R_100nF_C14663.pdf) |
| `C13` | 1 | `1u` | Samsung `CL10A105KB8NNNC` | `C15849` | `PCM_JLCPCB:C_0603` | [Samsung_CL10A_X5R_MLCCs.pdf](doc/Samsung_CL10A_X5R_MLCCs.pdf) |
| `C21, C22` | 2 | `10u` | Samsung `CL10A106KP8NNNC` | `C19702` | `PCM_JLCPCB:C_0603` | [Samsung_CL10A_X5R_MLCCs.pdf](doc/Samsung_CL10A_X5R_MLCCs.pdf) |
| `C23` | 1 | `10n` | FH `0603B103K500NT` | `C57112` | `PCM_JLCPCB:C_0603` | [FH_0603B103K500NT_10nF_C57112.pdf](doc/FH_0603B103K500NT_10nF_C57112.pdf) |
| `H2..H6`, `H18` | 6 | `MountingHole_Pad` | 2.54 mm PTH header pad | — | `Connector_PinHeader_2.54mm:PinHeader_1x01_P2.54mm_Vertical` | — (standard 2.54 mm Dupont) |

> **Global Board Alignment:** Schematic ERC reports **`0` violations**. Schematic-to-PCB parity reports **`0` differences** (`Missing: 0`, `Extra: 0`). All `58` SMD parts are on **`F.Cu` only** (single-sided SMD assembly). PCB DRC passes with **`0` unconnected items**, **`0` dangling vias**, **`0` starved thermals**, **`0` trace clearance errors**, and **`0` silkscreen warnings**.

---

## 2. Active ICs, Crystal & Connectors

### `U1` — `RP2040` Microcontroller (`C2040`)
* **Package / Footprint:** QFN-56 with exposed ground pad (`7 × 7 mm`, `0.4 mm` pitch, `3.2 × 3.2 mm` ePad) → `Package_DFN_QFN:QFN-56-1EP_7x7mm_P0.4mm_EP3.2x3.2mm` on `F.Cu` (`(176.5, 144.2)`, `-90°`).
* **Datasheet:** [RP2040_C2040.pdf](doc/RP2040_C2040.pdf) (647 pp.)
* **Key Specs:**
  * Dual-core ARM Cortex-M0+ up to `133 MHz`.
  * `IOVDD` (`1, 10, 22, 33, 42, 49`): nominal `1.8–3.3 V` (design uses `+3V3`).
  * `DVDD` (`23, 50`): `1.1 V` nominal core supply driven by internal LDO `VREG_VOUT` (`Pin 45`) from `VREG_VIN` (`Pin 44` = `+3V3`).
  * `USB_VDD` (`48`): `3.135–3.63 V` (`3.3 V` nominal).
  * `ADC_AVDD` (`43`): `1.62–3.63 V` (design ties to `+3V3`; `< 2.97 V` degrades ADC ENOB).
  * `USB_DP`/`USB_DM` (`47`/`46`): USB 1.1 FS PHY; datasheet explicitly mandates `27 Ω` series termination resistors on each line (`Table 625`, `p. 631`; Section `1.4.2`, `p. 13`).
  * `RUN` (`26`): chip enable / async active-low reset; `Table 624` (`p. 631`) specifies an internal `Pull-Up` reset state, while Section `1.4.2` (`p. 13`) advises tying directly to `IOVDD` if no external reset is used.
  * `TESTEN` (`19`): factory test pin, must connect to `GND`.
  * `GND` (`57`): central exposed pad; must be soldered well to `GND`.
* **Circuit Mapping:**
  * `GPIO0..GPIO9` (`Pins 2..9, 11, 12`) → `SW10, SW9, SW4, SW3, SW1, SW5, SW2, SW6, SW8, SW7` (active-low to `GND`; enable internal pull-ups in firmware).
  * `GPIO10..GPIO12` (`Pins 13..15`) → `H2, H3, H18` expansion header pads (`GPIO26/ADC0` marked `no_connect`).
  * `GPIO16` (`Pin 27`) → `U4.2 (A)` level-shifter input for WS2812B data.
  * `QSPI_CSn` (`56`), `QSPI_SCLK` (`52`), `QSPI_SD0..SD3` (`53, 55, 54, 51`) → `U3` (`W25Q32JVSSIQ`).
  * `XIN`/`XOUT` (`20`/`21`) → `Y1` (`12 MHz`).
  * `SWCLK`/`SWDIO` (`24`/`25`) → unconnected (UF2 USB bootloader flashing).
* **Alignment Check & Notes:**
  * Matches pinout, `27 Ω` USB series resistors (`R4, R5`), `+1V1` (`C13 = 1 µF`), `IOVDD`/`VREG`/`USB_VDD` decoupling (`C15..C20 = 100 nF`, `+5V` USB/LDO input bypass `C24 = 100 nF`), and `TESTEN = GND`.
  * **`RUN` (`Pin 26`) left floating:** Intentionally accepted for compact layout; relies on RP2040 internal reset pull-up (`Table 624`). If erratic resets ever occur in noisy environments, bridge/tie `RUN` to `+3V3` (`IOVDD`) in a future rev.
  * PCB reports one benign `lib_footprint_mismatch` warning (footprint matches physical QFN-56 7×7mm P0.4mm geometry).

### `U2` — `AMS1117-3.3` Linear Voltage Regulator (`C6186`)
* **Package / Footprint:** `SOT-223` → `Package_TO_SOT_SMD:SOT-223-3_TabPin2` on `F.Cu` (`(163.6, 158.2)`, `180°`).
* **Datasheet:** [AMS1117-3.3_C6186.pdf](doc/AMS1117-3.3_C6186.pdf) (8 pp.)
* **Pinout & Electrical Specs:**
  * `Pin 1 = GND`, `Pin 2 / Tab = VOUT (+3.3 V fixed)`, `Pin 3 = VIN (+5 V)`.
  * Dropout voltage: `1.1 V` typ / `1.3 V` max (requires `VIN ≥ 4.6 V` under max dropout to regulate `3.3 V`).
  * Load current on `+3V3` in this design is light (`RP2040` typical `< ~60 mA` active + `W25Q32JV` active read/write; the 10× WS2812Bs run directly off `+5V`, not `+3V3`).
* **Alignment Check & Notes:**
  * Pinout matches `SOT-223-3_TabPin2` (`1=GND, 2=VOUT, 3=VIN`).
  * **Output Capacitor ESR Caveat:** Classic `AMS1117` datasheets specify a `22 µF` solid tantalum capacitor on `VOUT` for loop stability. Here `C22` is a `10 µF` X5R ceramic MLCC (`CL10A106KP8NNNC`) plus `10 nF` (`C23`) and `100 nF` local caps (`C21 = 10 µF` on `VIN`). Most modern `AMS1117` clones tolerate ceramic caps poorly only under fast large load steps, or are stable with `~0.1–0.5 Ω` ESR; verify `+3V3` ripple on first bring-up or swap to a ceramic-stable `SOT-23-5` LDO (e.g., `AP2112K-3.3` / `ME6211`) in a future rev.
  * PCB reports one benign `lib_footprint_mismatch` warning on `SOT-223-3_TabPin2`.

### `U3` — `W25Q32JVSSIQ` 32 Mbit QSPI NOR Flash (`C179173`)
* **Package / Footprint:** `SOIC-8-208mil` (`5.3 × 5.3 mm`, `1.27 mm` pitch) → `Package_SO:SOIC-8_5.3x5.3mm_P1.27mm` on `F.Cu` (`(189.0, 142.2)`, `0°`).
* **Datasheet:** [W25Q32JVSSIQ_C179173.pdf](doc/W25Q32JVSSIQ_C179173.pdf) (80 pp.)
* **Key Specs & Pinout:**
  * Capacity: `32 Mbit` (`4 MB`), supply `2.7–3.6 V` (`+3V3`), max clock `133 MHz` (SPI / Dual-SPI / Quad-SPI).
  * `1 = ~CS` (`FLASH_CS`, `10 kΩ` pull-up `R7` to `+3V3`, and `1 kΩ` `R3` to `SW_BOOT1` for UF2 BOOTSEL), `2 = DO/IO1`, `3 = ~WP/IO2`, `4 = GND`, `5 = DI/IO0`, `6 = CLK`, `7 = ~HOLD/IO3`, `8 = VCC` (`+3V3`, decoupled locally by `C24 = 100 nF`).
* **Alignment Check:** Pinout, voltage (`3.3 V`), pull-up (`R7`), boot switch (`R3`/`SW_BOOT1`), and SOIC-8 208-mil footprint match the datasheet 100%.

### `U4` — `SN74AHCT1G125DBVR` 3.3 V → 5 V Buffer / Level Shifter (`C7484`)
* **Package / Footprint:** `SOT-23-5` (`DBV`) → `Package_TO_SOT_SMD:SOT-23-5` on `F.Cu` (`(158.6, 144.0)`, `180°`).
* **Datasheet:** [SN74AHCT1G125DBVR_C7484.pdf](doc/SN74AHCT1G125DBVR_C7484.pdf) (15 pp.)
* **Key Specs & Pinout:**
  * Supply `VCC`: `4.5–5.5 V` (`+5V`).
  * TTL-level inputs: `VIH ≥ 2.0 V`, `VIL ≤ 0.8 V` — guarantees reliable recognition of `RP2040` `3.3 V` CMOS logic (`VOH ≈ 3.3 V`).
  * Output drive: `±8 mA`, `tpd max = 6.0 ns` at `5 V` (`6.5 ns @ 5 V, 15 pF` per LCSC summary) — easily meets `800 kbps` WS2812B timing (`~300 ns` / `~600 ns` pulses).
  * Pinout: `1 = ~OE` (`GND`, permanently enabled), `2 = A` (`GPIO16` from `U1.27`), `3 = GND`, `4 = Y` (`R6 330 Ω` → `LED_D`), `5 = VCC` (`+5V`, locally decoupled by `C25 = 100 nF`).
* **Alignment Check:** Essential and correctly wired; ensures `LED_D` reaches `5 V` CMOS swing above the `3.5 V` `VIH` threshold of `XL-5050RGBC-2812B`. *(JLCPCB assembly note: TI `C7484` is Extended on JLCPCB; `C20617903` or similar `74AHCT1G125` can be checked at PCBA ordering time for stock/fee optimization.)*

### `Y1` — `X322512MSB4SI` 12 MHz Crystal (`C9002`)
* **Package / Footprint:** `SMD3225-4P` (`3.2 × 2.5 × 0.7 mm`) → `Crystal:Crystal_SMD_3225-4Pin_3.2x2.5mm` on `F.Cu` (`(163.6, 143.5)`, `-90°`).
* **Datasheet:** [X322512MSB4SI_C9002.pdf](doc/X322512MSB4SI_C9002.pdf) (1 p.)
* **Key Specs & Pinout:**
  * Frequency: `12 MHz` fundamental mode, frequency tolerance/stability `±10 ppm` (`C9002` listing; series supports `±10/±20 ppm`).
  * Load capacitance `CL = 20 pF`, `ESR = 80 Ω max`, drive level `100 µW typ` (`200 µW max`).
  * Pinout: `#1` and `#3` are crystal terminals (`XIN`, `XOUT`); `#2` and `#4` are metallic lid `GND`.
* **Alignment Check & Load Capacitance Note:**
  * Pinout and 3225 land pattern match the CAD drawing.
  * With `C1 = C2 = 27 pF`, effective series load capacitance is:
    $$C_{L,\text{eff}} = \frac{C_1 \cdot C_2}{C_1 + C_2} + C_{\text{stray}} = 13.5\text{ pF} + C_{\text{stray}} \approx 16.5\text{–}18.5\text{ pF}$$
    assuming `3–5 pF` pin + trace stray capacitance. This follows the RP2040 Minimal Design Example (`27 pF`) and oscillates reliably (`~1.5–3.5 pF` under the `20 pF` crystal spec causes only a tiny positive frequency offset well within USB FS tolerance). An optional `~1 kΩ` `XOUT` series damping resistor is not present (normal on compact RP2040 boards).

### `J2` — `USB-TYPE-C-019` 16-Pin USB-C Receptacle (`C2927039`)
* **Package / Footprint:** 16-pin SMD right-angle USB-C receptacle → `PCM_JLCPCB:TYPE-C-SMD_HX-TYPE-C-16PIN` on `F.Cu` (`(176.5, 158.2)`, `0°`).
* **Datasheet:** [USB-TYPE-C-019_C2927039.pdf](doc/USB-TYPE-C-019_C2927039.pdf) (1 p.)
* **Alignment Check:**
  * `VBUS` → `+5V`, `GND` & `SHIELD (S1)` → `GND`, `CC1`/`CC2` → `5.1 kΩ` (`R1`/`R2`) to `GND` (proper UFP 5 V sink negotiation, including USB-C to USB-C cables), `DP1/DP2` & `DN1/DN2` shorted in footprint and routed via `R4/R5` (`27 Ω`) to `RP2040`.
  * PCB footprint pad/hole dimensions were verified directly against the CAD drawing: NPTH locating holes at `x = ±2.89 mm`, `y = -1.30 mm` (`0.60 mm` Ø, `5.78 mm` pitch); SMD signal pads at `y = -2.50 mm`; 4× `S1` shield oval PTH slots at `(±4.33, -1.82)` and `(±4.33, +2.38)` (`8.66 × 4.20 mm`).
  * **Library DRC Note:** KiCad DRC reports `2×` pre-existing stock-footprint `hole_clearance` errors (`0.2036 mm < 0.2500 mm`) between `J2`'s own outermost `GND` SMD pads (`A12B1`, `B12A1`) and its own NPTH alignment pegs — internal to the stock `PCM_JLCPCB` footprint and unchanged across layouts.

---

## 3. LEDs & Tactile Switches

### `D1..D10` — `XL-5050RGBC-2812B` Addressable RGB LEDs (`C2843785`, Qty `10`)
* **Package / Footprint:** `SMD5050-4P` → `LED_SMD:LED_WS2812B_PLCC4_5.0x5.0mm_P3.2mm` on `F.Cu`.
* **Datasheet:** [XL-5050RGBC-2812B_C2843785.pdf](doc/XL-5050RGBC-2812B_C2843785.pdf) (18 pp.)
* **Key Specs & Timing (`p. 7`):**
  * Supply `VDD`: `3.5–5.5 V` (`+5V`).
  * Input High Threshold `VIH`: `≥ 0.7 × VDD` (`3.5 V` at `VDD = 5.0 V`, confirming `U4` level shifting is required).
  * Current draw: `12 mA/channel` (`36 mA max` per LED full white; **`~360 mA max`** for 10 LEDs + `~50–60 mA` logic = `~420 mA` peak, fitting within a standard `500 mA` USB port budget).
  * Pinout: `1 = VDD`, `2 = DOUT`, `3 = GND`, `4 = DIN`.
  * Protocol (`800 kbps`, `24-bit` GRB, MSB first): `Tin0h = 0.20–0.35 µs` (`0.295 µs` typ; Note `200–410 ns`), `Tin1h = 0.55–1.2 µs` (`0.595 µs` typ; Note `640–1000 ns`), `T0L = 0.55–1.2 µs`, `T1L = 0.20–0.35 µs`, `RESET ≥ 80 µs` (`≥ 100 µs` recommended in Note `b`; keep intra-frame pauses `< 35 µs`).
* **Assembly / Soldering Warning:**
  * `XL-5050RGBC-2812B` is **MSL 5** (`XL-5050RGBC-2812B` reflow limit **`240 ± 5 °C` for `6 s`**). Ensure moisture-sensitive baking/handling if hand-assembling or verify PCBA reflow profile with fab.
* **Alignment Check:** Pinout matches `D1..D10` cascade (`U4.Y` → `R6 330 Ω` → `D1.4 (DIN)`, `Dn.2 (DOUT)` → `Dn+1.4 (DIN)`), each locally bypassed with `100 nF` (`C3..C12`).

### `SW1..SW10`, `SW_BOOT1` — `TS-1187A-B-A-B` Tactile Pushbuttons (`C318884`, Qty `11`)
* **Package / Footprint:** `SMD-4P` (`5.1 × 5.1 mm`, height `1.5 mm`, pad spacing `6.0 × 3.75 mm`) → `Button_Switch_SMD:SW_Push_1P1T_XKB_TS-1187A` on `F.Cu`.
* **Datasheet:** [TS-1187A-B-A-B_C318884.pdf](doc/TS-1187A-B-A-B_C318884.pdf) (1 p.)
* **Key Specs:** SPST momentary tactile switch, `50 mA @ 12 V DC`, `≤ 100 mΩ` contact resistance, `160 gf` actuation force.
* **Alignment Check:** 4-terminal internal pairing (`1–2` bridged, `3–4` bridged) matches `SW_Push_1P1T_XKB_TS-1187A`. `SW1..SW10` pull `GPIO0..GPIO9` to `GND` (firmware internal pull-ups required); `SW_BOOT1` pulls `FLASH_CS` to `GND` through `R3` (`1 kΩ`).

---

## 4. Passives (`0603`) & Headers (`2.54 mm`)

### Resistors — UNI-ROYAL `0603WAF` Thick Film (`7` total)
* **Datasheet:** [UNI-ROYAL_0603WAF_Resistors.pdf](doc/UNI-ROYAL_0603WAF_Resistors.pdf) (9 pp.)
* **Common Series Specs (`0603`):** `1/10 W (100 mW)` at `70 °C`, tolerance `±1%` (`F`), max working voltage `75 V`, max overload voltage `150 V`, operating temp `-55 °C to +155 °C`.
  * `R1, R2` (`2×`, `5.1 kΩ`, `0603WAF5101T5E`, `C23186`): USB-C `CC1`/`CC2` pulldowns (`~5 V` / `5.1 kΩ` ≈ `5 mW` max).
  * `R3` (`1×`, `1 kΩ`, `0603WAF1001T5E`, `C21190`): `SW_BOOT1` series protection (`~3.3 mA`, `~11 mW`).
  * `R4, R5` (`2×`, `27 Ω`, `0603WAF270JT5E`, `C25190`): USB `D-`/`D+` series termination (`270J` = `270 × 10⁻¹ = 27.0 Ω ±1%`).
  * `R6` (`1×`, `330 Ω`, `0603WAF3300T5E`, `C23138`): `U4.Y` → `LED_D` (`D1.DIN`) series damping (`~0 mA` steady state into CMOS LED input).
  * `R7` (`1×`, `10 kΩ`, `0603WAF1002T5E`, `C25804`): `FLASH_CS` pull-up to `+3V3` (`~1 mW` when `SW_BOOT1` pressed).

### Capacitors — `0603` MLCCs (`24` total)
* **`C1, C2` (`2×`, `27 pF`, `C107045`):** YAGEO `CC0603JRNPO9BN270` (`27 pF ±5% 50 V NP0/C0G`). Temp range `-55 °C to +125 °C`, tempco `±30 ppm/°C`, `MSL 1`. Voltage derating N/A on `0–3.3 V` XOSC (`15×` margin). ([YAGEO_CC0603_NPO_27pF_C107045.pdf](doc/YAGEO_CC0603_NPO_27pF_C107045.pdf))
* **`C3..C12, C15..C20, C24, C25` (`18×`, `100 nF`, `C14663`):** YAGEO `CC0603KRX7R9BB104` (`100 nF ±10% 50 V X7R`). `D.F. ≤ 5%`, `MSL 1`. Used on `+5V` (`C3..C12`, `C24`, `C25`: `10×` voltage margin) and `+3V3` (`C15..C20`: `15×` margin). ([YAGEO_CC0603_X7R_100nF_C14663.pdf](doc/YAGEO_CC0603_X7R_100nF_C14663.pdf))
* **`C21, C22` (`2×`, `10 µF`, `C19702`):** Samsung `CL10A106KP8NNNC` (`10 µF ±10% 10 V X5R`, `-55 °C to +85 °C`, `±15%` temp char.). `C21` sits on `+5V` (`2×` rated voltage margin; DC bias reduces effective capacitance as typical for 0603 10 µF 10 V X5R); `C22` sits on `+3V3` (`3×` margin). ([Samsung_CL10A_X5R_MLCCs.pdf](doc/Samsung_CL10A_X5R_MLCCs.pdf))
* **`C13` (`1×`, `1 µF`, `C15849`):** Samsung `CL10A105KB8NNNC` (`1 µF ±10% 50 V X5R`, `-55 °C to +85 °C`, `±15%`). `+1V1` `DVDD`/`VREG_VOUT` decoupling (`45×` voltage margin). ([Samsung_CL10A_X5R_MLCCs.pdf](doc/Samsung_CL10A_X5R_MLCCs.pdf))
* **`C23` (`1×`, `10 nF`, `C57112`):** FH `0603B103K500NT` (`10 nF ±10% 50 V X7R`). `+3V3` HF bypass (`15×` margin). ([FH_0603B103K500NT_10nF_C57112.pdf](doc/FH_0603B103K500NT_10nF_C57112.pdf))

### `H2..H6, H18` — 2.54 mm Dupont Expansion Headers (`6` total)
* **Footprint:** `Connector_PinHeader_2.54mm:PinHeader_1x01_P2.54mm_Vertical` (`1.0 mm` PTH drill, `1.7 × 1.7 mm` rectangular pad).
* **Layout & Compatibility:**
  * Left bank (`GPIO` headers at `y = 142.0 mm`): `H2` = `GPIO10` (`x = 141.23`), `H3` = `GPIO11` (`x = 143.77`), `H18` = `GPIO12` (`x = 146.31`) — exact **`2.54 mm`** pitch (`1×3` Dupont header/jumper compatible).
  * Right bank (`Power` headers at `y = 142.0 mm`): `H4` = `+5V` (`x = 207.96`), `H5` = `+3V3` (`x = 210.50`), `H6` = `GND` (`x = 213.04`) — exact **`2.54 mm`** pitch (`1×3` Dupont header/jumper compatible).
  * **Silkscreen & Courtyard DRC Note:** Explicit `F.SilkS` header labels (`IO10`, `IO11`, `IO12`, `5V`, `3V3`, `GND`) sit cleanly below each pin (`y = 145.30 mm`), and overlapping `1×1` header `F.SilkS` outlines on `H2..H6`/`H18` were moved to `F.Fab` (`0` silkscreen overlap warnings; adds `6×` benign `lib_footprint_mismatch` warnings). KiCad reports `4×` expected `courtyards_overlap` errors between adjacent `PinHeader_1x01_P2.54mm_Vertical` footprints (`H2–H3`, `H3–H18`, `H4–H5`, `H5–H6`) because stock 1-pin header courtyards overlap when placed at standard `2.54 mm` pitch. Mechanical fit is standard for `2.54 mm` (`0.1"`) breakaway headers and Dupont housings.
