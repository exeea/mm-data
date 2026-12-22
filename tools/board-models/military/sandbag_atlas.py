"""UV measurements of the eight cloth strips and two distant courses, in the original model frame."""

NAME = 'fortified-sandbag'
SIZE, WIDTH, ROW = 2048, 512, 896
LEFT, RIGHT = 24, 488
CROWN = 548
END_X, END_Y = 256, 106
END_W, END_H = 144, 80
PARAPET = 2 * ROW
WALL = PARAPET + 112
REPEAT = SIZE // WIDTH * 4  # number of sacks across each distant band


def origin(i):
    return i % 4 * WIDTH, i // 4 * ROW
