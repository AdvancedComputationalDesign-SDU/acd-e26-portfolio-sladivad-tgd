#! python 3
import rhinoscriptsyntax as rs
import math

class Vertex:
    def __init__(self, u, v):
        self.u = u
        self.v = v

        self.panels=[]

        self.neighbors=[]
    
    def point_on(self, surface):
        u, v = rs.SurfaceParameter(surface, (self.u, self.v))
        return rs.EvaluateSurface(surface, u, v)
    
    def move(self, surface, step_size):
        if not self.neighbors and len(self.neighbors) > 1:
            return
        u, v = self.u, self.v
        best_uv = (u, v)
        best_gap =max(panel.gap_corners(surface) for panel in self.panels)

        for neighbor in self.neighbors:
            self.u = u+ step_size * (neighbor.u - u)
            self.v = v+ step_size * (neighbor.v - v)
            if all(panel.keeps_valid_shape(surface) for panel in self.panels):
                gap = max(panel.gap_corners(surface) for panel in self.panels)
                if gap < best_gap -1e-8:
                    best_gap = gap
                    best_uv = (self.u, self.v)
            
            self.u, self.v = best_uv

def diagonals_cross_inside(points): #checking for colapse
    a, b, c, d = points
    crossing =rs.LineLineIntersection((a, c), (b, d))
    if crossing is None:
        return False
    for start, end, intersection in [(a, c, crossing[0]), (b, d, crossing[1])]:
        limit = 0.9 * rs.Distance(start, end)
        if max(rs.Distance(start, intersection), rs.Distance(end, intersection)) > limit:
            return False
    return True


class Panel:
    def __init__(self, corners, plane):
        self.corners = corners
        for corner in corners:
            corner.panels.append(self)
        
        self.plane = plane
    
    def points(self, surface):
        return [corner.point_on(surface) for corner in self.corners]
    
    def nurbs(self, roof):
        return rs.AddSrfPt(self.points(roof))
    
    def gap_corners(self, roof):
        a, b, c, d = self.points(roof)
        corner_sum = rs.PointAdd(rs.PointAdd(a, b), rs.PointAdd(c, d))
        center =rs.PointDivide(corner_sum, 4.0)
        u, v = rs.SurfaceClosestPoint(roof, center)
        return rs.Distance(center, rs.EvaluateSurface(roof, u, v))
    
    def keeps_valid_shape(self, surface):
        uv =[rs.CreatePoint(c.u, c.v, 0) for c in self.corners]
        footprint = [rs.PlaneClosestPoint(self.plane, p) for p in self.points(surface)]
        return diagonals_cross_inside(uv) and diagonals_cross_inside(footprint)

grid = []
plane = rs.WorldXYPlane()
agents = []
for j in range(v_count + 1):
    row =[]
    for i in range(u_count + 1):
        vertex = Vertex(i/u_count, j/v_count)
        row.append(vertex)
        agents.append(vertex)
    grid.append(row)

cells = []
for j in range(v_count):
    for i in range(u_count):
        corners = [grid[j][i], grid[j][i+1],grid[j+1][i+1], grid[j+1][i]]
        cells.append(Panel(corners, plane))

for j in range(1, v_count):
    for i in range(1, u_count):
        grid[j][i].neighbors = [grid[j][i-1], grid[j][i+1], grid[j-1][i], grid[j-1][i]]

for t in range(tick):
    for vertex in agents:
        vertex.move(surface, step_size)
verticies = [vertex.point_on(surface) for vertex in agents]
panels = [cell.nurbs(surface) for cell in cells]
gaps = [cell.gap_corners(surface) for cell in cells]