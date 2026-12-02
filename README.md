# HP 21XX Paper Tape Emulator

## Contents

- [Introduction](#introduction)
- [Features](#features)
- [Hardware and firmware compatibility](#hardware-and-firmware-compatibility)
- [Quick start](#quick-start)
- [Using the emulator](#using-the-emulator)
- [Connecting the emulator to the HP computer](#connecting-the-emulator-to-the-hp-computer)
- [Hardware and assembly](#hardware-and-assembly)
- [Enclosure](#enclosure)
- [Firmware building and programming](#firmware-building-and-programming)
- [Firmware releases](#firmware-releases)
- [Troubleshooting](#troubleshooting)
- [Testing and verification](#testing-and-verification)
- [HP reference documentation](#hp-reference-documentation)
- [Project background and acknowledgements](#project-background-and-acknowledgements)
- [License](#license)

## Introduction

<img src="V2InABox.JPG" alt="Assembled V2 emulator showing the Reader and Punch main screen, with SD card at the left and three buttons at the right" width="440">

*The V2 emulator in its enclosure, displaying the main operating screen.*

This standalone emulator replaces a physical eight-channel paper tape reader and punch with files on an SD card. It connects to an HP 21xx computer through a 5 V HP 12566 microcircuit interface or positive-voltage (+12 V) HP 12597 reader/punch interfaces. Compatibility depends on the interface card and its configuration; see [supported HP interfaces](#supported-hp-interfaces) before connecting it.

Select a reader file on the OLED display to supply tape bytes to the HP, or select a punch file to capture bytes sent by the HP. Both use the SD card's `/tapes/` directory. Three buttons control file selection, rewinding and configuration. A modern computer is only needed to prepare or copy files; it does not need to remain connected while the emulator operates. USB-C provides power and, when selected, USB mass storage access to the SD card.

## Features

- Eight-bit paper tape reader and punch emulation through separate reader and punch cable connections.
- Independently configurable reader/punch data, command and flag polarity; a shared 5 V or +12 V interface signal level.
- SD card storage with FAT12, FAT16 and FAT32 support and long filenames, within the [menu limits](#files-and-directory-structure).
- A 1.3-inch SH1106 I²C OLED display with 128 × 64 pixels, three-button menus, and power and activity LEDs.
- Automatic numbered punch file creation, appending to existing files and electronic reader rewind.
- Configuration and selected filenames saved on the SD card; USB mass storage mode for transferring files.
- Power from USB-C or an optional 5 V supply through the HP cable.
- Hardware design and firmware source in the repository, a 3D-printable enclosure, and a Docker/Make firmware build environment.

## Hardware and firmware compatibility

**V2.1 is the recommended hardware revision for new builds:** it retains the V2.0 full-size SD card and enclosure while adding OLED supply-polarity selection. Check the revision printed on your PCB before choosing firmware or manufacturing files.

| Hardware revision | Recommended firmware | SD card socket | Enclosure | OLED module requirements | Main differences |
| --- | --- | --- | --- | --- | --- |
| V1.0 / V1.1 | [V1.2 binary](binaries/hp21xx_papertape_emulator.ino.v1.2.bin), source on local branch `firmware/v1.2` (see [publication status](#source-and-release-publication-status)) | Hirose DM3AT microSD | [Earlier enclosure snapshot](https://github.com/MattisLind/hp21xx_papertape_emulator/tree/2c966d319f7fd779e300e29b564e3291e29685e9/box/cad) | SH1106 I²C; pin 1 GND, pin 2 +3.3 V | Active-high activity LED; four OLED mounting holes. Archived [V1.1 hardware](https://github.com/MattisLind/hp21xx_papertape_emulator/tree/2c966d319f7fd779e300e29b564e3291e29685e9/kicad/hp21xx_papertape_emulator). |
| V2.0 | [V2.0 binary](binaries/hp21xx_papertape_emulator.ino.v2.0.bin), source on [main](https://github.com/MattisLind/hp21xx_papertape_emulator/tree/main) | SHOU HAN SD-CARD-11P, full-size SD | [V2 enclosure](box/cad/README.md) | SH1106 I²C; pin 1 GND, pin 2 +3.3 V | Active-low activity LED; reset button; three OLED mounting holes. Original [hardware snapshot at V2.0](https://github.com/MattisLind/hp21xx_papertape_emulator/tree/622b9d3dc1f30c3f11f17505c004752d530c8a08/kicad/hp21xx_papertape_emulator). |
| V2.1 | Same V2.0 firmware as above | Same full-size SD socket | Same V2 enclosure | SH1106 I²C; either power-pin order, selected with JP2/JP3 | Adds OLED polarity jumpers; see the [current hardware files](kicad/hp21xx_papertape_emulator). |

All rows require a mechanically suitable display; see [OLED compatibility](#oled-compatibility). The jumpers change the OLED power connections only.

Hardware revision numbers identify the PCB design. Firmware version numbers identify the program running on the STM32; they need not match. There is no separate V2.1 firmware. V1.2 retains the active-high LED drive for V1.x boards and includes the corrected data polarity handling. Earlier V1.00 and V1.1 firmware is superseded by V1.2.

**The `V2.0` Git tag is a hardware manufacturing snapshot, not the current corrected V2.0 firmware release.** Use the binary linked above or build the current main branch. See [firmware releases](#firmware-releases) for source snapshots and older versions, and [manufacturing files](#pcb-and-manufacturing-files) for revision-specific production files.

## Quick start

For an assembled emulator with the [correct firmware](#hardware-and-firmware-compatibility):

1. Prepare an SD card with a small FAT partition (about 32 MB is recommended), create `/tapes/` and copy your paper tape images there. See [SD card preparation](#preparing-the-sd-card).
2. With power off, insert the card. Before attaching the HP cable, power the emulator from USB-C, hold **Select** for two seconds and set **SIGNAL LEVEL** to **+5V** or **+12V** for your interface cards. Select **EXIT**, then disconnect power.
3. Check the [reader and punch wiring](#connecting-the-emulator-to-the-hp-computer), then connect the emulator to the powered-off HP. Power on the equipment; the emulator can use USB-C power or the optional 5 V HP cable supply.
4. Hold **Select** to configure reader/punch data, command and flag polarity to match the cards. Select **EXIT**. Stop HP I/O while changing settings.
5. Highlight **Reader**, press **Select**, browse with **Up/Down**, then press **Select** to open the file.
6. Run the appropriate loader or reader software on the HP, using the select code of its reader interface. An HP absolute binary loader requires an already formatted absolute binary tape image.

**Check voltage before connecting:** the signal-level setting is shared by reader and punch. Do not mix 5 V and +12 V interfaces, or connect a negative-voltage interface directly. Polarity settings must match the HP cards; changing logic polarity cannot convert a −12 V interface. See [using the emulator](#using-the-emulator) for detailed operation.

## Using the emulator

### Preparing the SD card

The emulator supports FAT12, FAT16 and FAT32 filesystems, including long filenames. exFAT, NTFS and other filesystems are not supported.

It is recommended to create a single partition of approximately **32 MB**, preferably formatted as FAT16, using an MBR partition table. The physical SD card can be much larger, with the remaining space left unallocated.

Accessing large partitions, particularly when using the emulator in USB mass storage mode, can be very slow. A 32 MB partition provides plenty of storage for a large collection of HP paper tape images.

### Files and directory structure

All paper tape images should be placed in a directory called `tapes` in the root of the SD card. This directory is shared by both the paper tape reader and punch and is automatically created by the emulator if it does not already exist.

Paper tape images are stored as raw binary files. There is no requirement for a particular file extension.

The directory structure of the SD card could look like this:

- `/tapes/`
    - `CHESS.BIN`
    - `BASIC.ABS`
    - `ALGOL.ABS`
    - `PUNCH000.BIN`
- `/ptape.cfg`

The menu lists the first **32 regular files** encountered in `/tapes/`, in directory order rather than sorted order. This is a menu limit, not a limit on the number of files the card can store. Subdirectories are not browsed. All regular files are included, without an extension filter, so hidden files copied by a modern computer can also take up menu entries.

Filename buffers hold **63 bytes plus a terminator**. Use names no longer than 63 bytes; UTF-8 characters may occupy more than one byte. Longer names are truncated by the scan and may not open correctly. Short, descriptive names are easiest to read on the display.

The `ptape.cfg` file contains the interface configuration and the selected reader and punch filenames. There is no need to manually create or copy this file to a newly formatted SD card. The emulator starts with default settings and automatically creates or updates the configuration file whenever settings are saved.

### Buttons and main menu

<img src="PaperTapeEmulator.JPG" alt="Earlier microSD emulator with Reader chess.abs and Punch PUNCH003.BIN on the main screen and Up, Down, Select buttons labelled from top to bottom" width="360">

*Main screen and labelled controls on the earlier microSD board. The button order is the same on V2 boards.*

With the ribbon connector at the top, the three buttons run from **Up** at the top, through **Down** in the middle, to **Select** at the bottom. The green LED indicates power; the red LED indicates reader, punch or USB storage activity.

The main menu displays the selected reader and punch filenames. Use short **Up/Down** presses to highlight Reader or Punch, then **Select** to open its file menu.

A short press is registered when the button is released; a long press is registered after approximately two seconds. Stop HP I/O before changing files, rewinding or configuring the emulator: ordinary menus do not pause emulation.

The following functions are available from the main menu:

| Button | Position | Short press | Long press (2 seconds) |
| --- | --- | --- | --- |
| Up | Top | Switch between Reader and Punch | Enter USB mass storage mode |
| Down | Middle | Switch between Reader and Punch | Rewind the selected reader tape |
| Select | Bottom | Open the highlighted section's file menu | Enter the configuration menu |

In file menus, short **Up/Down** presses move through the list and stop at either end; short **Select** opens the highlighted file (or creates a new punch file). The selected filename is underlined. In configuration, short **Up/Down** presses wrap through the options, and short **Select** changes an option or selects **EXIT**. In USB mass storage mode, safely eject on the computer, then use a **short Select** press to return.

Use the long-press shortcuts from the main menu. **While USB mass storage mode is active, avoid long presses on all three buttons:** the firmware handles those shortcuts before checking the USB mode, so they can enter menus or access files while the computer owns the SD card.

### Reader operation

To select a reader file:

1. Select **Reader** in the main menu using the Up and Down buttons.
2. Press Select to open the reader file selection menu.
3. Use the Up and Down buttons to browse the available files.
4. Press Select to open the desired file and return to the main menu.

The selected file is opened and positioned at the beginning, ready to be read by the HP computer. Reading takes place automatically in response to requests from the HP paper tape reader interface.

The current reader filename is displayed in the main menu and saved in `/ptape.cfg`. It is reopened from the beginning after a power cycle; **the reader position is not saved**.

At end of file, the firmware continues to acknowledge reader requests and returns `0xFF` (octal `377`) for each further request. It does not stop or automatically rewind. With no reader file open, it sends no acknowledgement. A filename shown on the display records the selection; it is not confirmation that the file opened successfully.

To read the same tape again, use the [rewind shortcut](#rewinding-a-paper-tape).

Selecting either a reader file or a punch file closes and reopens **both** selected files. This also restarts the reader from byte zero, even when only the punch selection changed. Returning from USB mass storage mode does the same.

Previously punched files can be selected as reader files. Stop punching and close the output first, as described below, so the reader sees the saved data.

### Punch operation

There is no need to manually create an empty file on the SD card before using the paper tape punch.

To create a new punch file:

1. Select **Punch** in the main menu.
2. Press Select to open the punch file selection menu.
3. Select **+ New punch file** at the top of the list.
4. The emulator automatically creates a new file, selects it as the active punch file and returns to the main menu.

New punch files are created in the `/tapes/` directory and automatically assigned filenames such as:

- `PUNCH000.BIN`
- `PUNCH001.BIN`
- `PUNCH002.BIN`
- ...

The emulator uses the first unused sequence number between 000 and 999, leaving existing files intact. Creation fails if all 1,000 names are in use or the card cannot create a file; the menu returns to the main screen without a dedicated error message. Keep the 32-entry file-menu limit in mind when accumulating output files.

Alternatively, an existing file can be selected from the punch file menu. Any new data punched by the HP computer is then appended to the end of the existing file.

The selected punch filename is saved in the configuration file and remembered across power cycles.

### Closing punch files

The firmware calls SdFat's `write()` for each received byte and keeps the file open. SdFat buffers writes; there is no per-byte `flush()` and no automatic close when the HP program stops. Saving configuration alone does not close the punch file. The firmware does not report failed data writes on the display.

There is no close-only menu command. Selecting another existing punch file or creating a new one closes the previous file, committing its buffered data and file metadata through SdFat. The replacement punch file is then open for appending. Entering USB mass storage mode closes both files and synchronises the card before handing it to the computer.

**Close the output before removing power.** If the emulator is powered off while a punch file is still open, some or all of the punched data may be lost, and the file may be incomplete or corrupted.

Before powering off after punching, first stop the HP punch program, then do one of the following:

- Select another existing punch file.
- Create a new punch file.
- Enter USB mass storage mode.

Wait for the action to complete before removing power. These actions close the previous output file; do not send more punch data to the newly opened file if you are about to power off.

To retrieve punched data on a modern computer, enter USB mass storage mode and copy the desired files from the `/tapes/` directory.

### Configuration

From the main menu, hold **Select** for two seconds. Short **Up/Down** presses select an option; short **Select** toggles its value. Select **EXIT** to return to the main menu and apply the idle flag levels.

| Display label | Settings | Purpose | Default without `/ptape.cfg` |
| --- | --- | --- | --- |
| `RDR CMD ACTIVE` | HIGH / LOW | Active level of the HP's read command | LOW |
| `RDR FLAG ACTIVE` | HIGH / LOW | Active level of the reader acknowledgement (flag) pulse | LOW |
| `RDR DATA ACTIVE` | HIGH / LOW | Reader data logic sense | HIGH |
| `PUN CMD ACTIVE` | HIGH / LOW | Active level of the HP's punch command | LOW |
| `PUN FLAG ACTIVE` | HIGH / LOW | Active level of the punch acknowledgement (flag) pulse | LOW |
| `PUN DATA ACTIVE` | HIGH / LOW | Punch data logic sense; also used for PAPER_LOW polarity | HIGH |
| `SIGNAL LEVEL` | +5V / +12V | Shared interface signal level for both ports | +5V |
| `EXIT` | — | Return to the main menu | — |

Data polarity determines which electrical level represents a data bit of 1. Command and flag polarity determine the active levels of the handshake. In firmware V1.2 and the corrected V2.0, use **LOW** data polarity for GND TRUE interfaces and **HIGH** for POS TRUE interfaces. Match command and flag settings separately to the HP card's jumpers; see [supported HP interfaces](#supported-hp-interfaces).

Settings are saved to `/ptape.cfg` on each change and when selecting EXIT. File selections also save this file. It is read at startup and when a card is inserted, restoring the signal level, polarities and selected filenames. No manual configuration file is required.

The owner-supplied [example `ptape.cfg`](ptape.cfg) selects **12 V** signalling, LOW reader/punch data, LOW command levels, LOW reader flag and HIGH punch flag. It selects `hp21xx-punch-test.abs` and `PUNCH008.BIN`; these are examples, not required filenames or universal card settings. Check your interfaces before reusing it. The sample is currently supplied as an untracked file in this checkout.

### Rewinding a paper tape

From the main menu, hold **Down** for two seconds. The emulator displays `Rewinding file` and reopens the selected reader file at byte zero. This does not close the punch file. Stop HP I/O first; emulation is not serviced during the two-second confirmation message.

### USB mass storage mode

The contents of the SD card can be accessed directly from a modern computer without removing the card from the emulator.

1. Connect the emulator to the computer using a USB data cable.
2. Stop HP reader/punch activity, return to the main menu and hold **Up** for two seconds. A recognised SD card and USB power from the computer are required.
3. The SD card appears as a removable USB storage device.
4. Copy paper tape images to or from the `tapes` directory.
5. Safely eject or unmount the USB storage device on the computer.
6. Briefly press **Select** on the emulator to exit USB mass storage mode and resume normal operation. Avoid long presses while in this mode.

Entry closes the reader and punch files and synchronises pending card writes. Paper tape emulation is suspended while the computer owns the SD card. After ejecting and exiting, the firmware remounts the filesystem, refreshes the menus and reopens the selected files: the reader starts at byte zero and the punch resumes appending.

The firmware does not reload `/ptape.cfg` when exiting USB mass storage mode. If you edit that file on the computer, safely eject, exit the mode and power-cycle the emulator to load the changes. Normal menu changes save settings without this extra step.

USB transfer speeds are limited by the STM32F103 and the SD card interface. Using a small partition, as recommended above, helps reduce the time required by the host computer to access the filesystem.

### Paper tape file format

The emulator operates at the paper tape byte-stream level. Each file byte represents one eight-channel paper tape character. Reader requests transfer those bytes in order, and punch requests store the received bytes in order.

The emulator does not interpret or convert HP absolute binary records, ASCII text or other tape formats, and it does not add leaders, trailers or checksums. A file for the HP absolute binary loader must already contain a correctly formatted absolute binary paper tape image. Changing a filename extension does not convert its contents.

## Connecting the emulator to the HP computer

### Supported HP interfaces

The emulator connects to the external-device connector of an HP interface card, not directly to the CPU backplane. Use one card for the reader connection and another for the punch connection when both functions are required. The cable uses eight data bits even on a 16-bit microcircuit interface.

| HP interface family | Emulator signal level | Data polarity | Connection notes |
| --- | --- | --- | --- |
| 12566A / 12566B, GND TRUE variants | +5V | LOW | Match command and flag settings to the card's jumpers. |
| 12566A / 12566B, POS TRUE variants | +5V | HIGH | Check the option and actual board; the family name alone does not establish logic sense. |
| 12566C | +5V | Match the configured card | The PCB identifies this family as supported; check the card's data and handshake configuration. |
| Positive-voltage 12597A family, including reader -002 and punch -003/-005 interfaces | +12V | Match the card; the supplied example uses LOW | Check the exact variant, connector signals and handshake jumpers against its manual. Older documentation uses -02/-03 numbering. |
| Negative-voltage 12597A-001 / -01, board 12597-6002 | **No direct connection** | Not applicable | Uses ground and negative voltages. It requires conversion to a supported positive-voltage interface before use. |

HP's [1978 hardware data, 12566 specifications](https://www.bitsavers.org/pdf/hp/1000/5953-0894_HP_1000_Computers_Hardware_Data_Aug78.pdf#page=81) distinguishes ground-true standard cards from positive-true option 002. Positive or negative **voltage range** and positive-true or ground-true **data sense** are separate properties. The [HP manuals](#hp-reference-documentation), the fitted card's part number and its jumper wiring take precedence over a generic setting example. This table describes supported configurations, not a test record for every card revision.

**The voltage selection is shared by the reader and punch outputs.** Use two 5 V interfaces or two positive-voltage 12 V interfaces; do not connect cards requiring different levels. In particular, selecting +12V can expose a 5 V card to the wrong voltage. A LOW/HIGH polarity change does not make negative-voltage interfaces compatible. Set the voltage with the HP cables disconnected, and stop HP I/O before changing polarity.

### Cable construction and connector numbering

The HP external connector is a **48-pin, 0.156-inch (3.96 mm) pitch** connector; EDAC and Sullins manufacture connectors of this type. Match the connector to the actual HP card. I used a **26-pin ribbon connector** at the emulator and split the cable into two 13-conductor halves, one for each HP connector.

The current emulator's connector is **J5**, a 2 × 13 IDC header. The tables use connector **contact numbers**, not left-to-right positions in a photograph. IDC pins alternate between the two rows: conductors 1–13 and 14–26 are the punch and reader cable halves, not individual physical rows. Identify pin 1 from the PCB/header marking and maintain the cable's pin-1 identification through the IDC plug.

HP connectors use both numbered and lettered contacts; `AA` is a contact label, not a pair of A contacts. Read the correct mating-face or solder-side drawing in the HP manual: the two views are mirrored. Verify continuity from each numbered emulator contact to the specified HP contact before applying power. The signal directions below are relative to the emulator and were checked against its schematic.

### Optional 5 V supply from the HP

The emulator can be powered from USB-C without modifying an HP card. Alternatively, an HP card can supply **5 V** through the cable. I modified my 12566 cards to put 5 V on the otherwise unused HP contact **20**; the original cable design also uses contact 20 on the 12597. Confirm that this contact is unused on your exact card and cable before making the modification. This is an optional modification, not a standard power output guaranteed on every HP card.

The punch cable carries that supply to emulator pin **1**, and the reader cable to pin **26**. Leave these power connections unconnected when using an unmodified card and USB power. Connect signal grounds as shown. **The cable power supply is always 5 V, including when 12 V signalling is selected**; the emulator generates its higher signal voltage internally.

Schottky diodes D3 (USB), D4 (punch supply) and D6 (reader supply) feed the common emulator supply while limiting backfeeding between supply inputs. They do **not** provide galvanic isolation: USB, reader and punch grounds are connected together. The original intent was to allow USB and HP power together, and potentially reader/punch connections to separate computers; the diodes alone do not establish that arbitrary combinations of equipment or ground potentials are safe.

### Reader cable pinout

| Emulator 26-pin contact | Signal | Direction | HP 12566 contact | HP 12566 signal | HP 12597 contact | HP 12597 signal |
| --- | --- | --- | --- | --- | --- | --- |
| 14 | NC | — | N/A | N/A | — | — |
| 15 | INCR | HP → emulator | 22 | Device command | AA | Read |
| 16 | OUTFR | emulator → HP | 23 | Device flag | 23 | Feed hole |
| 17 | OUT7 | emulator → HP | 8 | Bit 7 | 8 | Bit 7 |
| 18 | OUT6 | emulator → HP | 7 | Bit 6 | 7 | Bit 6 |
| 19 | OUT5 | emulator → HP | 6 | Bit 5 | 6 | Bit 5 |
| 20 | OUT4 | emulator → HP | 5 | Bit 4 | 5 | Bit 4 |
| 21 | OUT3 | emulator → HP | 4 | Bit 3 | 4 | Bit 3 |
| 22 | OUT2 | emulator → HP | 3 | Bit 2 | 3 | Bit 2 |
| 23 | OUT1 | emulator → HP | 2 | Bit 1 | 2 | Bit 1 |
| 24 | OUT0 | emulator → HP | 1 | Bit 0 | 1 | Bit 0 |
| 25 | GND | Common | 24 | Ground | 24 | Ground |
| 26 | +5V | HP → emulator (optional) | 20 | Optional 5 V supply | 20 | Optional 5 V supply |

`INCR` is the read command from the HP. `OUTFR` returns the reader flag/feed-hole acknowledgement; `OUT0`–`OUT7` carry the selected file's byte to the HP.

### Punch cable pinout

**This pinout corrects errors in an earlier README. If you built a cable from the old table, recheck every connection.**

| Emulator 26-pin contact | Signal | Direction | HP 12566 contact | HP 12566 signal | HP 12597 contact | HP 12597 signal |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | +5V | HP → emulator (optional) | 20 | Optional 5 V supply | 20 | Optional 5 V supply |
| 2 | GND | Common | 24 | Ground | 24 | Ground |
| 3 | IN0 | HP → emulator | A | Bit 0 | A | Bit 0 |
| 4 | IN1 | HP → emulator | B | Bit 1 | B | Bit 1 |
| 5 | IN2 | HP → emulator | C | Bit 2 | C | Bit 2 |
| 6 | IN3 | HP → emulator | D | Bit 3 | D | Bit 3 |
| 7 | IN4 | HP → emulator | E | Bit 4 | E | Bit 4 |
| 8 | IN5 | HP → emulator | F | Bit 5 | F | Bit 5 |
| 9 | IN6 | HP → emulator | H | Bit 6 | H | Bit 6 |
| 10 | IN7 | HP → emulator | J | Bit 7 | J | Bit 7 |
| 11 | OUTFP | emulator → HP | 23 | Device flag | 23 | Flag |
| 12 | INCP | HP → emulator | 22 | Device command | AA | Punch |
| 13 | PAPER_LOW | emulator → HP | 6 | Bit 5 | 6 | Low tape |

`INCP` is the punch command from the HP, and `IN0`–`IN7` carry its byte. `OUTFP` acknowledges the byte. `PAPER_LOW` is an emulator output connected to Bit 5 on a 12566 input register or Low tape on the 12597.

The firmware drives `PAPER_LOW` to its intended “paper available” state using the punch data polarity setting. It does not assert it for a missing SD card, a full card, end of a reader file or a closed punch file. Diagnose storage and open-file problems separately from this status signal.

## Hardware and assembly

### PCB and manufacturing files

The editable [KiCad project](kicad/hp21xx_papertape_emulator/hp21xx_papertape_emulator.kicad_pro), [schematic](kicad/hp21xx_papertape_emulator/hp21xx_papertape_emulator.kicad_sch) and [PCB layout](kicad/hp21xx_papertape_emulator/hp21xx_papertape_emulator.kicad_pcb) in the current tree describe **V2.1**. The project includes its custom symbol and footprint libraries. Use the source schematic and layout to check connections; the [schematic PDF](kicad/hp21xx_papertape_emulator/hp21xx_papertape_emulator.pdf) is a separate export and should not be assumed to include later changes.

| Hardware / file set | Manufacturing files | Use |
| --- | --- | --- |
| Current V2.1 | [Gerber and drill ZIP](kicad/hp21xx_papertape_emulator/jlcpcb/production_files/GERBER-hp21xx_papertape_emulator.zip), [assembly BOM](kicad/hp21xx_papertape_emulator/jlcpcb/production_files/BOM-hp21xx_papertape_emulator.csv), [component placement / CPL](kicad/hp21xx_papertape_emulator/jlcpcb/production_files/CPL-hp21xx_papertape_emulator.csv) | Files in `jlcpcb/production_files/`; the ZIP was generated on 2026-11-29, and the placement file includes JP2/JP3. |
| V2.0 | [Original production files](https://github.com/MattisLind/hp21xx_papertape_emulator/tree/622b9d3dc1f30c3f11f17505c004752d530c8a08/kicad/hp21xx_papertape_emulator/jlcpcb/production_files), local tag `V2.0` (commit `622b9d3`) | Original full-size SD board without OLED polarity jumpers. Keep its Gerber, BOM and placement files together. |
| V1.x | [Earlier production files](https://github.com/MattisLind/hp21xx_papertape_emulator/tree/2c966d319f7fd779e300e29b564e3291e29685e9/kicad/hp21xx_papertape_emulator/jlcpcb/production_files), local tag `V1.1` (commit `2c966d3`) | Earlier microSD hardware. Use the corresponding archived PCB and enclosure. |
| Early, superseded design | [Gerber ZIP](kicad/hp21xx_papertape_emulator/production/hp21xx_papertape_emulator.zip), [BOM](kicad/hp21xx_papertape_emulator/production/bom.csv), [positions](kicad/hp21xx_papertape_emulator/production/positions.csv), [designators](kicad/hp21xx_papertape_emulator/production/designators.csv) in `production/` | **Do not use for current builds.** These January 2026 files include an earlier 20-pin J4 and do not describe the current hardware. |

Before ordering, review the Gerber preview and assembly selections against the chosen PCB revision, including SD socket, connector, LED circuit and OLED jumpers. Do not mix the legacy `production/` BOM with the current Gerbers. Manufacturing parameters beyond those in the design files are not specified here.

### Parts for manual assembly

The assembly BOM covers the surface-mount parts selected for factory assembly. The items below complete the board; confirm which parts your PCB assembly order actually includes. Supplier links are examples from the original build, not a guarantee of an unchanged listing.

| Component | Specification / purpose | Quantity | Part or example supplier |
| --- | --- | --- | --- |
| OLED module | 1.3-inch, 128 × 64 pixels, SH1106, I²C; must work at 3.3 V and match the pinout and mounting dimensions below | 1 | [Original display listing](https://www.aliexpress.com/item/1005007451015054.html) |
| User buttons | 6 × 6 mm tactile switches, 13 mm high; SW2 Up, SW3 Down, SW1 Select | 3 | [Example buttons](https://www.aliexpress.com/item/1005002487399422.html) |
| HP ribbon header | 26-pin, 2 × 13, 2.54 mm pitch, right-angle header with ejector latches; J5 | 1 | Amphenol FCI **71922-126LF**, [supplier](https://www.mouser.se/ProductDetail/649-71922-126LF) |
| Activity LED | Red, 5 mm; D1 | 1 | — |
| Power LED | Green, 5 mm; D2 | 1 | — |
| Programming/debug headers | 1 × 4, 2.54 mm pitch; J1 SWD and J2 USART1 | 2 | — |
| BOOT0 header and removable shunt | 1 × 2, 2.54 mm pitch; JP1, needed for serial bootloader selection | 1 set | — |
| Display screws | M2 × 5 mm, original four-point mounting arrangement | 8 for V1.x; 6 for three points on V2.x | [Original screw listing](https://www.aliexpress.com/item/32768907028.html) |
| Display standoffs | Nylon hex, M2, 6 mm long | 4 for V1.x; 3 for V2.x | [Original standoff listing](https://www.aliexpress.com/item/1005003577479911.html) |
| Display washers | Nylon, M2, 5 mm outside diameter × 1 mm thick | 8 for V1.x; 6 for three points on V2.x | [Original washer listing](https://www.aliexpress.com/item/1005008318320472.html) |

The original purchasing list specified eight screws, four standoffs and eight washers. V2.x removes the upper-left OLED mounting hole **H1** to clear the full-size SD socket; **H3, H5 and H7** remain. The reduced quantities above describe those three mounting points. Check the actual screw/washer stack and underside clearance before fitting the enclosure. The display fasteners are separate from the enclosure's cover screws.

A mating IDC plug, ribbon cable and suitable HP 48-pin connectors are also required; see [cable construction](#cable-construction-and-connector-numbering). V2.x includes reset switch SW4 in the surface-mount assembly BOM.

### OLED compatibility

Use an SH1106 module that meets these electrical and mechanical requirements; **1.3-inch OLED modules are not all interchangeable**.

| Requirement | Verified design / assembly information |
| --- | --- |
| Display | 128 × 64 pixels; the firmware instantiates U8g2's `U8G2_SH1106_128X64_NONAME_F_HW_I2C` driver |
| Interface | Four-pin I²C header, 2.54 mm pitch; pin 3 SCL (PB6), pin 4 SDA (PB7) |
| Supply | The emulator provides **3.3 V**; choose a module specified to operate at that voltage |
| Power pin order | V1.x/V2.0: pin 1 GND, pin 2 +3.3 V. V2.1: configurable using JP3 and JP2 |
| Module size | Documented assembly: 35 × 32 mm; mounting-hole grid 30.4 × 28.5 mm |
| Mechanical fit | The measured display front is 9.1 mm above the main PCB. The enclosure aperture follows a 28.5 × 15.3 mm illuminated area with its top 4 mm below the upper mounting-hole centres; check your module against the [enclosure inputs](box/README.md) |

The KiCad display symbol/placement entry is labelled **SSD1306**, but the implemented firmware driver and original parts list specify **SH1106**. The symbol name is not evidence that an SSD1306 module will work with this firmware. Confirm the controller, voltage, pin ordering and hole positions before buying a replacement.

#### V2.1 OLED polarity selection

**V2.1 uses the same firmware, full-size SD card and enclosure as V2.0.** The change is a pair of solder jumpers for the OLED power pins. The two displays below use the same four-pin connector, but one has GND on pin 1 and VCC on pin 2, while the other reverses them. Pins 3 and 4 carry SCL and SDA on both. Some displays have polarity jumpers on the back. V2.1 makes it easier to select the polarity on the emulator board before fitting the display.

<img src="DisplayProblem.JPG" alt="Two OLED modules: the left header is labelled VCC GND SCK SDA and the right header GND VCC SCL SDA" width="680">

*The first two power pins are reversed between these modules; the clock and data pins remain in positions 3 and 4.*

With power disconnected, read the **GND** and **VCC** markings on your display. On the component side of the emulator board, locate **JP3** (display pin 1) and **JP2** (display pin 2). On each jumper, solder the centre pad to **one** outer pad. Set both jumpers to the same side using the table below. Left and right assume you are looking at the component side with OLED header pins 1 through 4 running left to right.

| Display pin 1 | Display pin 2 | Solder bridge on both JP3 and JP2 |
| --- | --- | --- |
| GND | VCC (+3.3 V) | Centre to left (pads 1–2) |
| VCC (+3.3 V) | GND | Centre to right (pads 2–3) |

The schematic connects **JP3 centre pad 2 to OLED pin 1** and **JP2 centre pad 2 to OLED pin 2**. JP3 pad 1 is GND and pad 3 is +3.3 V; JP2 pad 1 is +3.3 V and pad 3 is GND. These are through-hole jumper footprints on the PCB, so identify the pad numbers before making the selected links. Connect only one outer pad to the centre of each jumper; bridging both sides shorts the supply. With the display disconnected, check continuity, then verify the supply polarity at the OLED header before installing the module.

### Assembly checks

1. Inspect the assembled board and compare it with the correct revision's schematic and BOM. Confirm the SD socket and card-detect connections, and fit any parts omitted from the assembly order.
2. Fit the programming headers, BOOT0 header, three user buttons, ribbon header and LEDs as needed. Observe LED polarity and the connector's pin-1 marking.
3. Set the OLED power connections with power disconnected. Use the documented spacers and verify that the display and underside screw heads clear the SD socket and enclosure.
4. Check for supply shorts, then power the board from USB-C with the HP cables disconnected. Verify OLED supply polarity before connecting the display. Program the matching firmware and check the menu and LEDs before connecting the HP.

<p>
  <img src="box/IMG_7702.JPG" alt="Earlier microSD board viewed from above, showing the ribbon header, display, LEDs and three user buttons" width="280">
  <img src="box/IMG_7705.JPG" alt="Side view of the earlier board showing the display on standoffs, extended LED leads and underside display screws" width="280">
</p>

*Earlier hardware shown for assembly reference: component arrangement and display mounting. Use the current PCB files for V2.1 details.*

### Activity LED and reset-state changes

V2.0 and V2.1 connect D1's anode to 3.3 V; PC13 sinks current through R3 (1 kΩ). Firmware V2.0 therefore turns the activity LED on with LOW and off with HIGH. V1.x boards use an active-high LED circuit and need V1.x firmware. In the current schematic and BOM, R64 and R76 are 2.2 kΩ pull-downs that hold the corresponding MOSFET gates low during reset. Use the [schematic and layout](kicad/hp21xx_papertape_emulator) for component and decoupling details.

## Enclosure

Choose the enclosure for the PCB's SD card socket:

| Hardware | Enclosure files | Notes |
| --- | --- | --- |
| V2.0 / V2.1, full-size SD | Current [FreeCAD model](box/cad/hp21xx_enclosure.FCStd), [upper shell STL](box/cad/upper_shell.stl), [bottom cover STL](box/cad/bottom_cover.stl), [STEP export](box/cad/hp21xx_enclosure.step) | V2 enclosure with the full-size SD opening; three OLED mounting points. |
| V1.x, microSD | [Earlier CAD and STLs](https://github.com/MattisLind/hp21xx_papertape_emulator/tree/2c966d319f7fd779e300e29b564e3291e29685e9/box/cad), local `V1.1` snapshot, commit `2c966d3` | Uses the earlier microSD access opening and four display mounting points; do not print the current V2 files for an unchanged V1.x build. |

See the [detailed CAD README](box/cad/README.md) for editing, assembly, dimensions and fit checks, and [enclosure design inputs](box/README.md) for the measurements. The original editable model is the `.FCStd` file; it includes a dimensions spreadsheet and does not require an additional workbench. The STLs contain the two halves in assembly coordinates; orient them appropriately in the slicer.

The documented V2 envelope is **71.2 × 82.1 × 18.1 mm**, excluding protruding parts. The model uses a 67.2 × 78.1 mm cavity for the measured 66.6 × 77.5 mm board. Some dimensions remain provisional, particularly the seated SD card height/depth and mating cable/latch clearances. Verify them against your assembled board before ordering a print. The CAD notes describe intended SLA resin manufacture, but do not validate a particular resin, printer profile or layer settings.

### Mechanical assembly

Fit the display standoffs, washers and screws listed in [parts for manual assembly](#parts-for-manual-assembly) before closing the case. The four corner PCB holes are separate from the OLED mounting holes.

The enclosure needs **four countersunk self-tapping cover screws**. Each passes through the bottom cover, its short post and a 2.5 mm PCB corner hole, then threads into the longer post in the upper shell. The paired posts clamp the board without separate PCB mounting screws. The CAD notes start from roughly 2.2 mm nominal screw diameter, a 1.7 mm pilot and a 4.4 mm countersink head, but **no purchased screw type or length has been validated**. Choose actual screws and check length, head shape and engagement against the CAD and print material; the M2 × 5 mm display screws are not a specified substitute.

Seat the PCB on the short posts in the bottom tray, then fit the upper shell. Check the 2.5 mm underside clearance against display screw heads and solder joints, and verify button movement, LED clearance and access to USB-C, the SD card and ribbon connector latches before tightening the cover screws.

<img src="box/cad/Box.JPG" alt="Earlier black printed enclosure with two LEDs, three buttons and the Reader and Punch main screen visible" width="440">

*An earlier printed enclosure; use the enclosure files matching your SD card socket. The assembled V2 enclosure is shown in the [introduction](#introduction).*

## Firmware building and programming

The STM32F103C8 firmware uses the official STM32 Arduino core, SdFat, U8g2 and a separate TinyUSB STM32 port. Select firmware by [hardware revision](#hardware-and-firmware-compatibility) before programming. USB mass storage mode transfers SD card files; it is not the firmware programming interface.

### Downloading precompiled firmware

Use [firmware V2.0](binaries/hp21xx_papertape_emulator.ino.v2.0.bin) for V2.0/V2.1 boards or [firmware V1.2](binaries/hp21xx_papertape_emulator.ino.v1.2.bin) for V1.x boards. Download the raw binary file from GitHub, rather than saving its HTML preview page. The other binaries in [`binaries/`](binaries) are retained for historical use; see [firmware releases](#firmware-releases).

USART1 programming below can write the downloaded `.bin` directly. **`make program` instead builds and programs the source in your checkout** using its ELF file; it does not select a binary from `binaries/`. For V1.x, use the matching V1.2 source checkout rather than main. Merely changing the Makefile's `VERSION` or the output filename does not change the LED drive or firmware version displayed by the program.

### Building and programming with Docker and Make

Install Docker and Make, start the Docker engine, and run these commands from the repository root:

```sh
make setup  # Build the tool image and install its dependencies; required on first use
make        # Build the checked-out firmware (same as make firmware)
```

`make setup` is also an automatic dependency of firmware and programming targets. Its first run needs network access to download the container packages, STM32 core and libraries. It records completion in `build/docker-image.stamp`. `make image` explicitly rebuilds the tool image when needed.

Build outputs (`.bin`, `.hex`, `.elf`) are written to `build/firmware/`; compiler intermediates are in `build/docker-compile/`. The build does not program the board or update the tracked release binary.

Release generation is a separate, optional maintainer action:

```sh
make release  # Build, copy the versioned binary into binaries/, then print its SHA-256
```

On main, this replaces `binaries/hp21xx_papertape_emulator.ino.v2.0.bin`. It does not create a Git tag or publish a release. `make compare` builds and compares against the historical V1.00 binary; a difference is expected for newer firmware and is not by itself a failed functional test.

### Programming using ST-Link

Connect ST-Link using **3.3 V SWD logic**. J1 is a four-pin programming header, not a standard keyed ST-Link connector; identify its marked pin 1 rather than assuming adapter cable order.

| ST-Link signal | Emulator J1 | STM32 connection |
| --- | --- | --- |
| Target-voltage sense / VTref, if the probe provides it | Pin 1, +3.3 V rail | Voltage reference, not a 5 V input |
| SWDIO | Pin 2 | PA13 |
| SWCLK | Pin 3 | PA14 |
| GND | Pin 4 | GND |

Power the emulator from USB-C with the HP cables disconnected. If your probe's 3.3 V pin is a **power output**, rather than a voltage-sense input, leave it disconnected when the board is already powered. J1 has no NRST pin. Leave BOOT0 unjumpered for normal flash startup.

```sh
make probe    # Optional: identify the STM32 through ST-Link
make program  # Build, back up flash, program, verify loaded sections, then reset/run
```

The programming script saves the previous **64 KiB** of flash to a timestamped file in `build/stlink/` before loading the ELF. GDB verifies the loaded sections before resetting the MCU. After programming, check the displayed version: V2.0 on V2.x or V1.2 on V1.x. A successful flash verification checks programming, not the complete HP interface.

<details>
<summary>USB access, OpenOCD bridges and remote ST-Link</summary>

On Linux, the script passes `/dev/bus/usb` into the container. Docker must be allowed to access the attached ST-Link. Programming diagnostics and bridge logs are stored under `build/stlink/`.

On macOS, the script uses native OpenOCD to access USB, since the project's Docker workflow does not pass ST-Link USB through Docker Desktop. It downloads a checksum-verified OpenOCD into `build/stlink/` using the host's `curl`, `tar` and `shasum`. `make probe` runs native OpenOCD directly. For programming it starts the native bridge, runs GDB in Docker, then stops the bridge. No host Arduino installation is needed. See also [Docker Desktop's USB FAQ](https://docs.docker.com/desktop/troubleshoot-and-support/faqs/general/).

The programming bridge listens on TCP port **3333**. On a Mac, `make bridge` starts it manually and leaves it running. In another terminal, `make program PROGRAM_HOST=host.docker.internal` uses that existing bridge. `make program PROGRAM_HOST=hostname` can use an OpenOCD bridge on another machine with ST-Link attached. An existing bridge must expose the expected STM32F1 target on that port.

</details>

### Programming using USART1 (V2.0 / V2.1)

The STM32 factory bootloader programs the board through USART1 on J2.
Use a USB–UART adapter such as an FT232 configured for **3.3 V logic on
TX and RX**. **Do not use RS-232 or 5 V TTL signaling.** Power the board
through USB-C and leave J2 pin 1 unconnected.

| USB–UART adapter | V2.0 / V2.1 board |
| --- | --- |
| TX | J2 pin 3 (STM32 RX) |
| RX | J2 pin 2 (STM32 TX) |
| GND | J2 pin 4 (GND) |

1. **Enter the bootloader.** Fit the BOOT0 jumper at JP1 and press and release
   the SW4 reset button. The STM32 samples BOOT0 at reset. If you powered up
   with JP1 already fitted, the board will already be in bootstrap mode and
   you can skip the button press.
2. **Write and verify the firmware.** From the repository root, run the
   appropriate command below. Wait for `stm32flash` to report that writing
   and verification reached 100%.
3. **Start the firmware.** Remove the BOOT0 jumper and press and release SW4
   again to boot from flash.

On macOS, install the native tool with `brew install stm32flash`. Replace
`PORT` with your adapter's device path, for example `/dev/cu.usbserial-A501W3K5`.

```sh
stm32flash -w binaries/hp21xx_papertape_emulator.ino.v2.0.bin -v PORT
```

On Linux, run `make setup` to build the Docker image with `stm32flash`.
Replace both occurrences of `/dev/ttyUSB0` if your adapter uses a different
device path.

```sh
docker run --rm --platform linux/amd64 --device /dev/ttyUSB0 \
  -v "$PWD:/workspace:ro" hp21xx-firmware:1.1 \
  stm32flash -w binaries/hp21xx_papertape_emulator.ino.v2.0.bin -v /dev/ttyUSB0
```

J2 pin 2 is STM32 **PA9 / USART1 TX**, pin 3 is **PA10 / USART1 RX**, pin 4 is ground, and pin 1 is the board's 3.3 V rail. Fit the shunt only for entering the factory bootloader; remove it and reset after writing. Earlier boards with BOOT0 access use a power cycle where no reset button is fitted; confirm the header against that revision's schematic and program its matching V1.2 binary. Very early boards without BOOT0 access can be programmed through SWD.

### Building with the Arduino IDE

The sketch can also be built with the official STM32 core in the Arduino IDE. Install the versions listed below and replace the bundled TinyUSB STM32 port with [TinyUSB-Arduino-STM32](https://github.com/code-fiasco/TinyUSB-Arduino-STM32), following that project's instructions. Use the same SdFat compile definitions as the Makefile; the screenshot alone does not set them. Select the upload method for your programmer.

<img src="Arduino-config.png" alt="Arduino IDE Tools menu with the Generic STM32F1 series BluePill F103C8 target, smallest optimisation, Newlib Nano, USB support None and OpenOCD STLink SWD" width="720">

*Arduino board settings used by the build. USB support is None in the core because the separate TinyUSB port supplies USB mass storage.*

### Build environment and dependencies

The [Makefile](Makefile), [Dockerfile](Dockerfile) and [setup script](scripts/arduino_setup.py) define the current build. [Script documentation](scripts/README.md) explains the programming helpers.

| Dependency | Pinned version / revision |
| --- | --- |
| Container base | `debian:bookworm-slim`, `linux/amd64` |
| Arduino CLI | 1.1.1 |
| Official STM32 core | 2.11.0 |
| U8g2 | 2.36.19 |
| Adafruit TinyUSB | 3.7.7 |
| [SdFat](https://github.com/greiman/SdFat/tree/cda057318bec196183d4cc92b01bc1dd64bbfb02) | 2.3.1, commit `cda057318bec196183d4cc92b01bc1dd64bbfb02` |
| [TinyUSB-Arduino-STM32](https://github.com/code-fiasco/TinyUSB-Arduino-STM32/tree/d722701738f48234fd9fb6a4110e7885ef2393da) | commit `d722701738f48234fd9fb6a4110e7885ef2393da` |

Make selects `linux/amd64`, including on Apple Silicon, because the pinned STM32Tools package has no Linux ARM64 release. Docker Desktop supplies the emulation. The tool image also installs the compiler, OpenOCD, GDB and `stm32flash`.

The target is **Generic STM32F1 / BluePill F103C8**, smallest (`-Os`) optimisation, Newlib Nano, no debug, core USB support None, generic Serial enabled, low/full USB speed and OpenOCD STLink (SWD). SdFat is compiled with `SDFAT_FILE_TYPE=1`, `FAT12_SUPPORT=1`, `USE_UTF8_LONG_NAMES=1` and `USE_BLOCK_DEVICE_INTERFACE=1`. These settings select FAT12/16/32 rather than exFAT, enable long filenames and provide the raw block access used by USB mass storage.

## Firmware releases

V1.x firmware drives the earlier active-high activity LED. V2.0 firmware drives the active-low LED on V2.0/V2.1 hardware. Both maintained versions provide reader/punch emulation, SD storage, OLED menus and USB mass storage. Use the [compatibility table](#hardware-and-firmware-compatibility) when choosing a binary.

Dates below are repository history dates, not dates of GitHub Releases. V2.0 has several builds under the same displayed version; use the current corrected binary.

| Firmware | Date / history | Hardware | Binary | Source snapshot |
| --- | --- | --- | --- | --- |
| **V2.0, corrected build** | First added 2026-11-08; latest binary update 2026-11-23 | V2.0 / V2.1 | [V2.0](binaries/hp21xx_papertape_emulator.ino.v2.0.bin) | [Corrected source, `a8a21d8`](https://github.com/MattisLind/hp21xx_papertape_emulator/tree/a8a21d8eb063ef3d7adf1539845c9a3663a367a5), maintained on [main](https://github.com/MattisLind/hp21xx_papertape_emulator/tree/main) |
| **V1.2** | 2026-11-23; binary also added to main on 2026-11-29 | V1.0 / V1.1 | [V1.2](binaries/hp21xx_papertape_emulator.ino.v1.2.bin) | Local branch `firmware/v1.2`, commit `bd44199a2bf6b32a683873f2d4dc63b6cb692521`; see publication status below |
| V1.1 | 2026-11-07 | V1.x | [V1.1](binaries/hp21xx_papertape_emulator.ino.v1.1.bin) | [Source and hardware, `2c966d3`](https://github.com/MattisLind/hp21xx_papertape_emulator/tree/2c966d319f7fd779e300e29b564e3291e29685e9), local tag `V1.1` |
| V1.00 | Binary added 2026-06-16 | Earlier V1.x hardware; superseded | [V1.00](binaries/hp21xx_papertape_emulator.ino.v1.00.bin) | [Snapshot, `965af28`](https://github.com/MattisLind/hp21xx_papertape_emulator/tree/965af289284fd3220a4a3792e1c71f8e456aa581) |
| V0.01 | Binary added 2026-06-15 | Early hardware; compatibility with later revisions not established | [V0.01](binaries/hp21xx_papertape_emulator.ino.v0.01.bin) | [Published `version-0.01` tag](https://github.com/MattisLind/hp21xx_papertape_emulator/tree/version-0.01) |

### V2.0 for V2.x hardware

- Active-low activity LED drive and `V2.0` in the menu header.
- Corrected reader/punch data polarity handling, with the V1.1 configuration persistence fix retained.
- Docker/Make builds using the official STM32 Arduino core and pinned libraries.

The November 23 binary includes the polarity correction. The local **`V2.0` tag at `622b9d3` is the November 8 PCB manufacturing snapshot** and predates that corrected firmware. It is useful for the original V2.0 hardware files, not as the recommended firmware source.

### V1.2 for V1.x hardware

- Corrected reader/punch data polarity handling, matching V2.0's logic sense settings.
- Retains active-high activity LED drive, the existing display layout and buffered SD writes.
- Includes all fixes from V1.1; recommended over V1.00 or V1.1 on earlier hardware.

The binary in main is byte-for-byte identical to the one on the local `firmware/v1.2` branch. That branch is based on the V1.1 snapshot. **Main's source still builds V2.0**, even though it also contains the V1.2 binary.

### Earlier firmware

**V1.1** added the menu-header version indicator, fixed restoration of `device.use12V` from `/ptape.cfg` and introduced the container build environment. The existing project record reports successful ST-Link programming/readback on the original hardware, confirmation of the V1.1 menu indicator, and retention of the 12 V setting after a power cycle. V1.2 supersedes it.

**V1.00** moved to the official STM32 Arduino core and TinyUSB. **V0.01** used the earlier Maple/Roger Clark core and USBComposite/USBMassStorage libraries. These binaries and source snapshots are historical; build them with the dependencies documented at their own revisions rather than assuming the current Docker image reproduces them.

### Source and release publication status

A public remote check on **2026-12-01** found only the `main` branch and `version-0.01` tag, and no GitHub Releases. The local `V1.1` and `V2.0` tags are not published under those names; links above use their commits, which are in main's history. No V1.2 or V2.1 tag exists locally or remotely. V2.1 uses firmware V2.0 and does not need its own firmware binary.

The V1.2 binary is available in main, but its source branch `firmware/v1.2` is only present locally in this checkout. A fresh public clone cannot obtain that branch by name until the owner publishes it. Release publication and version tags remain owner tasks; no missing release is implied by the Docker image name `hp21xx-firmware:1.1`, which is a build-tool image name rather than a firmware version.

## Troubleshooting

Stop HP I/O before changing cables, file selections or configuration. Disconnect power before changing OLED links or checking wiring.

| Symptom | Possible cause or solution |
| --- | --- |
| Blank OLED display | Verify board power and the display's 3.3 V supply, four-pin ordering and I²C connections. The firmware expects an SH1106 module; the schematic's SSD1306 label is not a controller-compatibility guarantee. |
| OLED power polarity is wrong | Disconnect power immediately. On V2.1, check JP3 for display pin 1 and JP2 for pin 2 against the [jumper table](#v21-oled-polarity-selection). Check for links to both outer pads before repowering. Earlier boards have a fixed power-pin order. |
| SD card is not recognised | Insert the correct card type fully; check FAT12/16/32 formatting and the socket's card-detect contact. exFAT/NTFS are unsupported. After correcting the card, restart with it inserted to initialise the filesystem again. |
| Tape files do not appear | Put regular files directly in `/tapes/`, not subdirectories. Keep names within 63 bytes and the directory within the 32-entry menu limit, including hidden files. After USB changes, safely eject and exit USB mode to refresh the list. |
| SD card access is slow | Use the recommended approximately 32 MB partition; much larger filesystems can increase access time. No specific throughput is guaranteed. |
| USB mass storage access is slow | Transfers share the STM32F103 and SPI SD interface. Keep the FAT partition small; copy large collections with an external card reader while the emulator is powered off if preferred. |
| USB mass storage mode will not start | It requires a recognised SD card and detected USB power. Connect a USB **data** cable to the computer, then hold Up from the main menu. |
| Reader data is wrong or inverted | Check `RDR DATA ACTIVE`, the eight data wires and the card's actual logic sense. Use V1.2 on V1.x or the corrected V2.0 on V2.x. Confirm that the file already contains the required tape format. |
| Punched data is wrong or inverted | Check `PUN DATA ACTIVE`, the eight punch input wires, shared signal voltage and the card configuration. Use the corrected firmware and the [all-byte punch test](#hp-punch-test-at-select-code-13). |
| Reader supplies repeated `377` (octal) | The file has reached EOF; this firmware returns `0xFF` on further requests. Rewind or select the intended reader file. |
| HP waits indefinitely for reader/punch completion | Confirm that the relevant file opened on a recognised card, USB mode is off, the HP program uses the correct select code, and command/flag wiring and polarity match the card. A displayed filename alone does not confirm a successful open. |
| PAPER_LOW does not indicate missing media | The firmware holds its intended paper-available state; it does not report SD presence, free space or file-open status. Check those separately. |
| Missing punched data after power-off | Writes are buffered. Stop the HP program and [close the punch file](#closing-punch-files) by switching/creating a punch file or entering USB mode before removing power. |
| Unexpected old data in a punch file | Existing files are appended to, including after a power cycle. Choose **+ New punch file** for a fresh capture. |
| A new punch file is not created | Check that the card has free space and that an unused name remains in `PUNCH000.BIN`–`PUNCH999.BIN`. Creation errors return to the main menu without a dedicated error message. |
| Activity LED stays lit or acts inverted | Check that firmware matches the PCB: V1.x LED drive is active high; V2.x is active low. Also check LED orientation. |
| Saved settings do not return | A usable SD card is required to save `/ptape.cfg`. V1.00 had the voltage-restoration bug fixed in V1.1; use V1.2 on V1.x. After editing the file over USB, eject, exit USB mode and power-cycle. |
| Firmware does not start after programming | Remove the BOOT0 shunt and reset (SW4 on V2.x), or power-cycle where no reset button is fitted. Check the target supply and matching firmware. A blank OLED alone does not prove that the MCU failed to start. |
| ST-Link cannot connect | Run `make probe`; verify J1 pin numbers, SWDIO, SWCLK, common ground and powered target. J1 pin 1 is 3.3 V. On Linux check container USB access; on macOS or with a remote bridge check `build/stlink/bridge.log` and the selected `PROGRAM_HOST`. |

## Testing and verification

### Host-side firmware polarity check

The existing [polarity check](scripts/check_punch.py) extracts the reader and punch data functions from the sketch and checks every byte under both HIGH and LOW settings:

```sh
python3 scripts/check_punch.py
```

It requires Python 3 and a C++11 compiler; `CXX` can select another compiler. It verifies the data-function logic with simulated GPIO. It does not test the physical interface, handshake timing, SD card or USB connection.

### HP punch test at select code 13

The owner-supplied [HP punch test tape](hp21xx-punch-test.abs) is an absolute binary paper tape image. It loads **12 words at octal `02000`**, starts at `02000`, and sends all **256 byte values from octal `000` through `377`** to the punch interface at **select code `13` (octal)**. It waits for the completion flag after each byte, clears the interface control when finished and halts with A = `000400` and P = `02013`.

The tape's record checksum (`105010` octal) and instructions have been checked. Running the extracted record in the local HP simulator produced exactly `00 01 02 … FD FE FF` in hexadecimal. This is a simulator verification of the supplied test program, not a physical emulator test result.

1. Copy `hp21xx-punch-test.abs` into `/tapes/`. Use a punch card configured at select code **13**, and confirm voltage, data sense and command/flag polarity. The reader can have a different select code; use its actual code in the HP loader.
2. Select **Punch → + New punch file** and note the generated name. Then select the test tape as the reader file.
3. Load the tape using the HP absolute binary loader procedure for your computer and reader interface. Once loaded, start the program at **02000 octal**. It uses locations `02000`–`02013`; make sure that memory can be used for the test.
4. After the program halts, [close the punch file](#closing-punch-files), enter USB mass storage mode and copy the output to the modern computer.
5. Check that the output is **exactly 256 bytes** with each value in ascending order. For example, after replacing `PUNCH000.BIN` with your copied filename:

```sh
python3 -c 'from pathlib import Path; data = Path("PUNCH000.BIN").read_bytes(); assert data == bytes(range(256)); print("PASS: 256 bytes, 000 through 377 octal")'
```

The resulting punch file contains the raw 256-byte pattern, without absolute binary records, leaders or trailers. To read it back, use an HP program that reads and checks raw bytes; do not pass it to the absolute binary loader as if it were a loadable program.

The test tape and [sample configuration](ptape.cfg) are currently **untracked owner-supplied files in this checkout**. The links work locally; the files need to be included by the owner when publishing this documentation. The sample selects 12 V signalling and a particular handshake configuration; it is not a universal test configuration.

### Practical hardware checks

Use firmware matching the PCB revision and a known-good cable. Keep the HP stopped while selecting files, and use USB mode only after stopping HP I/O.

| Check | Procedure and expected result |
| --- | --- |
| Reader operation and rewind | Load a known-good absolute binary tape, then stop the HP, hold Down from the main menu and repeat the load. The reader should restart from byte zero. The supplied punch program can serve as the loadable test tape. |
| Punch operation and all eight data bits | Run the select-code-13 test into a new file and compare all 256 bytes as above. The sequence exercises every data-bit combination. |
| Signal polarity | Match the configured card's logic sense and handshake jumpers, then repeat the byte comparison. Test another sense only with an HP card configured for it, stopping I/O before changes. A complemented pattern points to a data-polarity mismatch. |
| Automatic file creation | Create two new punch files and confirm that unused sequence numbers are chosen and both files remain present. |
| Appending | After saving the first 256-byte capture, exit USB mode to reopen the same punch file, run the program again and close it. The file should now contain 512 bytes: two identical 256-byte sequences. |
| File integrity and reader data | Compare the saved bytes on the modern computer. Then select the closed punch output as a reader file and read it with an HP byte-checking routine. A documented companion reader test would make this check easier. |
| Configuration persistence | Change a setting with the HP disconnected, select EXIT, power-cycle and confirm that the setting and selected filenames return. The reader should reopen at byte zero. Restore the correct interface settings before reconnecting. |
| USB mass storage | Copy a known file onto the card through USB, safely eject and exit, then check it appears in the menu. Re-enter USB mode and compare the copied file's bytes or checksum with the original. |

### Useful future verification

Record physical reader/punch results for each hardware revision and HP interface configuration, including all-byte tests, flag/command waveforms and EOF behavior. Add a companion HP raw-byte reader test and publish the existing punch tape with its assembly source and select-code instructions.

Useful measurements would include reader throughput, punch throughput, USB transfer speed and current consumption. Record the firmware, interface voltage, card type, partition size and test conditions with each result; no measured performance figures are established here.

## HP reference documentation

### HP interface manuals

Check the manual for the exact interface variant and board revision before wiring or changing card jumpers.

- [HP 12566B Microcircuit Interface Kit operating and service manual](https://bitsavers.org/pdf/hp/21xx/interfaces/12566.pdf).
- [HP 12597A-002 Tape Reader Interface Kit operating and service manual](https://www.bitsavers.org/pdf/hp/21xx/interfaces/12597A-002.pdf).
- [HP 12597A-005 Tape Punch Interface Kit operating and service manual](https://www.bitsavers.org/pdf/hp/21xx/interfaces/12597A-005.pdf).

### Additional HP reference material

- [HP 1000 Computers Hardware Data, August 1978 — 12566 electrical specifications](https://www.bitsavers.org/pdf/hp/1000/5953-0894_HP_1000_Computers_Hardware_Data_Aug78.pdf#page=81).
- [HP General Purpose Register Diagnostic Reference Manual, April 1982](https://bitsavers.trailing-edge.com/pdf/hp/1000/Diagnostics/24391-90001_Apr-1982.pdf) — distinguishes ground-true and positive-true 12566B/C variants and positive/negative 12597A variants. Its diagnostic procedures and test connectors are for the HP interface cards; they are not a substitute for checking the complete emulator.

Local project references: [firmware source](src/hp21xx_papertape_emulator/hp21xx_papertape_emulator.ino), [KiCad design](kicad/hp21xx_papertape_emulator), [build/programming scripts](scripts/README.md) and [enclosure CAD documentation](box/cad/README.md).

## Project background and acknowledgements

The project grew out of a [PIC-based reader for the HP 12566 microcircuit interface](https://newton.freehostia.com/hp/). I wanted to load programs without keeping a PC next to the HP and to save the output of programs running on the machine. The SD card reader and punch grew from that idea.

This video shows the emulator loading a chess program into my HP 2100S:

<a href="https://www.youtube.com/shorts/xUi1qgBoRDE"><img src="Running%20Chess%20on%20HP%202100S.png" alt="Watch the earlier emulator loading chess on the HP 2100S" width="300"></a>

*Chess demonstration using the earlier microSD emulator.*

I was thinking about making an enclosure for this little thing, but my FreeCAD skills weren't very good. Later I started to use Codex quite a bit and found that it was actually able to do it. Half an hour with Codex and there were a couple of STL files for an enclosure! A friend test-printed them for me and they were a good fit.

Earlier firmware used [Roger Clark's Maple-based STM32 Arduino core](https://github.com/rogerclarkmelbourne/arduino_stm32) and [VictorPV's SdFat adaptation](https://github.com/victorpv/SdFat), which provided long filename support. The current build uses the official STM32 Arduino core, U8g2, SdFat, Adafruit TinyUSB and the separate TinyUSB STM32 port listed in [build dependencies](#build-environment-and-dependencies). Thanks to those projects and to my friend who test-printed the first enclosure.

## License

This repository includes the [Apache License, Version 2.0](LICENSE). See that file for the license terms. The external libraries used to build the firmware retain their own licenses.
