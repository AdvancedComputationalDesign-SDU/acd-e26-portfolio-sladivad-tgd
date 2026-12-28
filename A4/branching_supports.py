#! python 3
# Generate Supports | Grasshopper Python 3
#
# Suggested inputs
#   surface            — the reference roof.
#   roots              — one or more points where supports begin.
#   length, angle, max_depth, seed — example controls for recursive 3D growth.
#   program_volumes    — optional 3D regions such as a clear entrance or passage.
#   attachment_targets — optional panel-edge curves or shared vertex points.
# Outputs
#   support_curves     — the 3D branches that make up the supports.
#   contact_points     — terminal points with verified contact on the chosen geometry.
#
# TODO Design the recursive growth of your 3D supports and decide where each branch stops.
# Consider how attraction or repulsion could serve the space beneath the canopy.

import rhinoscriptsyntax as rs
import math
import random


def closest_target_point(point, surface, attachment_targets):
    best_pt = None
    best_dist = float("inf")

    if attachment_targets:
        for target in attachment_targets:
            pt = None
            if rs.IsPoint(target):
                pt = rs.coerce3dpoint(target)
            elif rs.IsCurve(target):
                t = rs.CurveClosestPoint(target, point)
                pt = rs.EvaluateCurve(target, t)
            elif rs.IsBrep(target) or rs.IsSurface(target):
                pt = rs.BrepClosestPoint(target, point)[0]

            if pt is not None:
                d = rs.Distance(point, pt)
                if d < best_dist:
                    best_dist = d
                    best_pt = pt
    
    if best_pt is None and surface is not None:
        u, v = rs.SurfaceClosestPoint(surface, point)
        best_pt = rs.EvaluateSurface(surface, u, v)
        best_dist = rs.Distance(best_pt, point)
    return best_pt, best_dist

def rotate_branch_direction(direction, angle_deg, bearing_deg):
    direction_unit = rs.VectorUnitize(direction)
    ref = rs.CreateVector(1, 0, 0) if abs(direction_unit[0]) < 0.9 else rs.CreateVector(0, 1, 0)
    perp = rs.VectorUnitize(rs.VectorCrossProduct(direction_unit, ref))
    perp = rs.VectorRotate(perp, bearing_deg, direction_unit)
    tilted = rs.VectorRotate(direction_unit, angle_deg, perp)
    return rs.VectorUnitize(tilted)

class Node:
    def __init__ (self, point, direction, depth=0): # depth set to 0 so first iteration is always at 0 depth in stead of potencially enherriting a previous value.
        self.point = rs.coerce3dpoint(point)
        self.direction = rs.VectorUnitize(direction)
        self.depth = depth
        self.parent = None
        self.children = []
        self.is_contact = False

    def steer(self, surface, step_len, attachment_targets):
        target_pt, dist = closest_target_point(self.point, surface, attachment_targets)
        vec = rs.VectorScale(self.direction, 1.0)

        # Attraction towards Roof and potencial target points.
        if target_pt is not None and dist > 1e-12: # check to make sure target point exsists and that the distance from previous target is larger than the document minimum distance of rhino.
            pull = rs.VectorUnitize(rs.VectorSubtract(target_pt, self.point))
            attract_weight = 0.45 + 0.55 * max(0.0, 1.0 - dist / (step_len * 4.0)) #will atract more fiercely the closer the point gets
            vec = rs.VectorAdd(vec, rs.VectorScale(pull, attract_weight))
        return rs.VectorUnitize(vec)



trees = []

class Branch:
    def __init__(self, start_node, end_node):
        self.start = start_node
        self.end = end_node
        start_node.children.append(end_node)
        end_node.parent = start_node

    def curve(self):
        if rs.Distance(self.start.point, self.end.point) > 1e-6:
            return rs.AddLine(self.start.point, self.end.point)
        return None

class Support_tree:
    def __init__ (self, root_pt, step_length, branch_angle, max_depth):
        self.step_length = step_length
        self.branch_angle = branch_angle
        self.max_depth = max_depth
        self.branches = []
        self.contacts = []
        self.root = Node(root_pt, rs.CreateVector(0, 0, 1), depth=0)
        self.nodes = [self.root]

    def grow(self, node, surface, attachment_targets, decay):
        if node.depth >= self.max_depth:
            return

        step_len = self.step_length * (decay ** node.depth) #makes branches smallar in proportion to previous steps in relation to the decay.
        split_count = 1 if node.depth == 0 else 2 #controols splitting at each step
        base_bearing = random.uniform(360, 0) # grants branches a random xy orientation to tilt towards between 0 and 360 degrees.
        guide_direction = node.steer(surface, step_len, attachment_targets)

        for i in range(split_count):
            if split_count == 1:
                child_direction = guide_direction
            else: 
                bearing = base_bearing + i * 180.0 + random.uniform(-30.0, 30.0)
                spread = self.branch_angle * random.uniform(0.8, 1.2)
                child_direction = rotate_branch_direction(guide_direction, spread, bearing)

                # To make sure the branches grow mostly upward in stead of possible being turned so they could grow sideways or down
                if child_direction[2] < 0.20:
                    child_direction = rs.VectorUnitize(rs.CreateVector(child_direction[0], child_direction[1], 0.20))
                
            candidate_pt = rs.PointAdd(node.point, rs.VectorScale(child_direction, step_len))
            
            target_pt, dist_to_target = closest_target_point(candidate_pt, surface, attachment_targets)
            prev_target, prev_dist = closest_target_point(node.point, surface, attachment_targets)

            # To check for and stop if the roof is reached
            reached_target = target_pt is not None and (dist_to_target <= step_len * 0.65 or candidate_pt[2] >= target_pt[2])

            if reached_target: #snapping to target when close enough so it is not overshot
                end_node = Node(target_pt, child_direction, depth=node.depth + 1)
                end_node.is_contact = True
                self.nodes.append(end_node)
                self.branches.append(Branch(node, end_node))
                self.contacts.append(target_pt)
            else:
                if prev_target is not None and dist_to_target > prev_dist + step_len:
                    continue
                child = Node(candidate_pt, child_direction, depth = node.depth + 1)
                self.nodes.append(child)
                self.branches.append(Branch(node, child))
                self.grow(child, surface, attachment_targets, decay)


# Definitions and more
# Making sure there is allways input value for randomness for the system even if not connected
seed_val = int(seed) if "seed" in globals() and seed is not None else 17
decay_val = float(decay) if "decay" in globals() and decay is not None else 0.85
random.seed(seed_val)

root_list = roots if isinstance(roots, (list, tuple)) else ([roots] if roots else [])
target_list = attachment_targets if isinstance(attachment_targets, (list, tuple)) else ([attachment_targets] if attachment_targets else [])

trees = []
for root_pt in root_list:
    if root_pt is not None:
        tree = Support_tree(root_pt, length, angle, max_depth)
        tree.grow(tree.root, surface, target_list, decay_val)
        trees.append(tree)

support_curves = [
    branch.curve()
    for tree in trees
    for branch in tree.branches
    if branch.curve() is not None
]
contact_points = [pt for tree in trees for pt in tree.contacts]
