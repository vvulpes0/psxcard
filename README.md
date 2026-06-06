# PS1 Memory Card Tools

## Contents
* [Directory Listing](#directory-listing)
* [Icon Extraction](#icon-extraction)
* [Save Extraction](#save-extraction)
* [Save Collection](#save-collection)

## Directory Listing
$ python3 dirlist.py _memory-card-image_

List the files on the memory card,
giving both filename and title.

## Icon Extraction
$ python3 icon.py _memory-card-image_ \> _output.gif_

If there is only one file on the memory card,
the icon from that file is extracted as a GIF.
For memory cards with multiple files,
a menu is displayed and you can select which icon to extract.
In either case, the result is dumped to the standard output,
so it should be redirected to file or piped into a viewer.

## Save Extraction
$ python3 extract.py _memory-card-image_

If there is only one file on the memory card,
that single save is extracted to a file
with the same filename as it has on the card.
For memory cards with multiple files,
a menu is displayed and you can select which file to extract.
As the filename is meaningful, output is always to a file.

## Save Collection
$ python3 collect.py _single-save_ \[...\] \> _memory-card-image_

Merge the given _single-save_ images
into a single 128KB memory card image.
Files are filled in contiguously
from the first block.
