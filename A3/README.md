# Assignment 3: Adaptive Surface Panelization

> Complete this write-up and copy it into `README.md` before submitting. Replace the prompts with your own evidence.

## Run Instructions

Opening the File: 
[Download my Grasshopper definition](adaptive_surface_panelization.gh)
Launch Rhino 8 or later (required for Python 3 and NumPy support), open Grasshopper (_Grasshopper or use button in UI), and load adaptive_panelization.gh via File > Open Document.

Alternatively use github desktop, right click "adaptive_surface_panelization.gh" and click show in explorer, right click "adaptive_surface_panelization.gh" in explorer and open document via Open with > Rhino 8.

How components connect:
Hightmap to surface: Input is 4 sliders containing numeric values. These have names and values as follows: width = 3.0, depth = 2.0, uv_spacing = 1.0, and height_scale = 0.50 (all float vlues).
It builds a 4 × 3 grid of lifted points and outputs the NURBS surface (routed through a Surface parameter container) and lifted_points.

Surface to Panels: Input is surface from "Hightmap to surface" output as well as 4 sliders with numeric values as follows: panels_u = 3 (inputting integer u_count), panels_v = 2 (inputting integer v_count), pass_limit = 3 (also integer), and fit_tolerance = 0.080 (float value). Its panel_surfaces and panel_errors outputs connect downstream to the color-gradient display components (color limit = 0.500), while out prints the pass summary.

Checkpoint settings:
• Starting Grid (3 × 2 coarse layout): Set u_count = 3 and v_count = 2 to initialize grid["u"] = [0.0, 0.3333, 0.6667, 1.0] and grid["v"] = [0.0, 0.5, 1.0].
• Checkpoint 1 — Unrefined Baseline (pass_limit = 0): Set pass_limit = 0 and fit_tolerance = 0.08 (or 0.10). The out panel reports Passes completed: 0, Quads: 6 | Over tolerance: 2, and Largest sampled gap: 0.2000, showing the two high-curvature panels failing tolerance.
• Checkpoint 2 — Adaptive Refinement 1 (pass_limit = 5): Increase pass_limit = 5 while keeping fit_tolerance = 0.08 (or 0.10). The out panel reports Passes completed: 5, Quads: 24 | Over tolerance: 8, and Largest sampled gap: 0.3987.
• Checkpoint 3 — Adaptive Refinement 2 (pass_limit = 15): Increase pass_limit = 15 while keeping fit_tolerance = 0.08 (or 0.10). The loop runs 12 passes and stops early once all panels comply, reporting Passes completed: 12, Quads: 70 | Over tolerance: 0, and Largest sampled gap: 0.0792.

## Algorithm

Component 1 (Heightmap):
compute point counts u_amount, v_amount from width, depth, and uv_spacing
create 2D coordinate arrays X, Y with np.meshgrid(..., indexing="ij")
evaluate bounded height field Z = sin((X - 0.5)^4 - (Y - 0.5)^2) * height_scale
for each (i, j) in grid:
    create Rhino point at (X[i, j], Y[i, j], Z[i, j])
interpolate NURBS reference surface with rs.AddSrfPtGrid((u_amount, v_amount), points)

Component 2 (Panel generation & Fit check):
map normalized grid["u"] and grid["v"] onto actual surface UV domains
for each cell (i, j) between adjacent UV parameters:
    evaluate four corners p00, p01, p11, p10 on reference surface
    build NURBS quad with rs.AddSrfPt([p00, p01, p11, p10])
    compute panel area with rs.SurfaceArea and centroid with rs.SurfaceAreaCentroid
    project centroid onto reference surface and measure distance (gap_FsFc)
    fit plane through (p00, p01, p10) with rs.PlaneFromPoints and measure distance to p11 (twist_error)
    combine errors using combined_error = max(gap_FsFc, twist_error)
    store record {'i', 'j', 'surface_id', 'area', 'gap'} using combined_error as 'gap'

Component 2 (Strip Scoring & Adaptive Selection Loop):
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

## Settings

