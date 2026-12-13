import pygame as pg
from options import *

class Object:
    def __init__(self, x: float, y: float, mass: float, colour: str, fixed: bool):
        self.pos = pg.Vector3(x, y, 0)
        self.vel = pg.Vector3(0, 0, 0)
        self.accel = pg.Vector3(0, 0, 0)
        self.angle = 0.0
        self.angVel = 0.0
        self.mass = mass
        self.invMass = 0 if fixed else 1 / mass
        self.invInertia = 0
        self.colour = colour
        self.fixed = fixed

    def stats(self):
        print(f"pX: {self.pos.x}, pY: {self.pos.y}")
        print(f"vX: {self.vel.x}, vY: {self.vel.y}")
        print(f"mass: {self.mass}")
        print(f"Colour: {self.colour}")

    def update(self, dt):
        if self.fixed:
            return
        self.vel += self.accel * dt
        self.pos += self.vel * dt
        self.angle += self.angVel * dt

class Circle(Object):
    def __init__(self, x: float, y: float, mass: float, radius: float, colour: str, fixed: bool):
        super().__init__(x, y, mass, colour, fixed)
        self.radius = radius
        if not fixed:
            self.invInertia = 1 / (0.5 * mass * radius ** 2)

    def draw(self, screen):
        pg.draw.circle(screen, self.colour, self.pos[:2], self.radius)

    def furthestPoint(self, dir: pg.Vector3) -> pg.Vector3:
        return self.pos + (self.radius * dir)

    def supportPoints(self, dir: pg.Vector3) -> list:
        return [self.furthestPoint(dir)]

    def getMinMaxCells(self):
        max_y = int((self.pos.y + self.radius) // CELL_SIZE)
        min_x = int((self.pos.x - self.radius) // CELL_SIZE)
        max_x = int((self.pos.x + self.radius) // CELL_SIZE)
        min_y = int((self.pos.y - self.radius) // CELL_SIZE)

        return min_x, max_x, min_y, max_y
    
class Polygon(Object):
    def __init__(self, x: float, y: float, mass: float, colour: str, vertices: list, fixed: bool):
        super().__init__(x, y, mass, colour, fixed)
        self._local_verts = [pg.Vector3(vert[0], vert[1], 0) for vert in vertices]

    def worldVerts(self):
        return [vert.rotate_z_rad(self.angle) + self.pos for vert in self._local_verts]

    def draw(self, screen):
        pg.draw.polygon(screen, self.colour, [(p.x, p.y) for p in self.worldVerts()])

    def furthestPoint(self, dir: pg.Vector3) -> pg.Vector3:
        return max(self.worldVerts(), key=lambda v: v.dot(dir))

    def supportPoints(self, dir: pg.Vector3) -> list:
        verts = self.worldVerts()
        best = max(v.dot(dir) for v in verts)
        return [v for v in verts if v.dot(dir) > best - CONTACT_TOLERANCE]

    def getMinMaxCells(self):
        verts = self.worldVerts()
        min_x = int(min(v.x for v in verts) // CELL_SIZE)
        max_x = int(max(v.x for v in verts) // CELL_SIZE)
        min_y = int(min(v.y for v in verts) // CELL_SIZE)
        max_y = int(max(v.y for v in verts) // CELL_SIZE)

        return min_x, max_x, min_y, max_y
    
class Rect(Polygon):
    def __init__(self, x: float, y: float, width: float, height: float, mass: float, colour: str, fixed: bool):
        self.width = width
        self.height = height

        vertices = []
        vertices.append(pg.Vector3(+width, -height, 0))
        vertices.append(pg.Vector3(-width, -height, 0))
        vertices.append(pg.Vector3(-width, +height, 0))
        vertices.append(pg.Vector3(+width, +height, 0))

        super().__init__(x, y, mass, colour, vertices, fixed)

        if not fixed:
            self.invInertia = 3 / (mass * (width ** 2 + height **2))