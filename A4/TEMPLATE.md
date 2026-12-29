# Assignment 4: Parametric Structural Canopy Documentation

## Table of Contents

- [Pseudo-Code](#pseudo-code)
- [Technical Explanation](#technical-explanation)
- [Design Variations](#design-variations)
- [Challenges and Solutions](#challenges-and-solutions)
  - [Development Record](#development-record)
- [References and AI Acknowledgments](#references-and-ai-acknowledgments)
  - [AI Assistance Record](#ai-assistance-record)

---

## Pseudo-Code







*(Provide detailed pseudo-code explaining the logic of your program. Outline your components for heightmap generation, recursive geometry and tessellation, and how they contribute to the final structural canopy.)*

Begin with a short overview of the Grasshopper definition. Which components exchange geometry, and how do your connections serve the design? Sketch the wires or annotate a screenshot if helpful.

For each component, name its matching `.py` file and record its **description**, **inputs**, **outputs** and **assumptions**, then write your own **pseudo-code**. Add a block for any other component you used.

#### Generate Surface

Component 1 (Generate surface):
inputs (width (value slider), depth (value slider) uv_spacing (value slider), height_scale (value slider))

Outputs (surface (to Generate Supports and Generate Panels), lifted_points)

compute point counts u_amount, v_amount from width, depth, and uv_spacing
create 2D coordinate arrays X, Y with np.meshgrid(..., indexing="ij")
evaluate bounded height field Z = sin((X - 0.5)^4 - (Y - 0.5)^2) * height_scale
for each (i, j) in grid:
    create Rhino point at (X[i, j], Y[i, j], Z[i, j])
interpolate NURBS reference surface with rs.AddSrfPtGrid((u_amount, v_amount), points)

#### Generate Supports

Component 2 (Generate surface):
Inputs (surface (from Generate Surface), u_count (value slider), v_count (value slider), fit_tolerance (value slider))

Outputs (Out (to panel), panel_surfaces (to visualizer), panel_errors (to visualizer), attachment_targets (to Generate Panels))

map normalized grid["u"] and grid["v"] onto actual surface UV domains
for each cell (i, j) between adjacent UV parameters:
    evaluate four corners p00, p01, p11, p10 on reference surface
    build NURBS quad with rs.AddSrfPt([p00, p01, p11, p10])
    compute panel area with rs.SurfaceArea and centroid with rs.SurfaceAreaCentroid
    project centroid onto reference surface and measure distance (gap_FsFc)
    fit plane through (p00, p01, p10) with rs.PlaneFromPoints and measure distance to p11 (twist_error)
    combine errors using combined_error = max(gap_FsFc, twist_error)
    store record {'i', 'j', 'surface_id', 'area', 'gap'} using combined_error as 'gap'
for each cell (i, j) between adjacent UV parameters:
    evaluate corner p00 and send coordinates to attachment_points
loop up to pass_limit times:
 if all panels have gap <= fit_tolerance:
        stop loop
  group panels into U-column strips (by i) and V-row strips (by j)
  score every strip using score_strip (sum of (gap - fit_tolerance) * area for failing panels)
  select the single strip (U or V) with the highest positive score
  if no strip scores > 0:
        stop loop
    insert the midpoint of the winning interval into grid["u"] or grid["v"]
    rebuild layout with build_layout(surface, new_grid)

#### Generate Panels

Component 3 (Generate supports):
Inputs (surface (from Generate Surface), roots (from Rhino points), length (value slider), angle (value slider), max_depth (value slider), seed (value slider), attachment_targets (from Generate Surface), decay (value slider))

Outputs (support_curves, contact_points)

random seed and decay pulled form input (defult 17) and (0.85)
normalization of roots and attachment_targets into list format

for each root_pt in roots:
   created vertical support tree (0, 0, 1)
   call tree.grow(root, surface, attachment_targets, decay)
      if max_depth =< node.depth:
         stop loop
      compute decayed length: spep_len * (decay ** node.depth)
      split_count set =1 if node.depth == 0 else set =2
      pick random base bearing (0-360 degrees) for tilt direction
      calculate guide_direction using node.stear(surface, step_len, attachment_targets):
         locate closest_target_point in attachment_targets, if unable too use closest point on surface
         pull vector towards target with weight internaly set to range approximately (0.45 to 1)
         blend with previous vector and unitize
      for each branch i in split_count == 1:
         use guide_direction
      else:
      rotate bearing and angle by random: 
      base_bearing + i * 180.0 + random.uniform(-30.0, 30.0)
      self.branch_angle * random.uniform(0.8, 1.2)
      unitize and check if z value > .20 if so set == 0.20
      cerate candidate_point
      evaluate closest_target_point from node.point and candidate_point
      if dist_to_target <= step_length * 0.65 or z val of candidate_pt >= target.pt z val:
         snap node to target
         Store and append to Branch
      else:
         if dist_to_target > step_length + prev_dist:
            skip
         create child node in candidate_pt and increment depth by 1
         store Branch(node, child) and loop call for tree.grow(child, surface, attachment_targets, decay)
for tree in trees:
   convert branch segments over minimum length 1e-6 to line segments
   collect roof contact points.


Makes use of 3 classes:
Node
Branch
Support_tree


---

## Technical Explanation

*(Provide a concise explanation of your code. Discuss how your approach generates the final structural canopy and the mathematical principles involved.)*

1. **Heightmap Generation**
   the heightmap is computed by building 2 linspaces (x and y) and combined into meshgrid with np.meshgrid. The elevation is computed using a single vector expression based on both x and y possition and height_scale:
   "z = (np.sin((x - 0.5)**4 - (y - 0.5)**2)+1) * height_scale"

   x and y have bounds set by width and depth, while uv_spacing controlls sampeling distance. Hight scale controlls the amplitude.

2. **Point Grid Creation**
   calculates the number of sample points along each axis evenly making sure there is at least 2 using:
   "np.linspace(0, depth, v_amount)" and "max(2, int(round(dimension / uv_spacing)) + 1)"

   Matrix indexing is changed to fir Rhino by injecting "indexing=ij" into np.meshgrid, making arrays be in (u_amount, v_amount) in stead of the opposite

3. **Point Grid Manipulation**
   np.sin converts all values to wave paterns between 1 and -1 and adding 1 makes sure all points are 0 or above resulting in an above ground geometry
   values are scaled using x[i, j] into rhino model units and converted from numpy floats to python floats

   point corner (0, 0) with height_scale = 2. z value moved from 0 to 1.6272 units
   
4. **Surface Construction**
   Nurbs surface is interpolated using nested i in range(u_amount for j in range(v_amount)): loops to create a flat 1d list of indexes.
   these are used together with dimension tuples (u_amount, v_amount) in rs.AddSrfPtGrid((u_amount, v_amount), lifted_point_ids) creating pointgrid that rhino can interpolate a smooth surface from.

5. **Tessellation**
   Creates 4 corner quad panels (rs.AddSrfPt([p00, p01, p11, p10])) by deskretizing the original surface with respects to the u_count and v_count. Values are normalized and mapped onto surface's u_domain and v_domain and creates corner 4 points for each uv cell.
   refinement loop reshapes the local resolution based on error and panel size:
   2 error metrics are used. one calculates distance from closest point on curve to quad centroid. The other calculates deformation of quads by looking at how far one point in the quad is from being planar with the other 3.the worst of the 2 is chosen.
   all errors are then weighted by quad area to prioritize most visibly deviating panels
   scores are collected in u and v strips and the highest scoring one is devided along that direction.

6. **Support Structure Generation**
  supports begin with supplied ground point from roos
  Support_tree.__init__ creates a node for each root point with a vector (0, 0, 1) and depth = 0 using random seed.

  each branch itteration shortens the step_len making higher branches shorter
  at depth == 0 one segment is created for the trunk but at higher depths each splits in 2 (split_count = 2)
  before the split node.steer angles the base direction toward closest target. each branch is rotated around this steared angle by both a random (juttered) angle and opposing bearing:
  (angle * random.uniform(0.8, 1.2))
  (base_bearing + i * 180° ± 30°)
  after normalization z value is clamped to minimum .20

  stop condition is reached for a branch if max depth is reached or if before advancing the distance to targets or roof is too small, in wich case it snaps to it:
  dist_to_target <= step_len * 0.65 or candidate_pt.Z >= target_pt.Z
  or if the next step results in point that is notably further from target then its parent.

  Tracking one OOP instance (one node at depth 2):
  Node stores its world position (self.point), its growth direction (self.direction), its depth (self.depth = 2) referances to its parent and children nodes and its end condition flag (self.is_contact = False)

  When node.steer is called by grow(), this node finds nearest target_pt and distance by pulling in closest_target_point() and comparing to its internal self.point. it calculates the pull vector in that direction and a attractoin weight (0.45 + 0.55 * max(0.0, 1.0 - dist / (step_len * 4.0))) increasing strength with proximity. it then blends this weighted pull and its self.direction into a new guide_direction.

  In rhino this is seen as the convergance towards corner node points especially seen in last 2 itterations. 

---

## Design Variations

by changing the cngla from 30 to 40 the spread of each branch increases as they now have higher likelyhood of being closest to different nodes on the surface. creating more space filling structures.

Pictures:
![30 degre front view] (images\1x1_0.png)
![40 degree front view] (images\1x1_5.png)
![30 degree perspective] (images\1x1_15.png)
![d0 degree perspective] (images\1x1_15.png)

### Parameter Tables

| Design | Height scale | Grid divisions | Branch length | Depth | Seed | Decay | Angle |
| --- | --- | --- | --- | --- | --- | --- | --- |
| A | 0.5| 6w, 2d, 20u, 8v| 0.2| 10| 17| 0.92 | 30|
| B | 0.5| 6w, 2d, 20u, 8v| 0.2| 10| 17 | 0.92 | 40|

![bottom up view] (images\1x1_0.png)

gap from end to node = 0

---

## Challenges and Solutions

The biggest chalange i had while doing this assignment was fully just wrapping my hed aroud how i could integrate the branching with the agents. for this i went back into the class material and followed the totorial. with this as guide and asking AI for an example of 3d generated trees (even though they were created differently then i needed) helped me try using the OOD framework here. it should be mentined that i also asked the AI to look my kode through for bugs and other things that made no sence.

another problem was trying to get the attachment_targets out. here i refered to the same method as i had used in A3 to sample points at the vertecies of the quads.


### Development Record

- **Intention and prediction:** My prediction for the above mentioned comparrison was that the branches would spred though only to a degree as there is a clamp on the efective angle
for the entire design the prediction was a closeness with the quad surfaces above within a margin of error
- **Meaningful revision:** 
sampeling and using the attachment points in stead of falling back to the original nubs surface made the end connections many times more precise as presission is now not dependant on the panelization error from the surface but end points uses the nodes on the panels directly
- **Checks:** Point corner (0, 0) with height_scale = 2. z value moved from 0 to 1.6272 units wich aligns with the expected value.

Initial quad panels at highly curved sections should show large errors and need devission for better fit, both due to twisting and curvature. the output data component 2 confirmed that subdevissions were neded and implemented in these areas.

Each node instance should progressively bend up towards the target points while dist shrinks. this is also what we see.
- **Study conclusion:** 
as expected angle was influential on the points in wich branches terminate. larger angles generating a wider tree.
Closeness to target panels error was able to be overcome by snapping directly to the points
- **Learning and limitations:** 
the using of OOP to group local states into one class makes more complex spatial logic more modular and readable. eg. in Node (point, direction, depth, is_contact) and (.steer()). In stread of having to balance multible lists each Node independantly evaluates the strength of bending while Branch and Support_tree handle connectivity.
Recursion works best if used with strict stopping criteria souch as max depth (allreaddy known) but also snapping to vertecies and ending when in close proximity

what has yet to be looked into here is inter branch colissions as each branch lacks logic that looks into proximity to other branches. z-hight stopping weirdly with doubely curved surfaces with some inputs. it sometimes overshoots before snapping to vertex and as thus a check for this could be implimented.
---

## References and AI Acknowledgments

Class totoreal 11 and material
external links:
https://developer.rhino3d.com/api/rhinocommon/type/rhino.geometry.vector3d/
https://discourse.mcneel.com/t/convert-surface-to-brep-inside-python-component/75434
https://stackoverflow.com/questions/38467631/whats-object-oriented-programming
https://stackoverflow.com/questions/40718881/rhino-python-code-generation

Gemini AI


### AI Assistance Record
#### Tools and Scope

Gemini AI was used for  debugging and checking if what i was doing was verry off  this affects all included material. Additionally i did ask Gemini to create a version of 3d branching for referance though not using OOP. all sections have been run through to check if something was wrong and corrected

#### Selected Interactions

Input: can (assignment 2 code) be translated into rhino python:
output: shown Non OOP code and:


Key Translations Made

• Geometry types: Replaced shapely.geometry.Point and LineString with Rhino.Geometry.Point3d and Rhino.Geometry.Line.
• Endpoint math: Replaced shapely.affinity.rotate and translate with basic trigonometry (math.cos / math.sin) to build the next Point3d.
• Self-intersection check: Replaced candidate.intersects(line) with rg.Intersect.Intersection.LineLine(candidate, line, tol, True) (setting finiteSegments=True), checking that the hit distance from candidate.From exceeds 1e-6 so shared parent-child nodes are ignored.
• Rhino 7 compatibility: Removed Python 3 type hints (list[LineString]) and f-strings so the script runs cleanly in Rhino 7's IronPython 2.7 as well as Rhino 8.
• Visual styling: Mapped your depth color gradient and stroke weights directly to Rhino ObjectAttributes (ObjectColor and PlotWeight).

What Changed for 3D Space

• Vectors replace 2D angles: start_direction is now a 3D unit vector (0, 0, 1) pointing along +Z instead of angle = 90.0.
• 3D branching (branch_direction_3d): Your 4 child branches now spread in 3D space—two outer branches (branch_angle) sit opposite each other (0° and 180° roll), while the two inner branches (branch_angle_2) sit perpendicular (90° and 270° roll). A phyllotaxis_twist rotates each generation so branches fill a natural 3D canopy rather than stacking in flat planes.
• 3D attractor (growth_rule_3d): Uses Vector3d.VectorAngle and Vector3d.CrossProduct to rotate the branch's 3D heading toward target by strength * angle.
• 3D clearance collision (lines_collide_3d): Because two lines in 3D rarely intersect mathematically at exact zero distance, LineLine checks whether two segments come closer than clearance (e.g., 0.5 units) and prunes branches that crowd each other. 

Learning and use: this was used for referance in combination with the OOP totoreal and food for rhino / stack overflow articles to figure out how i should approach the problem and what should be included.


input: would me doing something simple like this be totally wrong:     pts = []
    for i in range(len(u_params)-1): # len is used as range needs an integer to create the needed index not a coordinate value. range creates these by stepping through 0, 1, ... n where n is the stopping value (integer) this is what is made from len(u_params)-1.
        for j in range(len(v_params) - 1):
            p00 = rs.EvaluateSurface(surface_id, u_params[i], v_params[j])
            pts.append({
                "i": i,
                "j": j,}) in (Assingment 2 code)

It is not totally wrong at all—your logic is on the right track, though it has three small bugs that will prevent Grasshopper from displaying the points or cause you to miss the outer edges of your canopy.

What Needs Fixing in Your Snippet

. You didn't store or convert p00 into a Rhino point: You evaluated p00, but your dictionary only saves "i" and "j". Grasshopper cannot display a Python dictionary as geometry—attachment_targets needs actual Rhino geometry IDs (created with rs.AddPoint(p00)) or Point3d objects.
. len(u_params) - 1 drops the last row and column: When building panels (intervals), you use len - 1 because 4 points define 3 intervals. When collecting corner vertices, len(u_params) - 1 skips the last U edge and last V edge of the canopy. Use range(len(u_params)) and range(len(v_params)) to get all vertices.
. Outputting a flat list of geometry: If you store dictionaries in pts (which is great for keeping track of i, j, and pt inside your code), remember to extract just the geometry IDs when assigning to attachment_targets.

this was used for debugging and figuring out how to impliment the attachment points.