| Setting | Value |
| --- | --- |
| Height field, amplitude and XY footprint |Z = \sin\left((X - 0.5)^4 - (Y - 0.5)^2\right) \times 0.50; amplitude height_scale = 0.50 (bounded in [-0.50, +0.50]); XY footprint width = 3.0 × depth = 2.0 model units |
| Source point spacing and resulting sample counts |uv_spacing = 1.0 model unit; u_amount = 4 points (0.0 to 3.0) and v_amount = 3 points (0.0 to 2.0), producing 4 × 3 = 12 lifted grid points |
| Starting U and V quad counts for each run |panels_u = 3 (u_count) and panels_v = 2 (v_count), giving 3 × 2 = 6 initial quads (u =, v =) across both pass_limit = 0 (baseline) and pass_limit = 3 (refined) |
| Fit tolerance (model units) |fit_tolerance = 0.080 model units |
| Grasshopper gradient bounds |Lower bound 0.0 (passing/low error) to upper bound color limit = 0.500 model units (panel_errors mapped onto the Gradient component) |
| Strip ranking and tie-break |Ranked by area-weighted excess gap sum(gap - fit_tolerance)*area for panels exceeding tolerance; ties broken by strict > comparison in iteration order (U-strips i = 0..n-1 checked first, then V-strips j = 0..m-1) |

## Comparison

1*1 starting grid:

| Pass limit | Passes completed | Quad count | Panels over tolerance | Largest sampled gap |
| --- | --- | --- | --- | --- |
| 0 | 0 | 1 | 1 | 0.5070 |
| 5 | 5 | 12 | 6 | 0.4802 |
| 15 | 15 | 72 | 0 | 0.0728 |

Pictures:
color range:
Green=good fit, Red=bad fit (=>0.5)
Edges:
White=no change from last picture, Black=new

![0 passes](images\1x1_1.png)
![5 passes](images\1x1_5.png)
![15 passes](images\1x1_15.png)

3*2 starting grid:

| Pass limit | Passes completed | Quad count | Panels over tolerance | Largest sampled gap |
| --- | --- | --- | --- | --- |
| 0 | 0 | 6 | 4 | 0.9212 |
| 5 | 5 | 24 | 8 | 0.3987 |
| 15 | 12 | 70 | 0 | 0.0792 |

Pictures:
color range:
Green=good fit, Red=bad fit (=>0.5)
Edges:
White=no change from last picture, Black=new

![0 passes](images\3x2_1.png)
![5 passes](images\3x2_5.png)
![15 passes](images\3x2_15.png)

3*2 starting grid:

| Pass limit | Passes completed | Quad count | Panels over tolerance | Largest sampled gap |
| --- | --- | --- | --- | --- |
| 0 | 0 | 96 | 5 | 0.2419 |
| 5 | 3 | 130 | 0 | 0.0724 |
| 15 | 3 | 130 | 0 | 0.0724 |

Pictures:
color range:
Green=good fit, Red=bad fit (=>0.5)
Edges:
White=no change from last picture, Black=new

![0 passes](images\12x8_0.png)
![5 passes](images\12x8_5.png)
![15 passes](images\12x8_15.png)

More starting resolution results in a more evenly devided grid while using the adaptive paneling with a lower starting resolution results in more variation localy to globaly. this results in there being more panel resolution in area with more curvature and twisting. therefore if a homogenious expression is wanted then a high starting count is preffered but if optimization for production (not having to calculate and cut as many quads) is prefered starting low and using a lot of passes is preferable.

## Development Record

i expected the initial shape to have quite a bit of dificultcies in areas with local high twisting and curvature.

it was shown early that twisting was not taken into account with my previous approach so introduction of a segment for that was wanted.

## AI Assistance Record

Ai was utalized as bug finding aid and fixing aid, additionally i inquired into the twisting issue and for help with writing run instructions and algorytm short code. all sections have additionally been put through the AI asking werther what id done made scense wherein correction were made if needed. psudo code based on AI created example of how psudocode should be written

### Tools and Scope

