#! python 3
#r: numpy
import numpy as np
import rhinoscriptsyntax as rs
"""Heightmap to Surface. Paste into a Grasshopper Python 3 Script component.

Inputs: width, depth, uv_spacing, height_scale.
Outputs: surface and lifted_points. Keep out for messages.
"""

def build_surface(width, depth, uv_spacing, height_scale):
    width = int(width)
    depth = int(depth)

    u_amount = max (2, int(round(width/uv_spacing))+1) #rounded to make sure we dont get fractional points this could have been left out as int trunkates if neded but by rounding first we make sure that it is rounded in the right direction. additionally max is introduced to make sure enough points are created for the quad to be made this being 2.
    v_amount = max (2, int(round(depth/uv_spacing))+1)

    x_coords = np.linspace(0, width, u_amount)
    y_coords = np.linspace(0, depth, v_amount)

    x, y = np.meshgrid(x_coords, y_coords, indexing="ij") #index ij used to make arrays mach up with what rhino expects (normaly this function returns(v_amount, u_amount). Adding indexing="ij" changes it to (u_amount, v_amount) wich is how rhino expects it to be. This is important for the next step where we create the points and surface.)
    z = (np.sin((x - 0.5)**4 - (y - 0.5)**2)+1) * height_scale
    
    
    lifted_point_ids = []
    for i in range(u_amount):
        for j in range(v_amount):
            point_id = rs.AddPoint(float(x[i, j]), float(y[i, j]), float(z[i, j])) # converting numpy floats into python floats prevents pype issues from becomming problematic when passing the coordinates into rs.AddPoint()
            lifted_point_ids.append(point_id)
    
    surface = rs.AddSrfPtGrid((u_amount, v_amount), lifted_point_ids)

    return {
        "surface": surface,
        "lifted_points": lifted_point_ids,
    }
    """Generate the height field, lift the XY grid, and interpolate a surface.

    Inputs: footprint dimensions, source point spacing in model units, and
    height scale. Return one dictionary with 'surface' (the NURBS surface ID)
    and 'lifted_points' (the Rhino point IDs for the lifted grid).
    """
   
surface, lifted_points = None, []
try:
    result = build_surface(width, depth, uv_spacing, height_scale)
except NotImplementedError as error:
    print(error)
else:
    surface = result["surface"]
    lifted_points = result["lifted_points"]
