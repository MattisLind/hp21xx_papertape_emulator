#!/usr/bin/env python3
"""Check USB-mode button isolation and both firmware variants on the host."""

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
#include <cstring>
#include <initializer_list>
constexpr int HIGH=1, LOW=0;
constexpr uint8_t PIN_BTN_UP=0, PIN_BTN_DOWN=1, PIN_BTN_SELECT=2;
constexpr uint8_t PIN_ACTIVITY_LED=3;
static int gpio[]={HIGH,HIGH,HIGH,HIGH};
static unsigned long nowMs=100, activityLedOffAtMs=0;
static unsigned long millis() { return nowMs; }
static int digitalRead(uint8_t pin) { return gpio[pin]; }
static void digitalWrite(uint8_t pin, int value) { gpio[pin]=value; }
static void delay(unsigned long ms) { nowMs+=ms; }

// SKETCH_DECLARATIONS

static UiMode uiMode=UI_MAIN;
static Section activeSection=SECTION_READER;
static uint8_t mainCursor=0, fileCursor=0, configCursor=0;
static bool usbMscEnabled=false;
enum Action { START=1, STOP=2, REWIND=4, CONFIG=8, FILES=16, LEVEL=32 };
static unsigned actions=0, actionCount=0;
static void record(Action action) { actions|=action; ++actionCount; }
static bool usbMscStart() {
  record(START); usbMscEnabled=true; uiMode=UI_USB_MSC; return true;
}
static void usbMscStop() {
  record(STOP); usbMscEnabled=false; uiMode=UI_MAIN;
}
static bool reopenReaderFromBeginning() { record(REWIND); return true; }
static void toggleConfigItem(uint8_t) { record(CONFIG); }
static bool createNewPunchFile() { record(FILES); return true; }
static void selectFile(const char *) { record(FILES); }
static uint8_t selectedFileCount() { return 1; }
static const char *fileNameAt(uint8_t) { return "test.bin"; }
static void applyLevelSelect() { record(LEVEL); }
static void redrawUi() {}
static void showMessage(const char *) {}

// SKETCH_FUNCTIONS

static void reset(bool usb, UiMode mode=UI_USB_MSC) {
  usbMscEnabled=usb;
  uiMode=mode;
  activeSection=SECTION_READER;
  mainCursor=fileCursor=configCursor=0;
  actions=actionCount=0;
  for (uint8_t pin=0; pin<3; ++pin) {
    gpio[pin]=HIGH;
    buttons[pin]={pin,false,false,0,0,false};
  }
}

static void setPressed(uint8_t pin, bool pressed) {
  gpio[pin]=pressed ? LOW : HIGH;
  serviceButtons();
  nowMs+=DEBOUNCE_MS;
  serviceButtons();
}

static void checkUsbEvents() {
  // Storage ownership must protect every UI state, including stale menu states.
  for (UiMode mode : {UI_USB_MSC,UI_MAIN,UI_SECTION_FILES,UI_CONFIG}) {
    for (uint8_t pin=0; pin<3; ++pin) {
      for (unsigned event=0; event<3; ++event) {
        reset(true,mode);
        mainCursor=fileCursor=configCursor=1;
        handleUiEvent(pin,event==1,event==2);
        bool exits=(pin==PIN_BTN_SELECT && event==1);
        assert(actions==(exits ? unsigned(STOP) : 0U));
        assert(actionCount==(exits ? 1U : 0U));
        assert(usbMscEnabled==!exits);
        assert(uiMode==(exits ? UI_MAIN : mode));
        assert(mainCursor==1 && fileCursor==1 && configCursor==1);
      }
    }
  }
}

