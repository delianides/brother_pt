"""
   Copyright 2022 Thomas Reidemeister

   Licensed under the Apache License, Version 2.0 (the "License");
   you may not use this file except in compliance with the License.
   You may obtain a copy of the License at

       http://www.apache.org/licenses/LICENSE-2.0

   Unless required by applicable law or agreed to in writing, software
   distributed under the License is distributed on an "AS IS" BASIS,
   WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
   See the License for the specific language governing permissions and
   limitations under the License.
"""
__version__ = '1.0'
# Backwards-compatible alias (referenced by __main__.py and older callers).
VERSION = __version__

# Public API for use as a library, e.g.:
#     from brother_pt import BrotherPt, find_printers
from .printer import BrotherPt, find_printers
from .cmd import MediaType, TapeColor, TextColor, SupportedPrinterIDs

__all__ = [
    "BrotherPt",
    "find_printers",
    "MediaType",
    "TapeColor",
    "TextColor",
    "SupportedPrinterIDs",
    "__version__",
    "VERSION",
]
