#!/usr/bin/env python3
"""Check that reader and punch file selections do not disturb each other."""

import os
from pathlib import Path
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
#include <map>
#include <memory>
#include <string>
constexpr int FILE_READ=0, FILE_WRITE=1;
constexpr size_t MAX_NAME_LEN=64;
static const char *TAPE_DIR="/tapes";
enum Section { SECTION_READER, SECTION_PUNCH };
static Section activeSection=SECTION_READER;
static struct {
  char selectedReader[MAX_NAME_LEN];
  char selectedPunch[MAX_NAME_LEN];
} config;

struct StoredFile {
  std::string bytes;
  unsigned closes=0;
};
struct Handle {
  StoredFile *stored;
  std::string bytes;
  size_t position=0;
  bool writable, open=true;
  Handle(StoredFile *file, bool write)
      : stored(file), bytes(file->bytes), writable(write) {}
};
struct File32 {
  std::shared_ptr<Handle> handle;
  explicit operator bool() const { return handle && handle->open; }
  void close() {
    if (!*this) return;
    if (handle->writable) handle->stored->bytes=handle->bytes;
    ++handle->stored->closes;
    handle->open=false;
  }
  size_t size() const { assert(*this); return handle->bytes.size(); }
  void seek(size_t position) { assert(*this); handle->position=position; }
  int read() {
    assert(*this && !handle->writable);
    return handle->position<size() ? uint8_t(handle->bytes[handle->position++]) : -1;
  }
  void write(char byte) {
    assert(*this && handle->writable && handle->position<=size());
    if (handle->position==size()) handle->bytes+=byte;
    else handle->bytes[handle->position]=byte;
    ++handle->position;
  }
};
static struct {
  std::map<std::string,StoredFile> files;
  std::string failPath;
  bool exists(const char *path) const { return files.count(path)!=0; }
  File32 open(const char *path, int mode) {
    if (failPath==path || (mode==FILE_READ && !exists(path))) return {};
    File32 file;
    file.handle=std::make_shared<Handle>(&files[path],mode==FILE_WRITE);
    return file;
  }
} SD;
static File32 readerFile, punchFile;
static bool sdMounted=true;
static unsigned configSaves=0, scans=0;
static void saveConfig() { ++configSaves; }
static void scanFiles() { ++scans; }

// SKETCH_FUNCTIONS

static void reset() {
  readerFile={};
  punchFile={};
  SD.files.clear();
  SD.failPath.clear();
  SD.files["/tapes/reader.bin"].bytes="ABCDE";
  SD.files["/tapes/other-reader.bin"].bytes="XYZ";
  SD.files["/tapes/punch.bin"].bytes="old";
  SD.files["/tapes/other-punch.bin"].bytes="existing";
  SD.files["/tapes/PUNCH000.BIN"].bytes="keep";
  std::strcpy(config.selectedReader,"reader.bin");
  std::strcpy(config.selectedPunch,"punch.bin");
  sdMounted=true;
  activeSection=SECTION_READER;
  configSaves=scans=0;
  openSelectedFiles();
  assert(readerFile.read()=='A' && readerFile.read()=='B');
  punchFile.write('1'); // Buffered until this particular handle is closed.
}

static void checkPunchSelection() {
  reset();
  auto reader=readerFile.handle;
  activeSection=SECTION_PUNCH;
  selectFile("other-punch.bin");
  assert(readerFile.handle==reader && reader->position==2);
  assert(readerFile.read()=='C');
  assert(SD.files["/tapes/reader.bin"].closes==0);
  assert(SD.files["/tapes/punch.bin"].bytes=="old1");
  assert(punchFile.handle->position==std::strlen("existing"));
  punchFile.write('2');
  punchFile.close();
  assert(SD.files["/tapes/other-punch.bin"].bytes=="existing2");
  assert(std::strcmp(config.selectedReader,"reader.bin")==0 && configSaves==1);
}

