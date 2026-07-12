import pygame as pg

class Object:
    def __init__(self, x: float, y: float, mass: float, colour: str, fixed: bool):
        self._pos = pg.Vector3(x, y, 0)
        self._vel = pg.Vector3(0, 0, 0)
        self._accel = pg.Vector3(0, 0, 0)
        self._mass = mass
        self._colour = colour
        self._fixed = fixed

    def stats(self):
        print(f"pX: {self._pos.x}, pY: {self._pos.y}")
        print(f"vX: {self._vel.x}, vY: {self._vel.y}")
        print(f"mass: {self._mass}")
        print(f"Colour: {self._colour}")

    def update(self, dt):
        if self._fixed:
            return
        self._vel += self._accel * dt
        self._pos += self._vel * dt

    def setPos(self, pos: pg.Vector3):
        self._pos = pos

    def setVel(self, vel: pg.Vector3):
        self._vel = vel

    def setAccel(self, accel: pg.Vector3):
        self._accel = accel

    def getVel(self) -> pg.Vector3:
        return self._vel

    def getPos(self) -> pg.Vector3:
        return self._pos
    
    def getMass(self) -> float:
        return self._mass
    
    def getColour(self) -> str:
        return self._colour

class Circle(Object):
    def __init__(self, x: float, y: float, mass: float, radius: float, colour: str, fixed: bool):
        super().__init__(x, y, mass, colour, fixed)
        self._radius = radius

    def draw(self, screen):
        pg.draw.circle(screen, self._colour, self._pos[:2], self._radius)

    def furthestPoint(self, dir: pg.Vector3) -> pg.Vector3:
        return self.getPos() + (self._radius * dir)
    
class Polygon(Object):
    def __init__(self, x: float, y: float, mass: float, colour: str, vertices: list, fixed: bool):
        super().__init__(x, y, mass, colour, fixed)
        self._local_verts = [pg.Vector3(vert[0], vert[1], 0) for vert in vertices]

    def draw(self, screen):
        world_verts = [vert + self.getPos() for vert in self._local_verts]
        pg.draw.polygon(screen, self._colour, [(p.x, p.y) for p in world_verts])

    def furthestPoint(self, dir: pg.Vector3) -> pg.Vector3:
        world_verts = [vert + self.getPos() for vert in self._local_verts]
        return max(world_verts, key=lambda v: v.dot(dir))
    
class Rect(Polygon):
    def __init__(self, x: float, y: float, width: float, height: float, mass: float, colour: str, fixed: bool):
        vertices = []
        vertices.append(pg.Vector3(+width, -height, 0))
        vertices.append(pg.Vector3(-width, -height, 0))
        vertices.append(pg.Vector3(-width, +height, 0))
        vertices.append(pg.Vector3(+width, +height, 0))

        super().__init__(x, y, mass, colour, vertices, fixed)