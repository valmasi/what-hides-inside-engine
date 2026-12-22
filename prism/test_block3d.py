"""Run with python prism/test_block3d.py. This robot is a render test only."""
import math
import time

from block3d import Renderer, box, stage


def robot(t):
    sin, cos = math.sin, math.cos
    ink, milk, mango = (19, 29, 60), (237, 250, 255), (255, 148, 27)
    teal, cyan, red = (8, 171, 178), (89, 255, 237), (255, 64, 69)
    boxes = []

    def add(x, y, z, w, h, d, colour, rz=0):
        boxes.append(box((x, y-.29, z), (w, h, d), colour, (0, 0, rz)))

    for x in range(-6,7):
        add(x, .291, 0, .012, .002, 12, (82, 194, 217))
        add(0, .291, x, 12, .002, .012, (82, 194, 217))
    for x, y, z in [(-3, 1.55, -2), (3, 1.8, -2), (-2.6, 1, .8), (3.6, 1, 1.3)]:
        add(x, .29+y/2, z, .26, y, .26, (126, 66, 66))
        for k in range(3):
            add(x, .29+y+.48*k, z, 1.5-.37*k, .55, 1.5-.37*k, (27, 158+24*k, 128))
    for x, y, z in [(-5, 5, -8), (3, 5.6, -9), (7, 4.3, -7), (-1, 6.5, -11)]:
        add(x+.3*t, y, z, 3, .43, .82, milk)
        add(x+.3*t, y+.39, z, 1.36, .46, .8, milk)

    # Feet remain planted while the head bobs and the right arm waves.
    for sign in (-1, 1):
        add(sign*.39, .51, .13, .66, .44, .91, ink)
        add(sign*.39, .56, .45, .67, .28, .3, mango)
        add(sign*.39, .94, 0, .45, .54, .5, teal)
    add(0, 1.69, 0, 1.42, 1.1, .87, milk)
    add(0, 1.25, 0, 1.47, .22, .91, teal)
    add(0, 1.79, .45, .75, .46, .07, ink)
    for j in range(3):
        add((j-1)*.2, 1.79, .5, .13, .28, .05, cyan if j <= int(2*t)%4 else teal)
    add(0, 2.24, 0, .55, .35, .58, ink)
    for sign, angle in [(-1, -.2), (1, 2.25+.48*sin(t*5))]:
        add(sign*.86, 2, 0, .41, .45, .62, teal)
        for distance, size, colour in [(.47, .66, mango), (.94, .38, ink)]:
            add(sign*.86+distance*sin(angle), 2-distance*cos(angle), 0, .38, size, .44, colour, angle)

    y = 2.98+.055*sin(4*t)
    add(0, y, 0, 1.86, 1.25, 1.25, mango)
    add(0, y, .61, 1.65, .98, .24, ink)
    add(0, y+.79, 0, .09, .38, .09, ink)
    add(0, y+1.02, 0, .25, .25, .25, red, t)
    for sign in (-1, 1):
        add(sign*.99, y, 0, .24, .64, .62, teal)
        add(sign*.39, y+.11, .75, .18, .04+.27*min(1, abs(t-2.2)*10), .07, cyan)
        add(sign*.19, y-.19, .75, .075, .085, .05, milk)
    add(0, y-.26, .75, .32, .07, .05, milk)
    angle = -.45+1.08*t/6
    radius = 7.7-1.24*sin(t*math.pi/6)
    return stage(boxes, (radius*sin(angle), 4.41+.7*cos(t), radius*cos(angle)),
                 (0, 1.84, 0), 1320)


def test():
    renderer = Renderer()
    camera, blocks = robot(0)
    frame = renderer.draw((camera, blocks))
    assert frame.size == (1080, 1920) and frame.mode == 'RGB'
    assert frame.tobytes() == renderer.draw(robot(0)).tobytes()
    assert frame.tobytes() != renderer.draw(robot(.1)).tobytes()
    for bad in ([], [(0,)*12], [(float('nan'),)*12], [(0,)*11], blocks*512):
        try:
            renderer.draw((camera, bad))
        except ValueError:
            continue
        raise AssertionError('Invalid input accepted')
    red = box((0, 1, 1), (1, 1, 1), (255, 0, 0))
    blue = box((0, 1, 0), (1, 1, 1), (0, 0, 255))
    for pair in ([red, blue], [blue, red]):
        r, g, b = renderer.draw(stage(pair, (0, 1, 5), (0, 1, 0))).getpixel((504, 730))
        assert r > b
    start = time.perf_counter()
    for n in range(90):
        renderer.draw(robot(n/15))
    print(f'90 frames with {len(blocks)} boxes at {90/(time.perf_counter()-start):.1f} fps')


if __name__ == '__main__':
    test()
