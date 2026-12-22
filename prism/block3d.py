"""Data-only block scene interface. Only render.py needs the native backend."""
import ctypes as ct
import math
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

import numpy as np
from PIL import Image


def box(centre, size, colour, angles=(0, 0, 0)):
    """XYZ centre, full dimensions, RGB bytes, XYZ rotations in radians."""
    return (*centre, *size, *angles, *colour)


def stage(boxes, eye, target, focal=1250, sky=(33, 72, 158),
          horizon=(150, 231, 251), ground=(42, 122, 144)):
    """Y up, floor at zero. Camera aims at the caption-safe optical centre."""
    return ((*eye, *target, focal, *sky, *horizon, *ground), boxes)


class Renderer:
    def __init__(self):
        with TemporaryDirectory() as tmp:
            output = Path(tmp) / 'block3d.so'
            subprocess.run(['g++', '-std=c++17', '-O3', '-fPIC', '-shared',
                            str(Path(__file__).with_suffix('.cpp')), '-o', str(output)],
                           check=True, timeout=90)
            self.lib = ct.CDLL(str(output))
        self.paint = self.lib.draw_blocks
        floats = np.ctypeslib.ndpointer(dtype=np.float32, flags='C_CONTIGUOUS')
        self.paint.argtypes = [np.ctypeslib.ndpointer(dtype=np.uint8, flags='C_CONTIGUOUS'),
                               floats, floats, ct.c_int]
        self.paint.restype = None

    def draw(self, scene):
        camera, boxes = scene
        cam = np.ascontiguousarray(camera, dtype=np.float32)
        data = np.ascontiguousarray(boxes, dtype=np.float32)
        if cam.shape != (16,) or data.ndim != 2 or data.shape[1] != 12 or not 1 <= len(data) <= 512:
            raise ValueError('Invalid camera or block layout')
        if not (np.all(np.abs(cam) <= 5000) and np.all(np.abs(data) <= 1000)):
            raise ValueError('Non-finite or oversized scene')
        if (cam[1] <= 0 or not 100 <= cam[6] <= 4000 or
                math.hypot(cam[0]-cam[3], cam[2]-cam[5]) < .01 or
                np.min(data[:, 3:6]) < .001):
            raise ValueError('Invalid camera or dimensions')
        pixels = np.empty((1920, 1080, 3), dtype=np.uint8)
        self.paint(pixels, cam, data, len(data))
        return Image.fromarray(pixels)
