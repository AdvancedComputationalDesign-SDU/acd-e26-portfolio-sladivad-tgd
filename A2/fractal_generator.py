##Assignment 2: Recursive Spatial Systems with Shapely.


from pathlib import Path
import json
import math
import random
from PIL import Image, ImageDraw
import matplotlib.colors as MC

import matplotlib.pyplot as plt
from shapely.affinity import rotate, translate
from shapely.geometry import LineString, Point


def growth_rule(start_point, angle, length, target, strength): # Here targets in tople are used for atractor point. I at first couldent understand why the way shown in class didnt work (target.x) but I found out that it was becuse it would then have been treated as a point wich showed an error.
    dx = target[0] - start_point[0]
    dy = target[1] - start_point[1]
    if strength == 0 or (dx == 0 and dy == 0):
        return angle, length

    bearing = math.degrees(math.atan2(dy, dx))
    turn = (bearing - angle + 180) % 360 - 180
    length_modifier = abs((bearing + 180 - angle) % 360 - 180) / 180 + 1
    return angle + strength * turn, length * length_modifier



def growth_rule_1(angle, length, angle_change, length_change, rng): #Rng used to slightly skew the resulting branches
    angle_offset = rng.uniform(-angle_change, angle_change)
    length_factor = 1.0 + rng.uniform(-length_change, length_change)
    return angle + angle_offset, length * length_factor

def lines_colide(candidate: LineString, existing_lines: list[LineString]): # returns true if the candidate crosses a prior candidate so we can see if there is any self intersections going on and prune the ones that would happen.
    base_point = Point(candidate.coords[0])
    for line in existing_lines:
        if candidate.intersects(line):
            hit = candidate.intersection(line) # problems arose as they overlap in the startpoints if the approach from the examples are used. As thus it is important to exclude the basepoint from the intersection test.
            if not hit.equals(base_point):
                return True
    return False

def accept_segment(candidate, depth, params, scene, existing_lines):
    if params.get("influence_b_on"):
        if lines_colide(candidate, existing_lines): #colission check with itself
            return False
        
    return True


def endpoint(start_point, angle, length):
    """Return an XY tuple using Shapely rotation and translation (degrees)."""
    step = rotate(Point(length, 0), angle, origin=(0, 0))
    return translate(step, xoff=start_point[0], yoff=start_point[1]).coords[0]


def generate_fractal(start_point, angle, length, depth, params, rng, scene, existing_lines, branch_factor=0.8, angle_rule=20.0, length_rule=0.2): # here permanent settings are loaded as they dont change through the recursion
    max_depth = params["max_depth"]
    target = params.get("target")
    strength = params.get("strength", 0.0)
    branch_angle = params["branch_angle"]
    branch_angle_2 = params["branch_angle_2"]

    if depth > max_depth or length < 0.5:
        return []

    if target is not None and params.get("influence_a_on"):
        angle, length = growth_rule(start_point, angle, length, target, strength)

    end = endpoint(start_point, angle, length)
    candidate = LineString([start_point, end])

    if not accept_segment(candidate, depth, params, scene, existing_lines): # if the boolean output of accept_segment is false we want the resulting geometry to be pruned ind this loop so that it doesent probogate
        return []

    existing_lines.append(candidate)

    records = [{"geometry": candidate, "depth": depth}]

    if depth == max_depth:
        return records


    for turn in (branch_angle, -branch_angle, branch_angle_2, -branch_angle_2):
        child_angle = angle + turn
        child_length = length * branch_factor
        child_angle, child_length = growth_rule_1(child_angle, child_length, angle_rule, length_rule, rng)
        child_lines = generate_fractal(end, child_angle, child_length, depth + 1, params, rng, scene, existing_lines, branch_factor, angle_rule, length_rule)
        records.extend(child_lines)

    return records
  


def build_design(params, scene): # gets all the non static variables for initialization. this makes sure that the recursive functions dont get overwritten as they go
    rng = random.Random(params["seed"])
    existing_lines_initial = [] #used to define initial state of this single run. This should always be empty as there should be no existing lines before first itteration
    return generate_fractal(start_point=params["start_point"], angle=params["angle"], length=params["length"], depth=0, params=params, scene=scene, rng=rng, existing_lines=existing_lines_initial)


