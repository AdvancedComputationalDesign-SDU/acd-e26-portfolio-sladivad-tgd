#! python 3
# Generate Panels | Grasshopper Python 3
#
# Suggested inputs from A3
#   surface            — the reference roof to panelize.
#   u_count, v_count   — starting panel counts in the two surface directions.
#   pass_limit, fit_tolerance — controls if you reuse A3 refinement.
# Optional input when support locations guide the layout
#   contact_points     — verified support ends you want the layout to respond to.
# Outputs
#   panel_surfaces     — the panels of the final layout.
#   panel_errors       — optional panel-fit measurements in model units.
#   attachment_targets — optional panel-edge curves or shared vertex points for supports.
#
# TODO Panelize your canopy surface and choose which geometry to share.

#! python 3
"""Surface to Panels. Paste into a Grasshopper Python 3 Script component.

Inputs: surface, u_count, v_count, pass_limit, fit_tolerance.
Outputs: panel_surfaces and panel_errors. Keep out for the summary.
"""
import rhinoscriptsyntax as rs

def build_layout(surface_id, grid):
    """Sample the reference surface, build the quad panels, and measure fit.

    Inputs: the reference surface ID and a grid with sorted 'u' and 'v' lists.
    Return: {'grid': grid, 'panels': panels}. Each panel record has 'i', 'j',
    'surface_id', 'area', and 'gap'. Here i and j locate the U and V intervals,
    area is the panel surface area, and gap is the sampled fit distance.
    """
    u_domain = rs.SurfaceDomain(surface_id, 0)
    v_domain = rs.SurfaceDomain(surface_id, 1)

    # Maped normalized [0, 1] grid coordinates to the UV domain of the surface
    u_params = []
    for i in range(len(grid["u"])):
        t = grid["u"][i]
        u_value = u_domain[0] + t * (u_domain[1] - u_domain[0])
        u_params.append(u_value)

    v_params = []
    for j in range(len(grid["v"])): # no -1 in these as we want all 4 points/params and not just the intervals
        t = grid["v"][j]
        v_val = v_domain[0] + t * (v_domain[1] - v_domain[0])
        v_params.append(v_val)
    
    pts = []
    for i in range(len(u_params)):
        for j in range(len(v_params)):
            p00 = rs.EvaluateSurface(surface_id, u_params[i], v_params[j])
            pts.append({
                "i": i,
                "j": j, 
                "pt_id": rs.AddPoint(p00)
                })

 

    
    panels = [] # Evaluation of each frames nodes in clockwise order. then create quad
    for i in range(len(u_params)-1): # len is used as range needs an integer to create the needed index not a coordinate value. range creates these by stepping through 0, 1, ... n where n is the stopping value (integer) this is what is made from len(u_params)-1.
        for j in range(len(v_params) - 1):
            p00 = rs.EvaluateSurface(surface_id, u_params[i], v_params[j])
            p01 = rs.EvaluateSurface(surface_id, u_params[i], v_params[j+1])
            p11 = rs.EvaluateSurface(surface_id, u_params[i+1], v_params[j+1])
            p10 = rs.EvaluateSurface(surface_id, u_params[i+1], v_params[j])

            quad_id = rs.AddSrfPt([p00, p01, p11, p10])

            # Deviation and area meassured
            centroid_data = rs.SurfaceAreaCentroid(quad_id)
            area_data = rs.SurfaceArea(quad_id)
            
            if area_data: # making sure a valid area exists before reading it and if not replaces it with 0.0 to avoid errors that could cause the script to crash.
                area = area_data[0]
            else:
                area = 0.0
            
            gap_FsFc = 0.0
            if centroid_data:
                centroid = centroid_data[0]
                uv_closest = rs.SurfaceClosestPoint(surface_id, centroid)
                pt_on_ref = rs.EvaluateSurface(surface_id, uv_closest[0], uv_closest[1])
                gap_FsFc = rs.Distance(centroid, pt_on_ref)
            
            # Due to massive twisting of the planes making them non planar this check is implimented (distance from 4th corner to plane of first 3)
            twist_error = 0.0
            plane = rs.PlaneFromPoints(p00, p01, p10)
            if plane:
                twist_error = rs.DistanceToPlane(plane, p11)

            # Worst error used
            combined_error = max(gap_FsFc, twist_error)

            panels.append({
                "i": i,
                "j": j,
                "surface_id": quad_id,
                "area": area,
                "gap": combined_error,
            })

    return {"grid": grid, "panels": panels, "pts": pts}