static void checkPhysicalPresses() {
  for (uint8_t pin=0; pin<3; ++pin) {
    reset(true);
    setPressed(pin,true);
    nowMs+=LONG_PRESS_MS;
    serviceButtons();
    nowMs+=LONG_PRESS_MS;
    serviceButtons();
    setPressed(pin,false);
    assert(actions==0 && actionCount==0);
    assert(usbMscEnabled && uiMode==UI_USB_MSC);

    // Releasing an ignored long press must not emit a short press. A new
    // short SELECT press must still exit normally afterwards.
    setPressed(PIN_BTN_SELECT,true);
    nowMs+=100;
    serviceButtons();
    setPressed(PIN_BTN_SELECT,false);
    assert(actions==STOP && actionCount==1);
    assert(!usbMscEnabled && uiMode==UI_MAIN);
  }
  for (uint8_t pin=0; pin<3; ++pin) {
    reset(true);
    setPressed(pin,true);
    nowMs+=100;
    serviceButtons();
    setPressed(pin,false);
    assert(actions==(pin==PIN_BTN_SELECT ? unsigned(STOP) : 0U));
    assert(usbMscEnabled==(pin!=PIN_BTN_SELECT));
  }
}

static void checkNormalShortcuts() {
  reset(false,UI_MAIN);
  handleUiEvent(PIN_BTN_SELECT,false,true);
  assert(uiMode==UI_CONFIG && !usbMscEnabled && actions==0);
  reset(false,UI_MAIN);
  handleUiEvent(PIN_BTN_DOWN,false,true);
  assert(uiMode==UI_MAIN && !usbMscEnabled && actions==REWIND);
  reset(false,UI_MAIN);
  handleUiEvent(PIN_BTN_UP,false,true);
  assert(uiMode==UI_USB_MSC && usbMscEnabled && actions==START);
  handleUiEvent(PIN_BTN_SELECT,true,false);
  assert(uiMode==UI_MAIN && !usbMscEnabled && actions==(START|STOP));
  reset(false,UI_MAIN);
  handleUiEvent(PIN_BTN_SELECT,true,false);
  assert(uiMode==UI_SECTION_FILES && actions==0);
}

static void checkFirmwareVariant() {
  assert(std::strcmp(FIRMWARE_VERSION,BOARD_REV==1 ? "V1.3" : "V2.2")==0);
  assert(ACTIVITY_LED_ON==(BOARD_REV==1 ? HIGH : LOW));
  assert(ACTIVITY_LED_OFF==(BOARD_REV==1 ? LOW : HIGH));
  blinkActivity();
  assert(gpio[PIN_ACTIVITY_LED]==ACTIVITY_LED_ON);
  serviceActivityLed();
  assert(gpio[PIN_ACTIVITY_LED]==ACTIVITY_LED_ON);
  ++nowMs;
  serviceActivityLed();
  assert(gpio[PIN_ACTIVITY_LED]==ACTIVITY_LED_OFF && activityLedOffAtMs==0);
}

int main() {
  checkUsbEvents();
  checkPhysicalPresses();
  checkNormalShortcuts();
  checkFirmwareVariant();
  std::printf("%s: USB button isolation, press/release, shortcuts and LED checks passed.\n",
              FIRMWARE_VERSION);
}
"""


def check(source):
    declarations = "\n".join([
        source[source.index("#ifndef BOARD_REV"):source.index("#define DEBUG")],
        "\n".join(re.findall(
            r"^enum (?:UiMode|Section) \{.*?^\};", source, re.MULTILINE | re.DOTALL)),
        source[source.index("struct ButtonState {"):source.index("// Low-level helpers")]
    ])
    functions = "\n".join(sketch_function(source, name) for name in (
        "blinkActivity", "serviceActivityLed", "pollButtonEvent",
        "handleUiEvent", "serviceButtons",
    ))
    harness = HARNESS.replace("// SKETCH_DECLARATIONS", declarations).replace(
        "// SKETCH_FUNCTIONS", functions)
    compiler = shlex.split(os.environ.get("CXX", "c++"))
    with tempfile.TemporaryDirectory(prefix="hp21xx-buttons-") as temporary:
        directory = Path(temporary)
        cpp = directory / "check.cpp"
        cpp.write_text(harness)
        for revision in (1, 2):
            binary = directory / f"check-v{revision}"
            subprocess.run([
                *compiler, "-std=c++11", "-Wall", "-Wextra", "-Werror",
                f"-DBOARD_REV={revision}", str(cpp), "-o", str(binary),
            ], check=True)
            subprocess.run([str(binary)], check=True)


if __name__ == "__main__":
    check(SKETCH.read_text())
