# CLAUDE.md

Guidance for working in this repository.

## What this is

`brother_pt` is a Python library + CLI that drives Brother PT-series label
printers directly via their raster command protocol over USB, bypassing
Brother's binary drivers for higher print quality (180×180 dpi). Apache 2.0.

## Layout

- `brother_pt/cmd.py` — protocol layer. Status-byte offset enums, media/tape/
  text-color enums, error-flag enums, and functions that each return a raw
  command byte sequence (init, print-information, raster lines, cut, margin,
  TIFF/packbits compression mode, etc.). The byte sequences are the source of
  truth for the wire protocol.
- `brother_pt/raster.py` — image prep. Fits/rotates the image to the tape
  width, selects a raster channel per PIL image mode (`1`/`L`/`RGB`/`RGBA`/`P`),
  packs pixels into the printer's 1-bpp column raster, and bit-compresses.
- `brother_pt/printer.py` — `BrotherPt` class. pyusb device discovery,
  status polling, chunked 0x40-byte USB writes, and the print loop with
  error-flag decoding. `find_printers()` enumerates by USB vendor/product id.
- `brother_pt/__main__.py` — `argparse` CLI with `discover` / `info` / `print`
  subcommands. Entry-point function is `cli()`.
- `brother_pt/__init__.py` — `__version__` (and `VERSION` alias; single source
  of the package version, hatchling reads it for builds) plus the public library
  API (`__all__`): re-exports `BrotherPt`, `find_printers`, and the status enums.

## Tooling — this is a uv project

- `uv sync` — create `.venv` and install deps (+ the package, editable).
- `uv run brother_pt …` — run the CLI (installed as a console script).
- `uv run python -m brother_pt …` — equivalent module form.
- `uv build` — build sdist + wheel into `dist/`.
- Build backend is hatchling; version is dynamic from `brother_pt/__init__.py`.
- Commit `uv.lock`. `.venv/` and `dist/` are gitignored.

## Runtime requirements

- pyusb needs a libusb backend installed on the host (e.g. `brew install
  libusb`) for any real device operation; `import` works without it.
- On Linux the device may be claimed by a kernel driver; `BrotherPt.__initialize`
  calls `detach_kernel_driver`, which typically needs root/udev rules.
- Actual printing/discovery requires a physical printer. Supported product ids
  live in `SupportedPrinterIDs` (cmd.py): E550W, P750W, P710BT (author-verified),
  and E560BT (`0x2203`, verified here — uses the D460BT print path, see below).

## Known gaps / gotchas

- **README CLI docs are stale.** README describes a `click`-style interface
  (positional `IMAGE`, `--threshold`, `--no-cut`, `--version`); the real CLI is
  `argparse`, takes `-f/--file`, and `--threshold`/`--no-cut` are commented out
  in `__main__.py`. Trust the code, not the README, for CLI behavior.
- No tests exist; `raster.py` has `# FIXME: test` markers on `make_fit` and
  `compress_buffer`.
- `cmd.py:print_information` only encodes width in mm; heat-shrink tube support
  is incomplete per the README.
- **Print completion can't hang forever.** The classic `print_data` path bounds
  the post-print status wait with `PRINT_COMPLETION_TIMEOUT_S` (60 s) and raises
  if the printer never reports `PRINTING_COMPLETED`, so a printer that doesn't
  send completion can't hang the CLI. (D460BT models use `__print_data_d460bt`,
  which self-completes and only does a brief best-effort error check.)

## PT-E560BT — SOLVED via the "D460BT magic" sequence

The PT-E560BT (`idProduct=0x2203`) is a newer-generation "P-touch EDGE" model
(PT-E310BT/E510/E560BT, ~2023), NOT part of the 2014 E550W/P750W/P710BT line.
It needs a different print sequence than the classic models. **It now prints,
cuts, and ejects correctly** (verified end-to-end via `brother_pt print`).

The fix came from the **ptouch-print** C reference driver
(https://github.com/dods-/ptouch-print), which flags the E560BT as
`FLAG_P700_INIT | FLAG_USE_INFO_CMD | FLAG_D460BT_MAGIC`. The D460BT-generation
sequence (implemented in `printer.py:__print_data_d460bt`, selected automatically
via `cmd.py:D460BT_MAGIC_IDS`):

    1B 69 61 01                              switch to raster mode
    1B 69 7A 00 00 <w> 00 <lines LE32> 02 00  print info: n1=0x00, n9=0x02
    1B 69 64 01 00 4D 00                       "magic" margin (n3 MUST be 0x4D)
    [47 <len LE16> <16 bytes>] x N             UNCOMPRESSED raster, every line
    1A                                         print + feed (eject)

Key differences from the classic path (and why the earlier attempts failed):

- **`print_information` n9 = 0x02** is the crux — documented in ptouch as "feed
  the last of the label and properly stop printing." This single byte fixes BOTH
  the label parking in the head-to-cutter dead zone AND the panel hanging on
  "Printing…". Our classic `print_information` sends n9=0x00.
- **Magic margin `1B 69 64 01 00 4D 00`** — a 4-parameter `ESC i d` (not the
  2-byte `margin_amount`); n3 must be `0x4D` or the print corrupts.
- **Uncompressed raster** (`47 <len> <16 bytes>` per line); no `4D` compression
  command. `n1` validity flags = 0x00 (not 0x84).
- **No** `status-notify`, `auto-cut` (`1B 69 4D`), or `advanced-mode` commands.
- Completion is NOT reported reliably on the notification channel (the n9=0x02
  magic makes the printer self-complete), so `__print_data_d460bt` does only a
  brief best-effort read to catch an immediate error, then returns — it does not
  wait for `PRINTING_COMPLETED`.

Other D460BT-generation models in ptouch (PT-D410/D460BT/D610BT/E310BT) share
these flags and would likely work if added to `D460BT_MAGIC_IDS`, but only the
E560BT is hardware-verified here.

## History note

Originally packaged with a `distutils`-based `setup.py` (removed — `distutils`
is gone in Python 3.12) and hard-pinned `Pillow==8.4.0` (wouldn't build on
modern Python). Converted to uv/PEP-621; deps were unpinned to floors and a
`console_scripts` entry point was added (previously there was none).
