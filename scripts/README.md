# Build and programming scripts

The scripts below support the project's Docker and Make workflow and host
checks. Track them in Git together with this README, the root Makefile,
Dockerfile, and `.dockerignore`.

| File | Purpose | Used by |
| --- | --- | --- |
| [arduino_setup.py](arduino_setup.py) | Installs STM32 core 2.11.0 and the pinned firmware libraries, including the separate TinyUSB STM32 port. Writes an isolated Arduino CLI configuration and downloads its dependencies. | The Dockerfile, when `make setup` builds the image. |
| [stlink.sh](stlink.sh) | Detects and programs the STM32 through ST-Link. On macOS, downloads a checksum-verified OpenOCD USB bridge into `build/stlink/` and connects the container's debugger to it. On Linux, accesses USB from the container directly. Also supports an existing bridge through `PROGRAM_HOST`. | `make probe`, `make program`, and `make bridge`. |
| [program.gdb](program.gdb) | Connects to OpenOCD, halts and resets the target, saves its existing 64 KiB flash to a timestamped backup, loads the firmware ELF, verifies the loaded sections, and resets the target to run. A verification failure stops the script. | GDB inside the container, launched by `stlink.sh` for `make program`. |
| [check_punch.py](check_punch.py) | Checks the sketch reader and punch data functions for every byte and both polarity settings. Needs Python 3 and a C++11 compiler (`CXX` can override it). | `python3 scripts/check_punch.py` from the repository root. |
| [check_buttons.py](check_buttons.py) | Checks USB MSC button isolation, long-press release, normal shortcuts, and both firmware versions' LED settings using the sketch functions with simulated GPIO/time and storage actions. Reuses the source-extraction helper in `check_punch.py`. Needs Python 3 and a C++11 compiler. | `python3 scripts/check_buttons.py` from the repository root. |
| [check_files.py](check_files.py) | Checks independent reader/punch selection and punch creation, reader position, buffered punch data, appending, failed opens and full reopening using simulated files. Reuses the source-extraction helper in `check_punch.py`. Needs Python 3 and a C++11 compiler. | `python3 scripts/check_files.py` from the repository root. |
| [check_media.py](check_media.py) | Checks `PAPER_LOW` polarity, card insertion/removal, mount failures, USB remounting and reported SD faults, together with punch acknowledgement and reader EOF behavior. Uses sketch functions with simulated GPIO, storage and USB. Needs Python 3 and a C++11 compiler. | `python3 scripts/check_media.py` from the repository root. |

Use the Make targets from the repository root rather than invoking these scripts
directly. See the root [README](../README.md#building-and-programming-with-docker-and-make)
for the build and programming commands.

## Dependency setup details

`arduino_setup.py` takes the Arduino CLI executable path as its argument.
`ARDUINO_ENV_ROOT` selects the dependency directory: the Dockerfile sets it to
`/opt/arduino`; otherwise it defaults to `build/arduino/` in the repository.
It also retains support for building Arduino's prototype generator natively
when run outside Docker on an Apple Silicon Mac. The normal Docker workflow
does not use that fallback.

## Generated files

Do not track `__pycache__/` or `.pyc` files: Python generates these caches, and
the root `.gitignore` already excludes them. Downloaded tools, dependency
archives, build outputs, flash backups, and programming logs belong under
`build/`, which is also ignored. Release binaries deliberately saved in
`binaries/` are separate versioned artifacts.
