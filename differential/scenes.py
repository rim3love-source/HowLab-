"""What is on screen at time t. Needs only numpy, so Blender and tests share it."""
import numpy as np, math
import geometry as g

LINES = [
    "Why does a car need a differential?",
    "In a turn, the outer wheel travels farther than the inner one. So it has to spin faster.",
    "The engine turns the gold ring. On a straight road, both wheels spin at the same speed.",
    "In a turn, the small green gears start rotating. One wheel slows down, and the other speeds up.",
    "The ring always turns at the average of the two wheel speeds. That is the differential.",
]
W0, K = 0.9, 0.45          # ring speed (rad/s), speed difference in a turn

def smooth(x):
    x = min(max(x, 0), 1)
    return x * x * (3 - 2 * x)

def state(t, timeline):
    """timeline: list of (start, end) seconds, one per line."""
    idx = max(i for i, (s, _) in enumerate(timeline) if t >= s)
    if idx < 2:                                             # car on the road
        end = timeline[1][1]
        items, c = g.road(3.8 * min(t / end, 1))
        eye = c * .45 + np.array((1.6, 5.6, 10.2))
        target = c * .6 + np.array((-.6, .5, -.8))
        return dict(items=items.items, eye=eye, target=target, fov=38,
                    floor_y=-.2, floor=(150, 190, 100), speeds=None)
    td = t - timeline[2][0]
    u = max(t - timeline[3][0] - 0.8, 0)                    # time since the turn began
    ramp = u * u / 1.6 if u < .8 else u - .4
    turn = min(u / .8, 1)
    sc = g.diff(W0 * td, K * W0 * ramp)
    g.backdrop(sc, t)
    wide, near = np.array((4.4, 2.7, 9.2)), np.array((3.6, 1.8, 4.7))
    close = 0.0
    if idx == 3:
        s, e = timeline[3]
        close = smooth((t - s) / 1.0) * (1 - smooth((t - (e - 1.2)) / 1.2))
    left = round(100 * (1 - K * turn))
    return dict(items=sc.items, eye=wide + (near - wide) * close, target=np.array((0, -.1, 0.)),
                fov=30, floor_y=-1.45, floor=(168, 196, 112), speeds=(left, 200 - left))
