"""Adjust the weight of selected TrueType outlines in design units."""
from ctypes import CDLL, POINTER, Structure, byref, c_long, c_ushort, c_ubyte, c_int
from ctypes.util import find_library
from functools import lru_cache

from fontTools.misc.roundTools import otRound


class Vector(Structure):
    _fields_ = [("x", c_long), ("y", c_long)]


class Outline(Structure):
    _fields_ = [
        ("n_contours", c_ushort), ("n_points", c_ushort),
        ("points", POINTER(Vector)), ("tags", POINTER(c_ubyte)),
        ("contours", POINTER(c_ushort)), ("flags", c_int),
    ]


@lru_cache(maxsize=1)
def _embolden_function():
    library = find_library("freetype")
    if library is None:
        raise RuntimeError("FreeType is required for icon weight adjustments; install libfreetype6")
    embolden = CDLL(library).FT_Outline_EmboldenXY
    embolden.argtypes = [POINTER(Outline), c_long, c_long]
    embolden.restype = c_int
    return embolden


def embolden_outline(coordinates, endpoints, flags, strength):
    # Use 26.6 precision so rounding happens only after the final cell fit.
    fixed = 64
    points = (Vector * len(coordinates))(
        *(Vector(otRound(x * fixed), otRound(y * fixed)) for x, y in coordinates)
    )
    tags = (c_ubyte * len(points))(*(flag & 1 for flag in flags))
    contours = (c_ushort * len(endpoints))(*endpoints)
    outline = Outline(len(contours), len(points), points, tags, contours, 0)
    amount = otRound(strength * fixed)
    error = _embolden_function()(byref(outline), amount, amount)
    if error:
        raise RuntimeError(f"FreeType outline weight adjustment failed (error {error})")
    return [(point.x / fixed, point.y / fixed) for point in points]