def draw_result(ax, records, scene): # draws the ilustration with linewidths and colors scaling to depth
    max_depth = 1
    for temp_depth in records:
        if temp_depth["depth"] > max_depth:
            max_depth = temp_depth["depth"]
    cmap = MC.LinearSegmentedColormap.from_list("colors_in_orange_spectrum", ["#4a2c18", "#c85a17", "#ffa726"])

    for record in records:
        depth = record["depth"]
        ratio = depth / max_depth

        width = 4.0 * (1.0 - ratio) + 0.6
        color = cmap(ratio)

        x, y = record["geometry"].xy
        ax.plot(x, y, color=color, linewidth=width, solid_capstyle="round")


    for name, geo in scene.items():
        if geo.geom_type == "Point":
            ax.plot(geo.x, geo.y, marker="o", markersize=8, color="#008080", label=name)
    ax.set_aspect("equal", adjustable="box")
    ax.axis("off")

def save_png_pil(png_path, records, scene, size=1080, padding=60):
    """Render records and scene directly to a PNG using Pillow (bypasses broken Matplotlib DLL).""" #this is ai directed as my matplotlib ceeps not letting me create the pictures
    img = Image.new("RGB", (size, size), "white")
    draw = ImageDraw.Draw(img)

    # Collect all coordinates to auto-fit and center the tree with equal aspect ratio
    xs, ys = [], []
    for r in records:
        gx, gy = r["geometry"].xy
        xs.extend(gx)
        ys.extend(gy)
    for geo in scene.values():
        if geo.geom_type == "Point":
            xs.append(geo.x)
            ys.append(geo.y)

    if not xs:
        img.save(png_path)
        return

    min_x, max_x = min(xs), max(xs)
    min_y, max_y = min(ys), max(ys)
    span = max(max_x - min_x, max_y - min_y, 1e-6)
    scale = (size - 2 * padding) / span

    # Center the tree inside the square canvas
    offset_x = (size - (max_x - min_x) * scale) / 2.0
    offset_y = (size - (max_y - min_y) * scale) / 2.0

    def to_px(x, y):
        px = (x - min_x) * scale + offset_x
        py = size - ((y - min_y) * scale + offset_y)  # Flip Y so +Y points up
        return (px, py)

    max_depth = max((r["depth"] for r in records), default=1) or 1

    # Interpolate #4a2c18 -> #c85a17 -> #ffa726
    c0, c1, c2 = (74, 44, 24), (200, 90, 23), (255, 167, 38)
    for record in records:
        ratio = record["depth"] / max_depth
        if ratio < 0.5:
            t = ratio * 2.0
            rgb = tuple(int(c0[i] + (c1[i] - c0[i]) * t) for i in range(3))
        else:
            t = (ratio - 0.5) * 2.0
            rgb = tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(3))

        width = max(1, int(round((4.0 * (1.0 - ratio) + 0.6) * 1.8)))
        coords = list(record["geometry"].coords)
        p1, p2 = to_px(*coords[0]), to_px(*coords[1])
        draw.line([p1, p2], fill=rgb, width=width)

    # Draw attractor point(s) in teal (#008080)
    for geo in scene.values():
        if geo.geom_type == "Point":
            cx, cy = to_px(geo.x, geo.y)
            r = 8
            draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(0, 128, 128))

    img.save(png_path) #end of helper section

def main():
    params = {
        "start_point": (0.0, 0.0),
        "angle": 90.0,
        "length": 40.0,
        "max_depth": 5,
        "seed": 17,
        "influence_a_on": True,
        "influence_b_on": True,
        "branch_angle": 45,
        "branch_angle_2": 15,
        "strength":0.1,
        "target":(50.0, 100.0)

        
    }
    scene = {}
    if params["influence_a_on"]:
        scene["attractor"] = Point(params["target"]) #to get the atractor point only when influence a is on
    
    
    try:
        records = build_design(params, scene)
    except NotImplementedError as error:
        print(error)
        print("Complete the generating TODOs before exporting the four study cases.")
        return None
    #fig, ax = plt.subplots(figsize=(6, 6))
    #draw_result(ax, records, scene)
    output_dir = Path(__file__).resolve().parent / "images"
    output_dir.mkdir(exist_ok=True)
    png_path = output_dir / "starter_tree_3.png"
    #fig.savefig(output_dir / "starter_tree.png", dpi=180,
    #            bbox_inches="tight", pad_inches=0.1)
    save_png_pil(png_path, records, scene) #same workaround as above
    print("Saved PNG to:",  png_path)
    metadata = {
        "parameters": params,
        "scene_wkt": {name: geometry.wkt for name, geometry in scene.items()},
        "segments": len(records),
        "status": "Record your implemented recursive rules and the active influences for this output.",
    }
    (output_dir / "starter_tree.json").write_text(
        json.dumps(metadata, indent=2) + "\n", encoding="utf-8")
    print(metadata)
    plt.show()
    plt.close(fig)


if __name__ == "__main__":
    main()