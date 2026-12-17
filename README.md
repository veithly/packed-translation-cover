# Packed translation cover

Overlay translated copies of a binary stencil on a rectangular integer
grid. Find which translation first reached each point and which points
were missed. Pure Python 3.10+, no dependencies.

A row is a nonnegative integer. Its bit x is the pixel at x, with bit
zero at the left. Source rows start at y=0. The offsets are ordered:
a translation (dx, dy) sends the source point (x, y) to (x+dx, y+dy).
The output window starts at (left, bottom) and has the given width and
height. Coordinates may be negative.

For example, translate a two-pixel stencil by zero and then by two.
Pixel 2 belongs to the first copy, not both. Pixels 1, 3 and 5 remain
uncovered:

```python
>>> from packed_translation_cover import first_hits
>>> parts = first_hits([0b101], [(0, 0), (2, 0)], left=0, bottom=0, width=6, height=1)
>>> [(y, i, bin(bits), bits.bit_count()) for y, i, bits in parts]
[(0, 0, '0b101', 2), (0, 1, '0b10000', 1), (0, None, '0b101010', 3)]

```

Each nonempty Hit(y, index, bits) uses absolute y and **window-relative**
bit positions. Index is a zero-based translation number, or None for
uncovered bits. Groups are disjoint, in increasing y and translation
order, with uncovered bits last. No wraparound. Zero-size windows yield
nothing. Validation runs at first iteration. Source rows and offsets are
materialized once; outputs stream one group at a time. The loop scans at
most height times the number of offsets, with integer bit-operation
costs depending on the bitmap width. Choose a reasonable window width:
the row masks are dense integers.

Run `python -m unittest -v` and `python -m doctest README.md` here.
Tests include 500 reproducible comparisons with a pointwise reference.
MIT license.
