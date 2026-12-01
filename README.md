# HP 21XX Paper Tape Emulator

![Assembled V2 emulator in its enclosure](V2InABox.JPG)

This standalone paper tape reader and punch connects an HP 21xx computer to files on an SD card. Select a tape image on the OLED display to load a program into the HP, or select a punch file to capture the HP’s output. Three buttons control the emulator. To copy tape images to or from a modern computer, connect it over USB-C and select USB mass storage mode.

The project grew out of a PIC-based reader for the HP 12566 microcircuit interface. I wanted to load programs without keeping a PC next to the HP and to save the output of programs running on the machine. The emulator supports the 5 V HP 12566 interface and the +12 V HP 12597 reader and punch interfaces. [Original project](https://newton.freehostia.com/hp/)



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

The current firmware supports up to 32 files in the tape directory, with filenames of up to 63 bytes. Subdirectories are not supported by the file selection menu.

The `ptape.cfg` file contains the interface configuration and the selected reader and punch filenames. There is no need to manually create or copy this file to a newly formatted SD card. The emulator starts with default settings and automatically creates or updates the configuration file whenever settings are saved.

### Operating the emulator

The emulator is operated using three buttons, arranged vertically in the following order from top to bottom:

- **Up** – Top button
- **Down** – Middle button
- **Select** – Bottom button

The green LED indicates power, while the red LED indicates activity.

The main menu displays the currently selected files for the paper tape reader and punch.

Use the Up and Down buttons to navigate through the menus and browse available files. Press Select to confirm a selection.

Each button has two functions, depending on whether it is pressed briefly or held for approximately two seconds.

### Button functions

The following functions are available from the main menu:

| Button | Position | Short press | Long press (2 seconds) |
| --- | --- | --- | --- |
| Up | Top | Move selection up | Enter USB mass storage mode |
| Down | Middle | Move selection down | Rewind the selected reader tape |
| Select | Bottom | Confirm selection | Enter the configuration menu |

### Selecting and reading paper tape files

Paper tape images to be read by the HP computer must be placed in the `/tapes/` directory on the SD card.

To select a reader file:

1. Select **Reader** in the main menu using the Up and Down buttons.
2. Press Select to open the reader file selection menu.
3. Use the Up and Down buttons to browse the available files.
4. Press Select to open the desired file and return to the main menu.

The selected file is opened and positioned at the beginning, ready to be read by the HP computer. Reading takes place automatically in response to requests from the HP paper tape reader interface.

The current reader filename is displayed in the main menu. The selected filename is also saved in the configuration file and remembered across power cycles.

To read the same paper tape again, press and hold the Down button for approximately two seconds while in the main menu. This rewinds the reader file to the beginning without having to select it again.

Previously punched files can also be selected as reader files, allowing punched data to be read back directly by the HP computer.

### Creating and using punch files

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

The emulator uses the first available sequence number between 000 and 999, ensuring that existing files are not overwritten.

Alternatively, an existing file can be selected from the punch file menu. Any new data punched by the HP computer is then appended to the end of the existing file.

The selected punch filename is saved in the configuration file and remembered across power cycles.

Punch files can also be selected by the paper tape reader, making it possible to read back previously punched tapes without transferring or renaming any files.

### Closing punch files

For performance reasons, the emulator keeps the active punch file open and buffers data before writing it to the SD card.

When another punch file is selected or a new punch file is created, the previously active punch file is automatically flushed and closed. Entering USB mass storage mode also flushes and closes the active punch file.

**IMPORTANT:** If the emulator is powered off while a punch file is still open, some or all of the punched data may be lost, and the file may be incomplete or corrupted.

Before powering off the emulator after punching a tape, always do one of the following:

- Select another existing punch file.
- Create a new punch file.
- Enter USB mass storage mode.

This ensures that all buffered data is written to the SD card and that the previous punch file is properly closed.

To retrieve punched data on a modern computer, enter USB mass storage mode and copy the desired files from the `/tapes/` directory.

### Configuration

Press and hold Select to enter the configuration menu. The data polarity and handshake signal polarity can be configured independently for the reader and punch.

Make sure that these settings match the configuration of the HP interface cards.

The interface voltage can be set to either 5 V for the HP 12566 interface or +12 V for the HP 12597 interface. This voltage setting applies to both the reader and punch.

The configuration is automatically saved to the SD card and restored the next time the emulator is powered on.

### Rewinding a paper tape

Press and hold Down to rewind the currently selected reader file. This resets the file position to the beginning of the file, allowing the HP computer to read the same paper tape again without having to reselect it.

### USB mass storage mode

The contents of the SD card can be accessed directly from a modern computer without removing the card from the emulator.

1. Connect the emulator to the computer using a USB data cable.
2. Press and hold Up to enter USB mass storage mode.
3. The SD card appears as a removable USB storage device.
4. Copy paper tape images to or from the `tapes` directory.
5. Safely eject or unmount the USB storage device on the computer.
6. Press Select on the emulator to exit USB mass storage mode and resume normal operation.

Paper tape emulation is suspended while USB mass storage mode is active.

USB transfer speeds are limited by the STM32F103 and the SD card interface. Using a small partition, as recommended above, helps reduce the time required by the host computer to access the filesystem.

## Building

### V2.1 hardware and OLED polarity

**V2.1 uses the same firmware, full-size SD card and enclosure as V2.0.** The change is a pair of solder jumpers for the OLED power pins. The two displays below use the same four-pin connector, but one has GND on pin 1 and VCC on pin 2, while the other reverses them. Pins 3 and 4 carry SCL and SDA on both. Some displays have polarity jumpers on the back. V2.1 makes it easier to select the polarity on the emulator board before fitting the display.

![Two OLED modules with VCC and GND in opposite positions on the header](DisplayProblem.JPG)

With power disconnected, read the **GND** and **VCC** markings on your display. On the component side of the emulator board, locate **JP3** (display pin 1) and **JP2** (display pin 2). On each jumper, solder the centre pad to **one** outer pad. Set both jumpers to the same side using the table below. Left and right assume you are looking at the component side with OLED header pins 1 through 4 running left to right.

| Display pin 1 | Display pin 2 | Solder bridge on both JP3 and JP2 |
| --- | --- | --- |
| GND | VCC (+3.3 V) | Centre to left (pads 1–2) |
| VCC (+3.3 V) | GND | Centre to right (pads 2–3) |

Earlier V1.x boards use microSD cards and the earlier enclosure. The complete V1.1 revision, including the PCB, enclosure and firmware, is available at the [V1.1 Git tag](https://github.com/MattisLind/hp21xx_papertape_emulator/tree/V1.1).

### BOM

For all the surface mount components the BOM is among the production files in the kicad folder. Other than that the following hardware is needed to complete the emulator:

* [Screws  M2 5mm.  8 pcs](https://www.aliexpress.com/item/32768907028.html)
* [Nylon hex standoffs for the display are 6mm M2. 4 pcs](https://www.aliexpress.com/item/1005003577479911.html)
* [Nylon washers M2 5mm x 1mm high: 8 pcs.](https://www.aliexpress.com/item/1005008318320472.html)
* [Display is a OLED 128x64 with I2C Using SH1106 chip.](https://www.aliexpress.com/item/1005007451015054.html)
* [Buttons are 6x6 mm 13 mm high tactile buttons](https://www.aliexpress.com/item/1005002487399422.html)
* [Connector is Ampehnol FCI 71922-126LF](https://www.mouser.se/ProductDetail/649-71922-126LF)
* Red 5 mm LED
* Green 5 mm LED
* 4 pin header 2.54 mm for SWD and serial debugging port. 2 pcs.

#### Connecting it to the HP machine 

The connector for the HP computer is a 48 pin 0.156 inch (3.96 mm) connector. EDAC and Sullins manufacture these.

I used a 26 pin ribbon connector in the emulator end and splitted that one in two 13 conductor halves going to one each 48 pin connector.

#### Mods to supply 5V to the emulator

A good idea is to modify the 12566 and 12597 boards to supply 5V to the emulator. There are schottky diodes on the supply line internally on the emulator to avoid backpowering things so it should be safe to connect the punch and reader to different computers and also safe to have a PC connected to the USB simultaneously.

I modifed my 12566 boards to supply 5V on pin 20 since it is unused also on the 12597 boards this pin is unused.

#### Reader
|Pin on 26 pin connector | Designator on the 26 pin connector | Pin on 48 pin connector for the 12566 board |HP designator on 12566 board | Pin on the 48 pin connector for the 12597 board | HP designator on 12597 board |
|----|-----|-----|----|----|----|
| 14 | NC  | NA  | NA |    |    |
| 15 | INCR | 22 |  DEVICE COMMAND  | AA  | Read |
| 16 | OUTFR | 23 | DEVICE FLAG | 23 | Feed Hole |
| 17 | OUT7 | 8  | Bit 7 | 8 | Bit 7 | 
| 18 | OUT6 | 7  | Bit 6 | 7 | Bit 6 |
| 19 | OUT5 | 6  | Bit 5 | 6 | Bit 5 | 
| 20 | OUT4 | 5  | Bit 4 | 5 | Bit 4 |
| 21 | OUT3 | 4  | Bit 3 | 4 | Bit 3 |
| 22 | OUT2 | 3  | Bit 2 | 3 | Bit 2 |
| 23 | OUT1 | 2  | Bit 1 | 2 | Bit 1 |
| 24 | OUT0 | 1  | Bit 0 | 1 | Bit 0 |
| 25 | GND  | 24 | Ground | 24 | Ground |
| 26 | +5V  | 20 | | 20 |  |

#### Punch

Please note that the table below has been updated since I found errors in the table. If you built this cable already, please doublecheck the cable!

|Pin on 26 pin connector | Designator on the 26 pin connector | Pin on 48 pin connector for the 12566 board | HP designator on 12566 board |Pin on the 48 pin connector for the 12597 board | HP designator on 12597 board| 
|----|-----|-----|----|----|----|
| 1  | +5V | 20  | | 20 |  |
| 2  | GND | 24  | GROUND | 24 | Ground |
| 3  | IN0  | A  | BIT 0 | A  | Bit 0 |
| 4  | IN1  | B  | BIT 1 | B  | Bit 1 |
| 5  | IN2  | C  | BIT 2 | C  | Bit 2|
| 6  | IN3  | D  | BIT 3 | D  | Bit 3 |
| 7  | IN4  | E  | BIT 4 | E  | Bit 4 |
| 8  | IN5  | F  | BIT 5 | F | Bit 5 |
| 9 | IN6  | H  | BIT 6 | H  | Bit 6 |
| 10 | IN7 | J | BIT 7 | J | Bit 7 |
| 11  | OUTFP| 23 | DEVICE FLAG | 23 | Flag |
| 12  | INCP | 22  | DEVICE COMMAND   | AA | Punch |
| 13 | PAPER_LOW | 6 | BIT 5 | 6 | Low Tape|


### Firmware

The firmware is built using the Arduino framework. <strike>I have been using the Maple based core adapted by Roger Clark: [Arduino_STM32](https://github.com/rogerclarkmelbourne/arduino_stm32). Follow the instructins and install this in your Arduino Environment.
In addition to that I have replaced the standard SDfat V2 library with a SDfat library that works with this core, [SDFat library by VictorPV](https://github.com/victorpv/SdFat), but still support long file names.

Then it is important to select this core under tools. Also select the correct target, STM32F103C8.</strike>

I now converted into using the standard core for STM32 on Arduino. The TinyUSB library has to be installed. In addition to that I downloaded and installed [TinyUSB-Arduino-STM32](https://github.com/code-fiasco/TinyUSB-Arduino-STM32?utm_source=chatgpt.com) for STM32 support. Please follow instructions in the repo.

![config](./Arduino-config.png)

The picture above indicate the config needed. STM32F103 Bluepill. Please adapt dependning on download method. In the binaries folder there is a new binary that can be used directly.

#### Building and programming with Docker and Make

Install Docker and Make, then run:

```sh
make setup    # Build the tool image and download its pinned dependencies
make          # Build firmware using the container
make release  # Also copy V2.0 into binaries/
make probe    # Identify the connected ST-Link target
make program  # Back up existing flash, program, verify, and reset into firmware
```

Make selects `linux/amd64`, including on Apple Silicon, because STM32 core
2.11.0's STM32Tools package has no Linux ARM64 release. Docker Desktop supplies
the required emulation. The Dockerfile contains Arduino CLI 1.1.1, the STM32 compiler and core, all
firmware libraries, OpenOCD, and GDB. Build outputs (`.bin`, `.hex`, `.elf`) are
in `build/firmware/`. The release binary is
[`binaries/hp21xx_papertape_emulator.ino.v2.0.bin`](binaries/hp21xx_papertape_emulator.ino.v2.0.bin).

On Linux, programming uses `/dev/bus/usb` directly inside the container. On
macOS, [Docker Desktop cannot directly pass USB devices to containers](https://docs.docker.com/desktop/troubleshoot-and-support/faqs/general/).
Make automatically downloads a checksum-verified native OpenOCD USB bridge into
`build/stlink/`, runs the programming client in Docker, and stops the bridge
when finished. No Arduino or programming-tool installation is needed on the
host. The Mac needs its standard `curl`, `tar`, and `shasum` utilities. The bridge
briefly listens on TCP port 3333 while programming. `make bridge` runs it manually;
`make program PROGRAM_HOST=host.docker.internal` uses an already-running bridge.
An ST-Link attached to another machine can be used via `PROGRAM_HOST=hostname`.

Existing 64 KiB flash contents are saved with a timestamp in `build/stlink/`
before programming. GDB verifies the loaded sections before resetting the MCU.

The build uses the screenshot's BluePill F103C8 settings: STM32 core 2.11.0,
smallest (`-Os`) optimization, Newlib Nano, no debug, USB support None, generic
Serial enabled, low/full USB speed, and OpenOCD STLink (SWD). SdFat uses
`SDFAT_FILE_TYPE=1`, FAT12 support, UTF-8 filenames, and its block-device interface.
USB is provided by the separate TinyUSB STM32 port.

Dependencies are U8g2 2.36.19, Adafruit TinyUSB 3.7.7,
[SdFat 2.3.1](https://github.com/greiman/SdFat/tree/cda057318bec196183d4cc92b01bc1dd64bbfb02)
commit `cda057318bec196183d4cc92b01bc1dd64bbfb02`, and
[TinyUSB-Arduino-STM32](https://github.com/code-fiasco/TinyUSB-Arduino-STM32)
commit `d722701738f48234fd9fb6a4110e7885ef2393da`.

Both V2.0 and V2.1 connect D1 to 3.3 V so PC13 sinks its current through
R3 (1 kΩ). Firmware V2.0 uses active-low LED drive: LOW turns the activity LED
on and HIGH turns it off. V1.x boards use an active-high LED circuit and the V1.x firmware. See the [schematic review](kicad/hp21xx_papertape_emulator/schematic-review.md)
for component selections, decoupling placement and the JTAG reset pull-up
analysis. R64/R76 now use 2.2 kΩ pull-downs to hold those MOSFET gates low
during reset.

#### Serial programming V2.0 and V2.1 boards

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

## Software releases

The emulator firmware is maintained in two versions to accommodate the differences between the V1.x and V2.x hardware. Both versions provide the same basic functionality, including paper tape reader and punch emulation, SD card storage, OLED menus and USB mass storage.

### Hardware and firmware compatibility

| Hardware revision | Recommended firmware | SD card type | Activity LED |
| --- | --- | --- | --- |
| V1.0 / V1.1 | V1.2 | microSD | Active high |
| V2.0 | V2.0 | Full-size SD | Active low |
| V2.1 | V2.0 | Full-size SD | Active low |

Note that the hardware and firmware version numbers do not necessarily match. There is no separate V2.1 firmware since the changes introduced with the V2.1 hardware do not require any software modifications.

Precompiled firmware binaries are provided in the `binaries/` directory of the respective branches. The firmware can also be built from source using the Docker and Make build environment described above.

### V2.0 – For V2.x hardware

This is the recommended firmware for both V2.0 and V2.1 hardware.

- Support for the active-low activity LED circuit used on V2.x boards.
- Corrected reader and punch data polarity handling.
- Displays `V2.0` in the menu header.
- Includes the configuration persistence fix introduced in V1.1.
- Reproducible firmware builds using Docker and Make.

The source code is maintained on the [main branch](https://github.com/MattisLind/hp21xx_papertape_emulator/tree/main).

Precompiled firmware: [`hp21xx_papertape_emulator.ino.v2.0.bin`](binaries/hp21xx_papertape_emulator.ino.v2.0.bin).

### V1.2 – For V1.x hardware

This is the recommended firmware for owners of the original V1.x hardware.

- Corrected reader and punch data polarity handling.
- Retains the active-high activity LED drive required by V1.x boards.
- Retains the original display layout and buffered SD card writes.
- Includes all fixes introduced in V1.1.

The source code and precompiled firmware are maintained separately on the [`firmware/v1.2` branch](https://github.com/MattisLind/hp21xx_papertape_emulator/tree/firmware/v1.2).

Users of V1.0 or V1.1 firmware are recommended to upgrade to V1.2.

### V1.1 – Previous release for V1.x hardware

This release introduced the following improvements:

- Added a firmware version indicator to the menu header.
- Fixed a problem where the selected interface voltage was not restored from the configuration file after a power cycle.
- Introduced a reproducible container-based build environment.

The firmware was programmed and verified on the original hardware, including verification that the 12 V interface setting is retained after a power cycle.

The complete V1.1 revision, including firmware, PCB design and enclosure files, is preserved under the [V1.1 Git tag](https://github.com/MattisLind/hp21xx_papertape_emulator/tree/V1.1).

This release is superseded by V1.2.

### Enclosure

I was thinking I should do an enclosure for this little thing, but my skills in FreeCAD wasn't very good. Later I started to use Codex quite a bit and found that it was actually able to do it. Half an hour with Codex and there were a couple of STL-files for an enclosure! A friend test printed them for me and they were a good fit. 

![enclosure](box/cad/Box.JPG)

The latest files in [`box/cad`](box/cad) are the **V2 enclosure**, required for the V2 board with its full-size SD card. See the [enclosure documentation](box/cad/README.md) for details.

## Documentation

Here are some links to relevant HP document for the 12597 and 12566 boards:

* [12566B Micro circuit interface manual](https://bitsavers.org/pdf/hp/21xx/interfaces/12566.pdf)
* [12597A-002 Reader interface manual](https://www.bitsavers.org/pdf/hp/21xx/interfaces/12597A-002.pdf)
* [12597A-005 Punch interface manual](https://www.bitsavers.org/pdf/hp/21xx/interfaces/12597A-005.pdf)


