import pygame as pg

class Object:
    def __init__(self, x: float, y: float, mass: float, colour: str, fixed: bool):
        self.pos = pg.Vector3(x, y, 0)
        self.vel = pg.Vector3(0, 0, 0)
        self.accel = pg.Vector3(0, 0, 0)
        self.mass = mass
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

class Circle(Object):
    def __init__(self, x: float, y: float, mass: float, radius: float, colour: str, fixed: bool):
        super().__init__(x, y, mass, colour, fixed)
        self.radius = radius

    def draw(self, screen):
        pg.draw.circle(screen, self.colour, self.pos[:2], self.radius)

    def furthestPoint(self, dir: pg.Vector3) -> pg.Vector3:
        return self.pos + (self.radius * dir)
    
class Polygon(Object):
    def __init__(self, x: float, y: float, mass: float, colour: str, vertices: list, fixed: bool):
        super().__init__(x, y, mass, colour, fixed)
        self._local_verts = [pg.Vector3(vert[0], vert[1], 0) for vert in vertices]

    def draw(self, screen):
        world_verts = [vert + self.pos for vert in self._local_verts]
        pg.draw.polygon(screen, self.colour, [(p.x, p.y) for p in world_verts])

    def furthestPoint(self, dir: pg.Vector3) -> pg.Vector3:
        world_verts = [vert + self.pos for vert in self._local_verts]
        return max(world_verts, key=lambda v: v.dot(dir))
    
class Rect(Polygon):
    def __init__(self, x: float, y: float, width: float, height: float, mass: float, colour: str, fixed: bool):
        vertices = []
        vertices.append(pg.Vector3(+width, -height, 0))
        vertices.append(pg.Vector3(-width, -height, 0))
        vertices.append(pg.Vector3(-width, +height, 0))
        vertices.append(pg.Vector3(+width, +height, 0))

        super().__init__(x, y, mass, colour, vertices, fixed)