## brother_pt

Related [blog post](https://reidemeister.com/blog/2022.09.21). This is work in progress...

A Python package to control Brother PT label printers. This library
implements the raster control set those printers and allows to 
configure these printers.

In particular, the following is supported:
 * Raster image files for direct printing on TZe tape, heat-shrink tube is still work in progress
 * You can print image files directly from a Python script 
 * Supported backends
    * pyusb
    * Planned: linux kernel [usblp](https://github.com/torvalds/linux/blob/master/drivers/usb/class/usblp.c) backend
    * Planned: Bluetooth 

The following printers are supported by this package (✓ means verified by the author):
 * PT-P710BT (✓)
 * PT-E550W
 * PT-P750W 
 * PT-E560BT (✓) — newer "P-touch EDGE" model; uses a distinct print sequence
   (selected automatically). Prints, cuts and ejects correctly.

Planned (not officially supported yet)
 * PT-P900
 * PT-P900W
 * PT-P950NW
 * PT-P910BT
 * PT-H500
 * PT-P700
 * PT-E500
 * PT-P300BT

## Background

Although Brother provides support for modern Linux versions for these 
printers, binary drivers are required. As such the supported platforms
are limited to desktop machines.

Further, the companion application does not seem to support direct
raster print (iPrint and Label). In particular the software scales
imported logos and image files with anti-aliasing when scaled, the
printer driver then tries to use dithering to approximate these
smooth edges resulting in poor print qualities of image files printed
by these tools. 
By accessing the raster command-set directly, though this module,
one can achieve higher print quality by exploiting the high resolution
print modes (180x180dpi so far supported) by these printers.

This package was inspired by [brother_ql](https://github.com/pklaus/brother_ql)
and [pt-p710bt-label-maker](https://github.com/robby-cornelissen/pt-p710bt-label-maker).
The former provided the architectural design queues for this module,
the latter provided a good initial reference for the command set used, though 
the provided functionality was severely limited.

The full documentation of the raster command set used by the above printers
can be found [here](http://www.brother.com/product/dev/index.htm).

## Installation

```bash
pip install --upgrade git+https://github.com/treideme/brother_pt.git
```

## Usage

The main user interface of this package is the command line tool `brother_pt`
(equivalently `python -m brother_pt`).
```
    usage: brother_pt [-h] [-p PRINTER] [-d] [-v] {discover,info,print} ...

    Command line interface for the brother_pt Python package.

    positional arguments:
      {discover,info,print}
                            Commands:
        discover            Discover supported printers
        info                List information about a connected printer

    options:
      -h, --help            show this help message and exit
      -p PRINTER, --printer PRINTER
                            Serial number of a connected printer (default: None)
      -d, --debug           Debugging output (default: False)
      -v, --version         Show the version and exit. (default: False)
```

The global options are followed by a command such as `info` or `print`.
The most important command is the `print` command and here is its CLI signature:

    usage: brother_pt print [-h] [-r {auto,0,90,180,270}] [-m MARGIN] -f FILE

    options:
      -h, --help            show this help message and exit
      -r {auto,0,90,180,270}, --rotate {auto,0,90,180,270}
                            Rotate the image (counter clock-wise) by this amount
                            of degrees. (default: auto)
      -m MARGIN, --margin MARGIN
                            Print margin in dots.
      -f FILE, --file FILE  Image file to print

For example, to print an image on a connected printer:

```bash
brother_pt print -f label.png
```

## Use as a Python library

The package can be imported and used directly from other projects. Add it as a
dependency (e.g. `uv add brother_pt` / `pip install brother_pt`, or from git) and
import the public API:

```python
from PIL import Image
from brother_pt import BrotherPt, find_printers

# Discover connected, supported printers (optionally filter by serial number)
printers = find_printers()
for dev in printers:
    print(dev.manufacturer, dev.product, dev.serial_number)

# Connect to the first supported printer (or pass a serial number)
printer = BrotherPt()                      # BrotherPt(serial="...") to target one

# Read status
print(printer.media_width, "mm",
      printer.media_type.name,             # MediaType enum
      printer.tape_color.name,             # TapeColor enum
      printer.text_color.name)             # TextColor enum

# Print a PIL image. The correct command sequence for the connected model
# (including the PT-E560BT) is selected automatically.
printer.print_image(Image.open("label.png"))
```

`print_image` auto-rotates the image to the tape when one dimension already
matches the tape's print height, but it does **not** scale. For an arbitrary
image, resize it to the tape's print height first — e.g. for 12 mm tape the
print height is 70 px:

```python
from brother_pt.cmd import MediaWidthToTapeMargin

img = Image.open("label.png").convert("L")
h = MediaWidthToTapeMargin.to_print_width(printer.media_width)   # 70 for 12 mm
img = img.resize((round(img.width * h / img.height), h))
printer.print_image(img)
```

Public API: `BrotherPt`, `find_printers`, and the `MediaType` / `TapeColor` /
`TextColor` / `SupportedPrinterIDs` enums (`from brother_pt import ...`).

## Author

 * Thomas Reidemeister

## Contributing

There are many ways to support the development of brother_pt:

* **File an issue** on Github, if you encounter problems, have a proposal, etc.
* **Submit a pull request** on Github if you improved the code and know how to use git.
* **Finance a label printer** from the [author's wishlist](https://www.amazon.ca/hz/wishlist/ls/3R6ALF8DZQ0JY) to 
allow him to extend the device coverage and testing.
