"""Ordered unions of translated finite bitmaps on the integer grid."""
from collections.abc import Iterable, Iterator
from typing import NamedTuple


class Hit(NamedTuple):
    """A nonempty part of a row. None denotes positions not covered."""
    y: int
    index: int | None
    bits: int


def _integer(n: int) -> int:
    if type(n) is not int:
        raise TypeError("expected an integer")
    return n


def _size(n: int) -> int:
    if _integer(n) < 0:
        raise ValueError("negative size")
    return n


def first_hits(
    rows: Iterable[int],
    offsets: Iterable[tuple[int, int]],
    *,
    left: int,
    bottom: int,
    width: int,
    height: int,
) -> Iterator[Hit]:
    """Partition a rectangular window by the first translated bitmap covering it.

    Row y has bit x set exactly when the source contains (x, y).
    A translation (dx, dy) moves a point to (x+dx, y+dy).
    Returned row numbers are absolute; returned bit positions start at left.
    Input validation happens when iteration begins.
    """
    _integer(left)
    _integer(bottom)
    _size(width)
    _size(height)
    source = tuple(_size(r) for r in rows)
    moves = tuple((_integer(dx), _integer(dy)) for dx, dy in offsets)
    if not width or not height:
        return
    mask = (1 << width) - 1
    for y in range(bottom, bottom + height):
        free = mask
        for i, (dx, dy) in enumerate(moves):
            ry = y - dy
            if not 0 <= ry < len(source):
                continue
            row = source[ry]
            shift = dx - left
            if shift >= width or -shift >= row.bit_length():
                continue
            if shift >= 0:
                # Drop high bits first, even for a very wide source bitmap.
                aligned = (row & (mask >> shift)) << shift
            else:
                aligned = row >> -shift
            hit = free & aligned
            if hit:
                yield Hit(y, i, hit)
                free ^= hit
                if not free:
                    break
        if free:
            yield Hit(y, None, free)