def score_strip(panels, fit_tolerance):
    """Return one score from a strip's panel gaps, areas, and fit tolerance.

    A higher score means the strip should be refined first.
    """
    total_panel_score = 0.0

    for panel in panels:
        if panel["gap"] > fit_tolerance: # to make sure the score is only incresed if gap is over tolerance
            over_tolerance = panel["gap"] - fit_tolerance
            local_panel_score = over_tolerance * panel["area"] # multiplication by area is chosen to prioritize the most visually significant panel. This avoids verry small highly curved panels, that are far less significant for the visual expression of the surface, taking priority.
            total_panel_score = total_panel_score + local_panel_score

    return total_panel_score


def insert_division(layout, fit_tolerance):
    """Group panels by U and V interval and choose one strip using score_strip.

    Return a new grid with one value inserted in U or V, or None if there is
    no strip to refine. Keep existing values and endpoints.
    """
    grid = layout["grid"]
    panels = layout["panels"]

    # Created empty lists for each u (column) and v (row) in dictionaries "u_strips{}" and "v_strips{}". keys (1, 2, ..., n) and empty lists [] are then assigned by for loop.
    u_strips = {}
    for i in range(len(grid["u"]) - 1):
        u_strips[i] = []

    v_strips = {}
    for j in range(len(grid["v"]) - 1):
        v_strips[j] = []
    
    # Panels sorted into maching dictionary
    for panel in panels:
        u_index = panel["i"]
        v_index = panel["j"]
        u_strips[u_index].append(panel)
        v_strips[v_index].append(panel)
    
    # Set up empty parameters before checking the strips "u" and "v". best_score = 0.0 is set as the minimum to beat as 0.0 indicates no difference between the two surfaces when taking tolerance into account.
    best_score = 0.0 
    best_axis = None
    best_index = None

    # Checked all U strips to find best scoring strip and return its index and score.
    for i in u_strips:
        strip_panels = u_strips[i]
        score = score_strip(strip_panels, fit_tolerance)
        if score > best_score:
            best_score = score
            best_axis = "u"
            best_index = i
    
    # Same for V strips
    for j in v_strips:
        strip_panels = v_strips[j]
        score = score_strip(strip_panels, fit_tolerance)
        if score > best_score:
            best_score = score
            best_axis = "v"
            best_index = j
    
    # In case of perfect fit, to tolerance, returns none.
    if best_axis is None:
        return None
    
    # New list for u and v created to avoid using old lists.
    new_u = list(grid["u"])
    new_v = list(grid["v"])

    if best_axis == "u": # checked for best fitting direction for insetion of extra point
        left_u = new_u[best_index]
        right_u = new_u[best_index + 1]
        midpoint = (left_u + right_u) / 2.0
        new_u.insert(best_index + 1, midpoint)
    else:
        bottom_v = new_v[best_index]
        top_v = new_v[best_index + 1]
        midpoint = (bottom_v + top_v) / 2.0
        new_v.insert(best_index + 1, midpoint)

    return {"u": new_u, "v": new_v}
        


panels_u, panels_v = int(u_count), int(v_count)
grid = {
    "u": [i / panels_u for i in range(panels_u + 1)],
    "v": [j / panels_v for j in range(panels_v + 1)],
}

panel_surfaces, panel_errors = [], []
passes_completed = 0

try:
    layout = build_layout(surface, grid)
    for _ in range(int(pass_limit)):
        if all(panel["gap"] <= fit_tolerance for panel in layout["panels"]):
            break
        new_grid = insert_division(layout, fit_tolerance)
        if new_grid is None:
            break
        layout = build_layout(surface, new_grid)
        passes_completed += 1
except NotImplementedError as error:
    print(error)
else:
    panel_surfaces = [panel["surface_id"] for panel in layout["panels"]]
    panel_errors = [panel["gap"] for panel in layout["panels"]]
    attachment_targets = [item["pt_id"] for item in layout["pts"]]
    over_tolerance = sum(gap > fit_tolerance for gap in panel_errors)
    print(f"Passes completed: {passes_completed}")
    print(f"Quads: {len(panel_surfaces)} | Over tolerance: {over_tolerance}")
    print(f"Largest sampled gap: {max(panel_errors):.4f}")
