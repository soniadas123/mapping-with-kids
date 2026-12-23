"""Build the Map Skills Colouring Book.

Every place in this book is made up: an island, a town and a park. Each page
teaches one map idea (compass, key, bird's-eye view, grid, contours, rivers,
scale), and a last page matches the words to pictures. Pages are drawn as black line art with matplotlib, put together in
map-skills-book.html, and printed to a PDF with Microsoft Edge.

Run from the project folder:
    python printables/build_map_skills_book.py
"""

import subprocess
from pathlib import Path

import matplotlib
import numpy as np

matplotlib.use("svg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Circle, Ellipse, Polygon, Rectangle  # noqa: E402

HERE = Path(__file__).parent
BUILD = HERE / "build"
HTML = HERE / "map-skills-book.html"
PDF = HERE.parent / "docs" / "downloads" / "map-skills-colouring-book.pdf"
COVER_SVG = HERE.parent / "docs" / "images" / "map-skills-colouring.svg"
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"

plt.rcParams["font.family"] = "sans-serif"
plt.rcParams["svg.fonttype"] = "none"  # keep text as text in the SVG

# ---------------------------------------------------------------------------
# 1. The made-up island: a height map in metres
# ---------------------------------------------------------------------------
# Each hill is (x, y, height, width). Adding the hills together, plus a gentle
# wave for a wiggly coast, gives the height of the land everywhere.
# Below 0 metres is sea. The map is 100 x 100 units.
HILLS = [(38, 62, 240, 9), (64, 44, 190, 8), (58, 76, 120, 7),
         (28, 38, 110, 8), (74, 66, 100, 7), (48, 44, 80, 9),
         (50, 56, 70, 15), (18, 54, 70, 6), (82, 30, 70, 6), (44, 22, 60, 6)]

N = 400
xs = np.linspace(0, 100, N)
X, Y = np.meshgrid(xs, xs)
HEIGHT = sum(h * np.exp(-((X - x) ** 2 + (Y - y) ** 2) / (2 * w * w))
             for x, y, h, w in HILLS)
HEIGHT = HEIGHT + 7 * np.sin(X / 5) * np.cos(Y / 6) + 5 * np.sin((X + Y) / 9) - 35

# How steep the land is, in each direction (used to send rivers downhill)
SLOPE_Y, SLOPE_X = np.gradient(HEIGHT, xs, xs)


def cell(x, y):
    """Row and column of the height map nearest to a point."""
    return int(round(y / 100 * (N - 1))), int(round(x / 100 * (N - 1)))


def height_at(x, y):
    return HEIGHT[cell(x, y)]


def on_land(x, y):
    return height_at(x, y) > 0


def river_from(x, y, step=0.3):
    """Start at a spring and keep stepping downhill, like rain water does,
    until the water reaches the sea or a hollow (where a lake forms)."""
    points = [(x, y)]
    for _ in range(3000):
        i, j = cell(x, y)
        dx, dy = -SLOPE_X[i, j], -SLOPE_Y[i, j]
        length = np.hypot(dx, dy)
        if length < 1e-6:
            break
        x, y = x + step * dx / length, y + step * dy / length
        if len(points) > 20 and np.hypot(x - points[-20][0], y - points[-20][1]) < 1:
            break  # going round in circles: we are at the bottom of a hollow
        points.append((x, y))
        if not on_land(x, y):
            break
    return np.array(points)


# Springs high on the hills. The last river ends in a hollow: the lake.
RIVERS = [river_from(40, 65), river_from(37, 58), river_from(66, 41),
          river_from(57, 79), river_from(62, 47)]
LAKE = tuple(RIVERS[-1][-1])
PEAKS = [(38, 62), (64, 44)]


def peak_height(x, y):
    return int(round(height_at(x, y), -1))


def point_on_river(river, y_wanted):
    """The point of a river closest to a given y (to put a bridge there)."""
    return tuple(river[np.argmin(abs(river[:, 1] - y_wanted))])


# Places on Treasure Island
LIGHTHOUSE = (46, 19.5)
WELL = (46, 33)
BRIDGE = point_on_river(RIVERS[2], 34)
BIG_TREE = (79, 47)
TREASURE = (79, 39)
VILLAGE = [(20, 60), (25, 64), (22, 67), (27, 58)]
FOREST = [(72, 56), (76, 53), (81, 56), (78, 61), (74, 61), (72, 50),
          (70, 74), (74, 72), (66, 80), (30, 77), (34, 80), (27, 74)]

for place in [LIGHTHOUSE, WELL, BIG_TREE, TREASURE, *VILLAGE, *FOREST]:
    assert on_land(*place), f"{place} is in the sea"

# Grid squares: columns A-E from west to east, rows 1-5 from north to south
GRID_X0, GRID_Y0, GRID_SIZE = 6, 14, 17


def grid_square(x, y):
    col = "ABCDE"[int((x - GRID_X0) // GRID_SIZE)]
    row = 5 - int((y - GRID_Y0) // GRID_SIZE)
    return f"{col}{row}"


# ---------------------------------------------------------------------------
# 2. Map symbols: the same functions draw the key and the maps
# ---------------------------------------------------------------------------
LINE = 1.4


def outline(**extra):
    style = dict(facecolor="white", edgecolor="black", linewidth=LINE,
                 zorder=5)
    style.update(extra)
    return style


def tree(ax, x, y, s=3):
    ax.plot([x, x], [y - s * 0.8, y], color="black", lw=LINE, zorder=5)
    ax.add_patch(Circle((x, y + s * 0.15), s * 0.55, **outline()))


def house(ax, x, y, s=3, star=False):
    ax.add_patch(Rectangle((x - s * 0.45, y - s * 0.6), s * 0.9, s * 0.7,
                           **outline()))
    ax.add_patch(Polygon([(x - s * 0.6, y + s * 0.1), (x, y + s * 0.65),
                          (x + s * 0.6, y + s * 0.1)], **outline()))
    if star:
        ax.plot(x, y - s * 0.25, marker="*", color="black", markersize=9,
                zorder=6)


def school(ax, x, y, s=3):
    ax.add_patch(Rectangle((x - s, y - s * 0.6), s * 2, s * 0.8, **outline()))
    ax.add_patch(Polygon([(x - s * 1.1, y + s * 0.2), (x, y + s * 0.7),
                          (x + s * 1.1, y + s * 0.2)], **outline()))
    ax.plot([x, x], [y + s * 0.7, y + s * 1.4], color="black", lw=LINE,
            zorder=5)
    ax.add_patch(Rectangle((x, y + s * 1.1), s * 0.5, s * 0.3, **outline()))
    ax.add_patch(Rectangle((x - s * 0.2, y - s * 0.6), s * 0.4, s * 0.45,
                           **outline()))


def shop(ax, x, y, s=3):
    ax.add_patch(Rectangle((x - s * 0.55, y - s * 0.6), s * 1.1, s * 0.8,
                           **outline()))
    ax.add_patch(Rectangle((x - s * 0.65, y + s * 0.2), s * 1.3, s * 0.3,
                           **outline()))
    for k in range(1, 5):
        sx = x - s * 0.65 + k * s * 0.26
        ax.plot([sx, sx], [y + s * 0.2, y + s * 0.5], color="black", lw=1,
                zorder=6)


def lighthouse(ax, x, y, s=3):
    ax.add_patch(Polygon([(x - s * 0.35, y - s * 0.7), (x + s * 0.35, y - s * 0.7),
                          (x + s * 0.2, y + s * 0.5), (x - s * 0.2, y + s * 0.5)],
                         **outline()))
    ax.add_patch(Rectangle((x - s * 0.25, y + s * 0.5), s * 0.5, s * 0.3,
                           **outline()))
    for dx in (-1, 1):  # light beams
        ax.plot([x + dx * s * 0.35, x + dx * s * 0.9],
                [y + s * 0.65, y + s * 0.8], color="black", lw=1, zorder=5)
    ax.plot([x - s * 0.28, x + s * 0.28], [y - s * 0.1, y - s * 0.1],
            color="black", lw=1, zorder=6)


def well(ax, x, y, s=3):
    ax.add_patch(Circle((x, y), s * 0.45, **outline()))
    ax.add_patch(Circle((x, y), s * 0.25, **outline()))


def bridge(ax, x, y, s=3):
    for dy in (-0.3, 0.3):
        ax.plot([x - s * 0.7, x + s * 0.7], [y + dy * s, y + dy * s],
                color="black", lw=LINE * 1.3, zorder=6)
        ax.plot([x - s * 0.7, x - s * 0.95], [y + dy * s, y + dy * s * 1.8],
                color="black", lw=LINE, zorder=6)
        ax.plot([x + s * 0.7, x + s * 0.95], [y + dy * s, y + dy * s * 1.8],
                color="black", lw=LINE, zorder=6)


def bus_stop(ax, x, y, s=3):
    ax.plot([x, x], [y - s * 0.7, y + s * 0.3], color="black", lw=LINE,
            zorder=5)
    ax.add_patch(Rectangle((x - s * 0.35, y + s * 0.2), s * 0.7, s * 0.45,
                           **outline()))
    ax.text(x, y + s * 0.42, "BUS", ha="center", va="center",
            fontsize=s * 1.4, zorder=7)


def peak(ax, x, y, s=3, label=None):
    ax.add_patch(Polygon([(x - s * 0.5, y - s * 0.35), (x + s * 0.5, y - s * 0.35),
                          (x, y + s * 0.5)], **outline()))
    if label:
        ax.text(x, y - s * 0.75, label, ha="center", va="top", fontsize=9,
                zorder=7, bbox=dict(fc="white", ec="none", pad=0.5))


def treasure(ax, x, y, s=3):
    for dx in (-1, 1):
        ax.plot([x - s * 0.5, x + s * 0.5], [y - dx * s * 0.5, y + dx * s * 0.5],
                color="black", lw=3, zorder=6)


def compass(ax, x, y, s=6, letters=("N", "", "", "")):
    """A compass rose. letters are N, E, S, W (use "" for a blank circle)."""
    thin = s * 0.18
    for (dx, dy), letter in zip([(0, 1), (1, 0), (0, -1), (-1, 0)], letters):
        tip = (x + dx * s, y + dy * s)
        left = (x - dy * thin, y + dx * thin)
        right = (x + dy * thin, y - dx * thin)
        ax.add_patch(Polygon([left, tip, (x, y)], **outline()))
        ax.add_patch(Polygon([right, tip, (x, y)], **outline()))
        lx, ly = x + dx * s * 1.3, y + dy * s * 1.3
        ax.add_patch(Circle((lx, ly), s * 0.2, **outline()))
        ax.text(lx, ly, letter, ha="center", va="center", fontsize=s * 1.6,
                fontweight="bold", zorder=7)
    for dx, dy in [(1, 1), (1, -1), (-1, -1), (-1, 1)]:  # small in-between points
        ax.add_patch(Polygon([(x + dx * s * 0.5, y + dy * s * 0.5),
                              (x + dy * thin * 0.6, y - dx * thin * 0.6),
                              (x - dy * thin * 0.6, y + dx * thin * 0.6)],
                             **outline(zorder=4)))


# ---------------------------------------------------------------------------
# 3. Drawing helpers
# ---------------------------------------------------------------------------
def new_map(width=7.2, height=7.2, xlim=(8, 95), ylim=(13, 93)):
    fig, ax = plt.subplots(figsize=(width, height))
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.set_aspect("equal")
    ax.set_axis_off()
    return fig, ax


def save(fig, name, tight=True):
    path = BUILD / f"{name}.svg"
    if tight:
        fig.savefig(path, bbox_inches="tight", pad_inches=0.05,
                    transparent=True)
    else:
        fig.savefig(path, transparent=True)
    plt.close(fig)
    return f"build/{name}.svg"


def coastline(ax, width=2.4):
    ax.contour(X, Y, HEIGHT, levels=[0], colors="black", linewidths=width)


def contours(ax, levels, color="black", width=0.9, labels=False):
    lines = ax.contour(X, Y, HEIGHT, levels=levels, colors=color,
                       linewidths=width)
    if labels:
        ax.clabel(lines, fmt="%d m", fontsize=8, inline=True,
                  inline_spacing=6)


def rivers(ax, which=None, width=2.2):
    for river in (RIVERS if which is None else [RIVERS[k] for k in which]):
        # Draw each river as a double line, so it can be coloured blue
        ax.plot(river[:, 0], river[:, 1], color="black", lw=width + 2.2,
                solid_capstyle="round", zorder=3)
        ax.plot(river[:, 0], river[:, 1], color="white", lw=width,
                solid_capstyle="round", zorder=3)


def lake(ax):
    ax.add_patch(Ellipse(LAKE, 9, 6, angle=20, **outline(zorder=4)))


def island_places(ax):
    """The village, forest, well, lighthouse, peaks and lake."""
    coastline(ax)
    rivers(ax)
    lake(ax)
    for x, y in FOREST:
        tree(ax, x, y, 2.6)
    for x, y in VILLAGE:
        house(ax, x, y, 3)
    lighthouse(ax, *LIGHTHOUSE, 3.4)
    well(ax, *WELL, 3)
    bridge(ax, *BRIDGE, 3)
    for x, y in PEAKS:
        peak(ax, x, y, 3.2)


# ---------------------------------------------------------------------------
# 4. The pages
# ---------------------------------------------------------------------------
def draw_cover():
    fig, ax = new_map()
    island_places(ax)
    compass(ax, 88, 86, 4)
    return save(fig, "cover")


def draw_compass_page():
    fig, ax = new_map(6.5, 6.5, (-12, 12), (-12, 12))
    compass(ax, 0, 0, 8)
    return save(fig, "compass")


def draw_key_page():
    symbols = [(tree, "Tree", "green"), (house, "House", "any colour"),
               (school, "School", "red"), (shop, "Shop", "stripes"),
               (lighthouse, "Lighthouse", "red and white"),
               (well, "Well", "grey"), (bridge, "Bridge", "brown"),
               (bus_stop, "Bus stop", "yellow")]
    fig, ax = new_map(7.0, 7.6, (0, 102), (0, 108))
    for k, (draw, name, colour) in enumerate(symbols):
        col, row = k % 2, k // 2
        x, y = 13 + col * 51, 92 - row * 25
        ax.add_patch(Rectangle((x - 11, y - 10), 48, 21, facecolor="none",
                               edgecolor="#999999", lw=0.8))
        draw(ax, x, y, 9 if draw is not school else 6)
        ax.text(x + 11, y + 3, name, fontsize=14, fontweight="bold",
                va="center")
        ax.text(x + 11, y - 4, f"Colour: {colour}", fontsize=10,
                va="center", style="italic")
    return save(fig, "key")


def draw_birds_eye_page():
    fig, ax = new_map(7.0, 8.4, (0, 100), (0, 120))

    def side_tree(x, y):
        ax.add_patch(Rectangle((x - 1.5, y - 12), 3, 10, **outline()))
        ax.add_patch(Circle((x, y + 2), 8, **outline()))

    def side_house(x, y):
        ax.add_patch(Rectangle((x - 10, y - 12), 20, 14, **outline()))
        ax.add_patch(Polygon([(x - 12, y + 2), (x, y + 11), (x + 12, y + 2)],
                             **outline()))
        ax.add_patch(Rectangle((x - 3, y - 12), 6, 9, **outline()))
        ax.add_patch(Rectangle((x + 4, y - 5), 4, 4, **outline()))

    def side_car(x, y):
        ax.add_patch(Polygon([(x - 14, y - 6), (x + 14, y - 6), (x + 14, y),
                              (x + 7, y + 1), (x + 3, y + 7), (x - 7, y + 7),
                              (x - 10, y + 1), (x - 14, y)], **outline()))
        ax.add_patch(Circle((x - 8, y - 7), 3.5, **outline()))
        ax.add_patch(Circle((x + 8, y - 7), 3.5, **outline()))

    def side_table(x, y):
        ax.add_patch(Rectangle((x - 13, y), 26, 3, **outline()))
        ax.add_patch(Rectangle((x - 11, y - 12), 2.5, 12, **outline()))
        ax.add_patch(Rectangle((x + 8.5, y - 12), 2.5, 12, **outline()))

    rows = [(side_tree, "A tree"), (side_house, "A house"),
            (side_car, "A car"), (side_table, "A table")]
    for k, (draw, name) in enumerate(rows):
        y = 104 - k * 29
        draw(20, y)
        ax.text(20, y - 14.5, f"{name} from the side", ha="center",
                fontsize=10)
        ax.annotate("", (62, y), (40, y),
                    arrowprops=dict(arrowstyle="->", lw=1.5))
        ax.add_patch(Rectangle((66, y - 11), 30, 22, facecolor="none",
                               edgecolor="black", lw=1.2, linestyle="--"))
        ax.text(81, y - 14.5, "from above", ha="center", fontsize=10)
    return save(fig, "birds-eye")


def draw_treasure_page():
    fig, ax = new_map()
    island_places(ax)
    tree(ax, *BIG_TREE, 4.5)
    # The dotted path: lighthouse, well, bridge, big tree
    path = [LIGHTHOUSE, WELL, BRIDGE, BIG_TREE]
    ax.plot([p[0] for p in path], [p[1] for p in path], color="black",
            lw=1.8, linestyle=(0, (1, 2.2)), zorder=4)
    compass(ax, 88, 86, 4)
    return save(fig, "treasure")


def draw_grid_page():
    fig, ax = new_map(ylim=(13, 103), xlim=(0, 95))
    island_places(ax)
    for k in range(6):  # grid lines
        ax.plot([GRID_X0 + k * GRID_SIZE] * 2,
                [GRID_Y0, GRID_Y0 + 5 * GRID_SIZE], color="black", lw=0.9)
        ax.plot([GRID_X0, GRID_X0 + 5 * GRID_SIZE],
                [GRID_Y0 + k * GRID_SIZE] * 2, color="black", lw=0.9)
    for k in range(5):  # A-E along the top, 1-5 down the side
        ax.text(GRID_X0 + (k + 0.5) * GRID_SIZE, GRID_Y0 + 5 * GRID_SIZE + 2.5,
                "ABCDE"[k], ha="center", fontsize=14, fontweight="bold")
        ax.text(GRID_X0 - 3, GRID_Y0 + (4.5 - k) * GRID_SIZE, str(k + 1),
                ha="center", va="center", fontsize=14, fontweight="bold")
    return save(fig, "grid")


def draw_contour_page():
    fig, ax = new_map()
    coastline(ax)
    contours(ax, [50, 100, 150, 200], labels=True)
    for x, y in PEAKS:
        peak(ax, x, y, 3, f"{peak_height(x, y)} m")
    compass(ax, 88, 86, 4)
    return save(fig, "contours")


def draw_rain_page():
    fig, ax = new_map()
    coastline(ax)
    contours(ax, [50, 100, 150, 200], color="#aaaaaa", width=0.6)
    rivers(ax)
    lake(ax)
    for x, y in PEAKS:
        peak(ax, x, y, 3.2, f"{peak_height(x, y)} m")
    # A rain cloud over the tallest hill
    ax.set_ylim(13, 100)
    cx, cy = PEAKS[0][0] - 8, 93
    for dx, dy, r in [(-5, 0, 4), (0, 2, 5), (5, 0, 4), (0, -1.5, 4)]:
        ax.add_patch(Circle((cx + dx, cy + dy), r, **outline(zorder=6)))
    for dx in (-5, -1.5, 2, 5.5):
        ax.plot([cx + dx, cx + dx - 1.2], [cy - 5, cy - 9], color="black",
                lw=1.2, zorder=6)
    compass(ax, 88, 86, 4)
    return save(fig, "rain")


def road(ax, xs_, ys_, name=None, label_at=None, rotation=0):
    ax.plot(xs_, ys_, color="black", lw=17, solid_capstyle="butt", zorder=2)
    ax.plot(xs_, ys_, color="white", lw=14.5, solid_capstyle="butt", zorder=2)
    if name:
        ax.text(*label_at, name, ha="center", va="center", fontsize=8,
                rotation=rotation, zorder=3, style="italic")


def draw_town_page():
    fig, ax = new_map(7.2, 7.2, (0, 100), (0, 100))
    ax.add_patch(Rectangle((0, 0), 100, 100, facecolor="none",
                           edgecolor="black", lw=1.5))
    road(ax, [0, 100], [50, 50], "Market Road", (85, 50))
    road(ax, [0, 70], [80, 80], "Banyan Lane", (12, 80))
    road(ax, [30, 30], [0, 100], "Mango Street", (30, 18), 90)
    road(ax, [70, 70], [0, 100], "Lake Road", (70, 88), 90)
    # Houses (the star marks your house)
    for x, y in [(8, 12), (19, 12), (8, 26), (19, 26), (19, 40),
                 (8, 62), (19, 62), (8, 92), (19, 92), (42, 92), (56, 92),
                 (82, 64), (93, 64), (82, 92), (93, 92)]:
        house(ax, x, y, 6)
    house(ax, 8, 40, 6, star=True)
    school(ax, 50, 22, 7)
    ax.text(50, 11, "School", ha="center", fontsize=9)
    for x in (79, 91):
        shop(ax, x, 38, 7)
    ax.text(85, 30, "Shops", ha="center", fontsize=9)
    bus_stop(ax, 38, 42, 5)
    # The park, with a pond and trees
    ax.add_patch(Rectangle((37, 56), 26, 18, facecolor="none",
                           edgecolor="black", lw=1.2, linestyle="--"))
    ax.add_patch(Ellipse((50, 65), 10, 6, **outline()))
    for x, y in [(41, 60), (41, 70), (59, 60), (59, 70)]:
        tree(ax, x, y, 3)
    ax.text(50, 58, "Park", ha="center", fontsize=9, zorder=6)
    for x, y in [(80, 12), (90, 12), (85, 20)]:
        tree(ax, x, y, 4)
    compass(ax, 92, 76, 3)
    return save(fig, "town")


def draw_scale_page():
    """Drawn at exactly 1 unit = 1 millimetre, so a ruler works on paper."""
    size_mm = 160
    fig = plt.figure(figsize=(size_mm / 25.4, size_mm / 25.4))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, size_mm)
    ax.set_ylim(0, size_mm)
    ax.set_axis_off()
    # Fence: 140 m wide and 120 m tall (1 mm on paper = 1 m in the park)
    ax.plot([75, 10, 10, 150, 150, 85], [30, 30, 150, 150, 30, 30],
            color="black", lw=2)
    ax.text(80, 26, "Gate", ha="center", va="top", fontsize=10)
    ax.add_patch(Ellipse((80, 120), 40, 20, **outline()))
    ax.text(80, 120, "Pond", ha="center", va="center", fontsize=10, zorder=6)
    ax.plot([80, 80], [30, 110], color="black", lw=1.8,
            linestyle=(0, (1, 2.2)))
    for x, y in [(25, 135), (35, 140), (130, 135), (138, 120), (25, 50),
                 (135, 50), (125, 60)]:
        tree(ax, x, y, 7)
    # Swings
    ax.plot([30, 34, 50, 54], [60, 76, 76, 60], color="black", lw=1.5)
    for x in (38, 46):
        ax.plot([x, x], [76, 66], color="black", lw=1)
        ax.add_patch(Rectangle((x - 2, 64), 4, 2, **outline()))
    ax.text(42, 56, "Swings", ha="center", fontsize=9)
    # Bench
    ax.add_patch(Rectangle((110, 88), 16, 4, **outline()))
    ax.text(118, 84, "Bench", ha="center", fontsize=9)
    compass(ax, 140, 15, 5)
    # Scale bar: 50 mm long, marked every 10 mm = 10 m
    for k in range(5):
        ax.add_patch(Rectangle((10 + k * 10, 10), 10, 3,
                               facecolor="black" if k % 2 == 0 else "white",
                               edgecolor="black", lw=1))
    for k in range(6):
        ax.text(10 + k * 10, 7, f"{k * 10}", ha="center", va="top",
                fontsize=8)
    ax.text(64, 11.5, "metres", va="center", fontsize=9)
    return save(fig, "scale", tight=False)


def draw_own_map_page():
    fig, ax = new_map(2.2, 2.2, (-10, 10), (-10, 10))
    compass(ax, 0, 0, 6, letters=("N", "E", "S", "W"))
    return save(fig, "small-compass")


# The matching page: words down the left, pictures down the right (A to F)
MAP_WORDS = ["Compass rose", "Key", "Grid squares", "Contour lines", "River",
             "Scale bar"]
WORD_PICTURES = ["Scale bar", "Contour lines", "Key", "River", "Compass rose",
                 "Grid squares"]


def word_answers():
    """The letter of the picture that matches each word."""
    return ", ".join(f"{word} {'ABCDEF'[WORD_PICTURES.index(word)]}"
                     for word in MAP_WORDS)


def draw_words_page():
    fig, ax = new_map(9.1, 10.9, (0, 100), (0, 120))

    def small_scale_bar(x, y):
        for k in range(4):
            ax.add_patch(Rectangle((x - 12 + k * 6, y - 1), 6, 3, **outline(
                facecolor="black" if k % 2 == 0 else "white")))
        for k in range(5):
            ax.text(x - 12 + k * 6, y - 2.5, f"{k * 10}", ha="center",
                    va="top", fontsize=10)
        ax.text(x, y + 4, "metres", ha="center", fontsize=10)

    def small_contours(x, y):
        for size in (1, 0.68, 0.36):
            ax.add_patch(Ellipse((x + 2 * (1 - size), y), 25 * size,
                                 15 * size, angle=10, **outline()))

    def small_key(x, y):
        ax.add_patch(Rectangle((x - 12, y - 8), 24, 16, **outline(zorder=4)))
        tree(ax, x - 7, y + 4, 4)
        house(ax, x - 7, y - 4, 4)
        ax.text(x - 2, y + 4, "Tree", va="center", fontsize=12, zorder=6)
        ax.text(x - 2, y - 4, "House", va="center", fontsize=12, zorder=6)

    def small_river(x, y):
        along = np.linspace(-12, 12, 60)
        middle = y + 3 * np.sin(along / 3.2)
        ax.fill_between(x + along, middle - 2, middle + 2, facecolor="white",
                        edgecolor="black", linewidth=LINE)
        for dx, dy in [(-9, 7), (4, -6), (9, 6.5)]:
            tree(ax, x + dx, y + dy, 3)

    def small_compass(x, y):
        compass(ax, x, y, 5.5, letters=("N", "E", "S", "W"))

    def small_grid(x, y):
        for col in range(4):
            ax.text(x - 7.5 + col * 5, y + 7, "ABCD"[col], ha="center",
                    fontsize=10)
            for row in range(3):
                ax.add_patch(Rectangle((x - 10 + col * 5, y + 1 - row * 5),
                                       5, 5, **outline()))
        for row in range(3):
            ax.text(x - 12, y + 3.5 - row * 5, f"{row + 1}", ha="center",
                    va="center", fontsize=10)

    draw = {"Scale bar": small_scale_bar, "Contour lines": small_contours,
            "Key": small_key, "River": small_river,
            "Compass rose": small_compass, "Grid squares": small_grid}
    for k, (word, picture) in enumerate(zip(MAP_WORDS, WORD_PICTURES)):
        y = 110 - k * 20
        ax.text(1, y, word, fontsize=20, fontweight="bold", va="center")
        for x in (36, 60):
            ax.add_patch(Circle((x, y), 1, **outline(facecolor="black")))
        ax.text(65, y, "ABCDEF"[k], fontsize=16, ha="center", va="center")
        draw[picture](84, y)
    return save(fig, "words")


# ---------------------------------------------------------------------------
# 5. Put the pages together
# ---------------------------------------------------------------------------
CSS = """
@page { size: A4; margin: 0; }
* { box-sizing: border-box; }
body { margin: 0; font-family: 'Nunito Sans', 'Segoe UI', Arial, sans-serif;
       color: #111; }
.page { width: 210mm; height: 297mm; padding: 14mm 16mm;
        page-break-after: always; display: flex; flex-direction: column;
        overflow: hidden; }
h1 { font-size: 30pt; margin: 0 0 3mm; }
h2 { font-size: 20pt; margin: 0 0 2mm; }
p, li { font-size: 12pt; line-height: 1.45; margin: 1.5mm 0; }
.idea { font-size: 12.5pt; }
.map { flex: 1; min-height: 0; display: flex; justify-content: center;
       align-items: center; }
.map img { max-width: 100%; max-height: 100%; }
.box { border: 1.5px solid #111; border-radius: 4mm; padding: 3mm 5mm;
       margin-top: 3mm; }
.box p, .box li { font-size: 11.5pt; margin: 1mm 0; }
.center { text-align: center; }
.line { display: inline-block; border-bottom: 1.5px solid #111;
        width: 100mm; height: 1em; vertical-align: bottom; }
.footer { font-size: 9pt; color: #444; margin-top: auto; }
.keyrow { display: flex; gap: 4mm; margin-top: 2mm; }
.swatch { flex: 1; border: 1.5px solid #111; border-radius: 2mm;
          padding: 2mm 3mm; font-size: 11pt; }
.swatch span { display: inline-block; width: 12mm; height: 6mm;
               border: 1.5px solid #111; vertical-align: middle;
               margin-right: 2mm; }
.frame { flex: 1; border: 2px solid #111; border-radius: 3mm;
         position: relative; margin-top: 3mm; }
.frame img { position: absolute; top: 4mm; right: 4mm; width: 30mm; }
.ownkey { position: absolute; bottom: 4mm; left: 4mm; width: 70mm;
          border: 1.5px solid #111; border-radius: 2mm; padding: 2mm 3mm;
          background: #fff; }
.ownkey p { margin: 0 0 2mm; font-weight: bold; font-size: 11pt; }
.ownkey div { border-bottom: 1px solid #111; height: 7mm; }
.scale img { width: 160mm; height: 160mm; }
"""


def page(title, idea, image, task, extra=""):
    return f"""
    <div class='page'>
      <h2>{title}</h2>
      <p class='idea'>{idea}</p>
      <div class='map'><img src='{image}'></div>
      {extra}
      <div class='box'><p><b>Your task:</b> {task}</p></div>
    </div>"""


def build_pages():
    pages = []

    pages.append(f"""
    <div class='page center'>
      <h1 style='margin-top:6mm'>My Map Skills<br>Colouring Book</h1>
      <p>Colour a treasure island, a town and a park,<br>and learn to read
      maps like a mapmaker</p>
      <div class='map'><img src='{draw_cover()}'></div>
      <p style='font-size:16pt;margin-top:6mm'>This book belongs to
      <span class='line'></span></p>
      <p class='footer'>Mapping with Kids</p>
    </div>""")

    pages.append("""
    <div class='page'>
      <h2>How to use this book</h2>
      <p>A map is a picture of a place, drawn from above. Every place in
      this book is made up, so you can colour it any way you like.</p>
      <div class='box'>
        <p><b>Each page teaches one map idea.</b> Read the idea at the top,
        colour the map, then try the task at the bottom.</p>
        <p><b>Sea is blue.</b> On every map, colour the sea and the rivers
        blue. Mapmakers all over the world do this.</p>
        <p><b>You will need:</b> colour pencils or crayons, a pencil and a
        ruler.</p>
        <p><b>Take your time.</b> One page a day is a good pace.</p>
      </div>
      <div class='box'>
        <p><b>Inside this book</b></p>
        <ol>
          <li>The compass rose</li>
          <li>Map symbols</li>
          <li>Bird's-eye view</li>
          <li>Treasure Island</li>
          <li>Grid squares</li>
          <li>Hills and contour lines</li>
          <li>Where does the rain go?</li>
          <li>A town map</li>
          <li>Scale: how far is it?</li>
          <li>Draw your own map</li>
          <li>Map words</li>
        </ol>
      </div>
      <p class='footer'>Answers for grown-ups are on the last page.</p>
    </div>""")

    pages.append(page(
        "1. The compass rose",
        "A compass rose shows the four main directions: <b>North, East, South "
        "and West</b>. North is done for you. Going clockwise, the others are "
        "East, South and West.",
        draw_compass_page(),
        "Write E, S and W in the empty circles, then colour the compass rose. "
        "Which way does the sun rise where you live? (Hint: the sun rises in "
        "the east.)"))

    pages.append(page(
        "2. Map symbols",
        "Maps are too small to show everything as it really looks, so "
        "mapmakers use small pictures called <b>symbols</b>. The <b>key</b> "
        "tells you what each symbol means.",
        draw_key_page(),
        "Colour each symbol. Then, in the space below, make up your own "
        "symbol for your favourite place.",
        "<div class='box' style='height:28mm'><p>My symbol for "
        "<span class='line' style='width:60mm'></span></p></div>"))

    pages.append(page(
        "3. Bird's-eye view",
        "A map shows places from above, the way a bird sees them. From the "
        "side a tree looks tall; from above it looks like a round blob.",
        draw_birds_eye_page(),
        "In each dashed box, draw the thing as a bird would see it from "
        "above. Then draw your bed from above on the back of this page."))

    pages.append(page(
        "4. Treasure Island",
        "Use the key on page 2 to colour the island: trees green, the "
        "lighthouse red and white, the well grey, the bridge brown, and the "
        "sea, rivers and lake blue.",
        draw_treasure_page(),
        "Follow the dotted path. Start at the <b>lighthouse</b>. Walk "
        "<b>north</b> to the well. Walk <b>east</b> to the bridge. Walk "
        "<b>north-east</b> to the biggest tree. The treasure is a few steps "
        "<b>south</b> of the tree. Draw an X there!"))

    lake_sq = grid_square(*LAKE)
    light_sq = grid_square(*LIGHTHOUSE)
    well_sq = grid_square(*WELL)
    bridge_sq = grid_square(*BRIDGE)
    pages.append(page(
        "5. Grid squares",
        "A grid splits a map into squares, so it is easy to tell someone "
        "where to look. Give the <b>letter</b> first (along the top), then "
        "the <b>number</b> (down the side).",
        draw_grid_page(),
        f"Colour square C3 green. What is in square {light_sq}? Which square "
        f"is the lake in? Which square is the bridge in?"))

    pages.append(page(
        "6. Hills and contour lines",
        "A <b>contour line</b> joins places that are the same height above "
        "the sea. Each line here is 50 metres higher than the one before. "
        "Where the lines are close together, the hill is <b>steep</b>.",
        draw_contour_page(),
        "Colour the island using the height key. Which hill is taller? Put "
        "your finger on the steepest side of a hill.",
        """<div class='keyrow'>
          <div class='swatch'><span></span>0 to 100 m: green</div>
          <div class='swatch'><span></span>100 to 200 m: yellow</div>
          <div class='swatch'><span></span>above 200 m: brown</div>
        </div>"""))

    pages.append(page(
        "7. Where does the rain go?",
        "Rain falls on the hills and always flows <b>downhill</b>. Small "
        "streams join into rivers, and rivers carry the water to the sea. "
        "Where water collects in a hollow, a <b>lake</b> forms.",
        draw_rain_page(),
        "Colour the rivers and the lake blue. Draw a raindrop on top of the "
        "tallest hill and trace its way down to the sea. Which river does it "
        "join?"))

    pages.append(page(
        "8. A town map",
        "Town maps show streets, buildings and parks. Street names help you "
        "find your way. The star marks your house.",
        draw_town_page(),
        "Colour the town. Then colour the way from the house with the star "
        "to the school. Which streets did you walk along? How many turns did "
        "you take?"))

    pages.append(f"""
    <div class='page'>
      <h2>9. Scale: how far is it?</h2>
      <p class='idea'>A <b>scale bar</b> tells you how big things really
      are. On this map, <b>1 centimetre on paper is 10 metres</b> in the
      park.</p>
      <div class='map scale'><img src='{draw_scale_page()}'></div>
      <div class='box'><p><b>Your task:</b> Colour the park. Then use a ruler
      and the scale bar: how long is the dotted path from the gate to the
      pond? How wide is the park, from the west fence to the east
      fence?</p>
      <p style='font-size:9.5pt'>Print this page at 100% (actual size) for
      the ruler to work.</p></div>
    </div>""")

    pages.append(f"""
    <div class='page'>
      <h2>10. Draw your own map</h2>
      <p class='idea'>Now you are the mapmaker. Draw a map of your room, your
      street, or a made-up island. Add symbols, and explain them in the
      key. If you draw a real place, do not write your address or your
      school's name, and keep the map at home.</p>
      <div class='frame'>
        <img src='{draw_own_map_page()}'>
        <div class='ownkey'><p>Key</p><div></div><div></div><div></div>
        <div></div><div></div></div>
      </div>
      <p>My map is called <span class='line'></span></p>
    </div>""")

    pages.append(page(
        "11. Map words",
        "You have learned lots of map words. Can you remember what each one "
        "means?",
        draw_words_page(),
        "Draw a line from each word to its picture. Then colour the "
        "pictures."))

    pages.append(f"""
    <div class='page'>
      <h2>About this book</h2>
      <p>This colouring book is part of <b>Mapping with Kids</b>: hands-on
      courses and activities in maps, satellites and code for children.</p>
      <p>More free activities and courses:<br>
      <b>soniadas123.github.io/mapping-with-kids</b></p>
      <p>Questions or ideas? Write to <b>sonia.geoai@gmail.com</b></p>
      <p>All the places in this book are made up. The island's hills,
      contour lines and rivers were drawn by a computer from one height map,
      so the rivers really do flow downhill.</p>
      <div class='box'>
        <p><b>Answers for grown-ups</b></p>
        <ul>
          <li>Compass rose: E is on the right, S at the bottom, W on the
          left.</li>
          <li>Grid squares: square {light_sq} has the lighthouse. The lake is
          in {lake_sq}. The bridge is in {bridge_sq}. (The well is in
          {well_sq}.)</li>
          <li>Hills: the western hill is taller, at about
          {peak_height(*PEAKS[0])} m. The eastern hill is about
          {peak_height(*PEAKS[1])} m.</li>
          <li>Scale: the path from the gate to the pond is 80 m. The park is
          140 m wide.</li>
          <li>Map words: {word_answers()}.</li>
        </ul>
      </div>
      <p class='footer'>Free to print and share for personal and classroom
      use.</p>
    </div>""")
    return pages


def main():
    BUILD.mkdir(exist_ok=True)
    pages = build_pages()
    HTML.write_text(
        "<!DOCTYPE html><html><head><meta charset='utf-8'>"
        "<title>Map Skills Colouring Book</title>"
        f"<style>{CSS}</style></head><body>{''.join(pages)}</body></html>",
        encoding="utf-8")
    # The cover island doubles as the picture on the website page
    COVER_SVG.write_bytes((BUILD / "cover.svg").read_bytes())
    PDF.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([EDGE, "--headless", "--disable-gpu",
                    "--no-pdf-header-footer", f"--print-to-pdf={PDF}",
                    HTML.resolve().as_uri()], check=True)
    print(f"Wrote {PDF}")
    print("Grid answers: lighthouse", grid_square(*LIGHTHOUSE), "lake",
          grid_square(*LAKE), "bridge", grid_square(*BRIDGE))


if __name__ == "__main__":
    main()
