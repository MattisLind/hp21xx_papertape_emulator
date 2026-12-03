#!/usr/bin/env python3
"""Check PAPER_LOW for missing/unreadable media and preserve tape handshakes."""

import os
from pathlib import Path
import re
import shlex
import subprocess
import tempfile

from check_punch import SKETCH, sketch_function


HARNESS = r"""
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <initializer_list>
constexpr int HIGH=1, LOW=0;
constexpr uint8_t PIN_SD_DETECT=0, PIN_OUT_OF_TAPE=1, PIN_USB_PULLUP=2;
constexpr uint8_t PIN_READER_CMD=3, PIN_PUNCH_CMD=4, PIN_BUS_DIR=5;
constexpr uint8_t PIN_READER_ACK=6, PIN_PUNCH_ACK=7;
static int gpio[8];
static int digitalRead(uint8_t pin) { return gpio[pin]; }
static void digitalWrite(uint8_t pin, int value) { gpio[pin]=value; }
static void delay(unsigned long) {}
#define DBG_PRINT(...)
#define DBG_PRINTLN(...)

static struct {
  struct Settings {
    bool commandActiveHigh=false, ackPulseActiveHigh=false, dataActiveHigh=false;
  } reader, punch;
} config;
static bool sdPresent=false, sdMounted=false, emulatorEnabled=false, usbMscEnabled=false;
static uint32_t usbMscSectorCount=0;
enum UiMode { UI_MAIN, UI_USB_MSC };
static UiMode uiMode=UI_MAIN;
static struct {
  uint8_t error=0;
  unsigned statusQueries=0;
  uint8_t sdErrorCode() { ++statusQueries; return error; }
} SD;
static struct {
  bool ready=false;
  void setUnitReady(bool value) { ready=value; }
} usb_msc;
static struct File {
  bool opened=false, failWrite=false;
  int nextByte=-1;
  explicit operator bool() const { return opened; }
  int read() const { return nextByte; }
  size_t write(uint8_t) const { return failWrite ? 0 : 1; }
} readerFile, punchFile;

static bool mountSucceeds=true, assertOutBeforeClose=false, loadedPolarity=false;
static unsigned mounts=0, loads=0, closes=0, readerAcks=0, punchAcks=0;
static uint8_t readerByte=0;
static void assertSignal(bool outOfPaper) {
  assert(gpio[PIN_OUT_OF_TAPE]==(outOfPaper==config.punch.dataActiveHigh ? LOW : HIGH));
}
static bool beginSdFilesystem() {
  assert(!usbMscEnabled);
  ++mounts;
  SD.error=mountSucceeds ? 0 : 7;
  return mountSucceeds;
}
static void loadConfig() { ++loads; config.punch.dataActiveHigh=loadedPolarity; }
static void scanFiles() {}
static void openSelectedFiles() {
  readerFile.opened=punchFile.opened=sdMounted;
}
static void closeTapeFiles() {
  if (assertOutBeforeClose) assertSignal(true);
  ++closes;
  readerFile.opened=punchFile.opened=false;
}
static void redrawUi() {}
static void serviceButtons() {}
static void serviceActivityLed() {}
static void setDataBusInput() {}
static void setDataBusOutput() {}
static void blinkActivity() {}
static uint8_t readDataBus(bool) { return 0x5a; }
static void writeDataBus(uint8_t byte, bool) { readerByte=byte; }
static void pulseAck(uint8_t pin, bool) {
  if (pin==PIN_READER_ACK) ++readerAcks;
  else { assert(pin==PIN_PUNCH_ACK); ++punchAcks; }
}

// SKETCH_FUNCTIONS

static void reset() {
  for (int &value : gpio) value=LOW;
  gpio[PIN_SD_DETECT]=HIGH;
  gpio[PIN_OUT_OF_TAPE]=-1;
  config={};
  readerFile={}; punchFile={}; SD={};
  sdPresent=sdMounted=emulatorEnabled=usbMscEnabled=false;
  mountSucceeds=true;
  assertOutBeforeClose=loadedPolarity=false;
  mounts=loads=closes=readerAcks=punchAcks=0;
  usbMscSectorCount=0;
  uiMode=UI_MAIN;
  usb_msc.ready=false;
}

static void checkStatusAndPolarity() {
  for (bool polarity : {false,true}) {
    for (bool present : {false,true}) {
      for (bool mounted : {false,true}) {
        for (uint8_t error : {0,7}) {
          reset();
          config.punch.dataActiveHigh=polarity;
          sdPresent=present; sdMounted=mounted; SD.error=error;
          updateOutOfTapeSignal();
          assertSignal(!present || !mounted || error!=0);
          // Status queries must not run against an absent/unmounted card.
          assert(SD.statusQueries==(present && mounted ? 1U : 0U));
        }
      }
    }
  }
}

static void checkInsertionAndRemoval() {
  reset();
  loop();
  assertSignal(true);
  assert(mounts==0);
  gpio[PIN_SD_DETECT]=LOW;
  mountSucceeds=false;
  for (int i=0; i<3; ++i) loop();
  assert(sdPresent && !sdMounted && !emulatorEnabled);
  assertSignal(true);
  assert(mounts==1 && loads==0);

  gpio[PIN_SD_DETECT]=HIGH;
  assertOutBeforeClose=true;
  loop();
  assert(!sdPresent && !sdMounted && closes==1);
  gpio[PIN_SD_DETECT]=LOW;
  mountSucceeds=loadedPolarity=true;
  loop();
  assert(sdPresent && sdMounted && emulatorEnabled);
  assertSignal(false);
  assert(mounts==2 && loads==1 && config.punch.dataActiveHigh);

  SD.error=7;
  loop();
  assertSignal(true);
  gpio[PIN_SD_DETECT]=HIGH;
  loop();
  assertSignal(true);
  assert(!readerFile && !punchFile && !emulatorEnabled);
  gpio[PIN_SD_DETECT]=LOW;
  loop();
  assertSignal(false);
  assert(SD.error==0 && mounts==3);
}

static void checkUsbRemount() {
  for (bool readable : {false,true}) {
    reset();
    sdPresent=sdMounted=usbMscEnabled=true;
    gpio[PIN_SD_DETECT]=LOW;
    uiMode=UI_USB_MSC; usb_msc.ready=true;
    mountSucceeds=readable;
    // Monitoring USB media status must only inspect the stored error code.
    loop();
    assert(mounts==0 && usbMscEnabled);
    usbMscStop();
    assert(!usbMscEnabled && !usb_msc.ready && uiMode==UI_MAIN);
    assert(sdMounted==readable && emulatorEnabled==readable);
    assertSignal(!readable);
    loop();
    assert(sdMounted==readable && mounts==1);
    assertSignal(!readable);
  }
  reset();
  sdPresent=sdMounted=usbMscEnabled=true;
  uiMode=UI_USB_MSC; usb_msc.ready=true;
  gpio[PIN_SD_DETECT]=HIGH;
  assertOutBeforeClose=true;
  loop();
  assert(!sdPresent && !sdMounted && !usbMscEnabled && mounts==0);
  assertSignal(true);
}

static void checkTapeBehavior() {
  reset();
  sdPresent=sdMounted=emulatorEnabled=true;
  gpio[PIN_SD_DETECT]=LOW;
  readerFile.opened=true; readerFile.nextByte=-1;
  gpio[PIN_READER_CMD]=HIGH;
  for (int i=0; i<3; ++i) {
    readerByte=0;
    loop();
    assert(readerByte==0xff);
    assertSignal(false); // EOF is not missing paper.
  }
  assert(readerAcks==3);
  gpio[PIN_READER_CMD]=LOW;
  gpio[PIN_PUNCH_CMD]=HIGH;
  punchFile.opened=true; punchFile.failWrite=true;
  loop();
  assert(punchAcks==1);
  assertSignal(false); // A rejected file write alone does not assert PAPER_LOW.
  SD.error=7;
  loop();
  assert(punchAcks==2); // Low-level card errors do not change acknowledgement logic.
  assertSignal(true);
}

int main() {
  checkStatusAndPolarity();
  checkInsertionAndRemoval();
  checkUsbRemount();
  checkTapeBehavior();
  std::puts("PAPER_LOW polarity, media lifecycle, SD faults, punch ACK and reader EOF checks passed.");
}
"""


def check(source):
    names = (
        "writeConfiguredLevel", "updateOutOfTapeSignal", "checkSdPresent",
        "usbMscStop", "isActive", "serviceReader", "servicePunch", "serviceTapeEmulator",
    )
    functions = "\n".join(sketch_function(source, name) for name in names)
    loop = re.search(r"^void loop\(void\) \{\n.*?^\}", source, re.MULTILINE | re.DOTALL)
    if loop is None:
        raise RuntimeError("Cannot find sketch loop")
    with tempfile.TemporaryDirectory(prefix="hp21xx-media-") as temporary:
        directory = Path(temporary)
        cpp = directory / "check.cpp"
        binary = directory / "check"
        cpp.write_text(HARNESS.replace("// SKETCH_FUNCTIONS", functions + "\n" + loop.group()))
        compiler = shlex.split(os.environ.get("CXX", "c++"))
        subprocess.run([
            *compiler, "-std=c++11", "-Wall", "-Wextra", "-Werror",
            str(cpp), "-o", str(binary),
        ], check=True)
        subprocess.run([str(binary)], check=True)


if __name__ == "__main__":
    check(SKETCH.read_text())