static void checkReaderSelection() {
  reset();
  auto punch=punchFile.handle;
  activeSection=SECTION_READER;
  selectFile("other-reader.bin");
  assert(punchFile.handle==punch && punch->open && punch->position==4);
  assert(SD.files["/tapes/punch.bin"].bytes=="old");
  assert(SD.files["/tapes/punch.bin"].closes==0);
  assert(readerFile.handle->position==0 && readerFile.read()=='X');
  punchFile.write('2');
  punchFile.close();
  assert(SD.files["/tapes/punch.bin"].bytes=="old12");
  assert(std::strcmp(config.selectedPunch,"punch.bin")==0 && configSaves==1);
}

static void checkNewPunchFile() {
  reset();
  auto reader=readerFile.handle;
  // Creating output must be independent of which section was highlighted.
  assert(createNewPunchFile());
  assert(readerFile.handle==reader && reader->position==2 && readerFile.read()=='C');
  assert(SD.files["/tapes/reader.bin"].closes==0);
  assert(SD.files["/tapes/punch.bin"].bytes=="old1");
  assert(std::strcmp(config.selectedPunch,"PUNCH001.BIN")==0);
  assert(SD.files["/tapes/PUNCH000.BIN"].bytes=="keep");
  assert(punchFile && punchFile.size()==0 && punchFile.handle->position==0);
  punchFile.write('2');
  punchFile.close();
  assert(SD.files["/tapes/PUNCH001.BIN"].bytes=="2");
  assert(configSaves==1 && scans==1);
}

static void checkReselectionAndReopen() {
  reset();
  auto punch=punchFile.handle;
  selectFile("reader.bin");
  assert(readerFile.handle->position==0 && readerFile.read()=='A');
  assert(punchFile.handle==punch && punch->open);
  auto reader=readerFile.handle;
  activeSection=SECTION_PUNCH;
  selectFile("punch.bin");
  assert(readerFile.handle==reader && readerFile.read()=='B');
  assert(SD.files["/tapes/punch.bin"].bytes=="old1");
  assert(punchFile.handle->position==4);
  punchFile.write('2');
  // Full lifecycle transitions still close and reopen both streams.
  closeTapeFiles();
  assert(!readerFile && !punchFile);
  openSelectedFiles();
  assert(readerFile.handle->position==0 && readerFile.read()=='A');
  assert(SD.files["/tapes/punch.bin"].bytes=="old12");
  assert(punchFile.handle->position==5);
}

static void checkFailures() {
  for (Section section : {SECTION_READER,SECTION_PUNCH}) {
    reset();
    auto other=(section==SECTION_READER ? punchFile : readerFile).handle;
    SD.failPath="/tapes/fail.bin";
    activeSection=section;
    selectFile("fail.bin");
    assert(!(section==SECTION_READER ? readerFile : punchFile));
    assert((section==SECTION_READER ? punchFile : readerFile).handle==other);
    assert(other->open && other->position==(section==SECTION_READER ? 4U : 2U));
  }
  reset();
  auto reader=readerFile.handle, punch=punchFile.handle;
  SD.failPath="/tapes/PUNCH001.BIN";
  assert(!createNewPunchFile());
  assert(readerFile.handle==reader && reader->open && reader->position==2);
  assert(punchFile.handle==punch && punch->open && punch->position==4);
  assert(configSaves==0 && scans==0);
}

int main() {
  checkPunchSelection();
  checkReaderSelection();
  checkNewPunchFile();
  checkReselectionAndReopen();
  checkFailures();
  std::puts("Independent reader/punch selection, creation, buffering and reopen checks passed.");
}
"""


def main():
    source = SKETCH.read_text()
    names = (
        "buildPath", "closeTapeFiles", "openSelectedFile", "openSelectedFiles",
        "createNewPunchFile", "selectFile",
    )
    functions = "\n".join(sketch_function(source, name) for name in names)
    with tempfile.TemporaryDirectory(prefix="hp21xx-files-") as temporary:
        directory = Path(temporary)
        cpp = directory / "check.cpp"
        binary = directory / "check"
        cpp.write_text(HARNESS.replace("// SKETCH_FUNCTIONS", functions))
        compiler = shlex.split(os.environ.get("CXX", "c++"))
        subprocess.run([
            *compiler, "-std=c++11", "-Wall", "-Wextra", "-Werror",
            str(cpp), "-o", str(binary),
        ], check=True)
        subprocess.run([str(binary)], check=True)


if __name__ == "__main__":
    main()