Gemini was used for bugfixing in the entire project and asking if code made scence. And for twisting. Psudo code inspired by AI

### Selected Interactions

Request:
Code looks like this right now is it ok or did i mess something up: (pasted code)
Responce:
Everything in build_layout, insert_division, and the bottom section looks great, except for three small bugs inside score_strip that will stop the script from running:

Three Bugs to Fix in score_strip

• 1. Leftover raise NotImplementedError(...). You still have raise NotImplementedError("TODO: score one strip of panels.") right above return total_panel_score, which immediately halts the script and prints the TODO message instead of returning the score.
• 2. Missing total_panel_score addition. You calculated local_panel_score, but forgot to add it to total_panel_score (total_panel_score = total_panel_score + local_panel_score), so total_panel_score stays 0.0.
• 3. Capital "Area" typo (KeyError). You wrote panel["Area"] with a capital A, whereas build_layout stored it with a lowercase "area". Python dictionary keys are case-sensitive.

Decicion:
Removed unneded text and changed capitilication as well as implimented the missing panel section.

Check:
Ran code looked it over if the changes made scence.


Request:
I have a question: the output geometry looks like this is there a reason for the unplanar quads. i dont thing the code handles them as when i set pass_limit to 0 it still shows no deviation (2 pictures and code pasted)

Responce:
ou've spotted a classic geometric subtlety! Both things you're noticing make complete sense once you look at how rs.AddSrfPt builds a surface and how your gap test measures deviation.

1. Why the Quads Are Non-Planar (Twisted)

• Four 3D points rarely sit on a single flat plane. When you sample 4 corners (p00, p01, p11, p10) on a doubly-curved surface, those 4 points almost never lie on the same flat plane—one corner sits slightly higher or lower than the plane defined by the other three.
• rs.AddSrfPt creates a smooth bilinear NURBS patch, not a flat plane. Instead of forcing a flat surface (which isn't geometrically possible through 4 non-coplanar points without twisting), rs.AddSrfPt stretches a smooth degree-1 ruled surface (a hyperbolic paraboloid) between the four straight edges. That slight twist is why you see shaded diagonal highlights across those yellow panels in your second screenshot.

2. Why Those Twisted Panels Show Almost Zero Gap

• Your test only measures the center point (centroid), not the twist. Look closely at the two yellow panels in your second screenshot:
	• On the top-right panel, the top-left and bottom-right corners curve down, while the bottom-left and top-right corners curve up (a saddle shape).
	• Because two opposite corners bend up and the other two bend down by nearly equal amounts, the exact center (centroid) of the twisted quad passes right through the reference surface!
• Why pass_limit = 0 didn't flag them. When pass_limit = 0, your script printed Quads: 6 | Over tolerance: 2—the 4 green panels were the ones whose centroids stayed within your fit_tolerance, while only the 2 yellow panels exceeded your tolerance at their centroids. If one of those twisted panels happened to have a saddle twist where the center hit zero error, the centroid check alone wouldn't see the out-of-plane twist at the corners or mid-edges.

How You Could Also Measure Planarity (If Needed)

If your assignment ever asks you to measure twist / non-planarity in addition to the centroid gap, you can check the distance from the 4th corner (p11) to the plane defined by the first 3 corners (p00, p01, p10):

Decicion:
Since I found the twisting to be potencially problematic i chose to think about the way it soid i could remidy this. As the explaination made scence I implimented a check for if one corner was non planar to the others like it sujested.

Check:
Running code and making sure no unintended problems arrose.


---

## References

Rhino python guides:
https://developer.rhino3d.com/guides/rhinopython/

github guides:
https://librarycarpentry.github.io/lc-python-intro/lists.html

Stack overflow:
https://stackoverflow.com/questions/75163544/calculating-of-tolerance
https://stackoverflow.com/questions/3294889/iterating-over-a-dictionary-using-a-for-loop-getting-keys/3294899#3294899
https://stackoverflow.com/questions/1663807/how-do-i-iterate-through-two-lists-in-parallel

