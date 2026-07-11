import pygame as pg

class Object:
    def __init__(self, x: float, y: float, density: float, colour: str):
        self._pos = pg.Vector3(x, y, 0)
        self._vel = pg.Vector3(0, 0, 0)
        self._density = density
        self._colour = colour

    def stats(self):
        print(f"pX: {self._pos.x}, pY: {self._pos.y}")
        print(f"vX: {self._vel.x}, vY: {self._vel.y}")
        print(f"Density: {self._density}")
        print(f"Colour: {self._colour}")

    def update(self):
        self._pos += self._vel

    def setPos(self, x: float, y: float):
        self._pos = pg.Vector3(x, y, 0)

    def setVel(self, x: float, y: float):
        self._vel = pg.Vector3(x, y, 0)

    def getPos(self) -> pg.Vector3:
        return self._pos
    
    def getColour(self) -> str:
        return self._colour

class Circle(Object):
    def __init__(self, x: float, y: float, density: float, radius: float, colour: str):
        super().__init__(x, y, density, colour)
        self._radius = radius

    def draw(self, screen):
        pg.draw.circle(screen, self._colour, self._pos[:2], self._radius)

    def furthestPoint(self, dir: pg.Vector3) -> pg.Vector3:
        return self.getPos() + (self._radius * dir)
    
class Polygon(Object):
    def __init__(self, x: float, y: float, density: float, colour: str, vertices: list):
        super().__init__(x, y, density, colour)
        self._local_verts = [pg.Vector3(vert[0], vert[1], 0) for vert in vertices]

    def draw(self, screen):
        world_verts = [vert + self.getPos() for vert in self._local_verts]
        pg.draw.polygon(screen, self._colour, [(p.x, p.y) for p in world_verts])

    def furthestPoint(self, dir: pg.Vector3) -> pg.Vector3:
        world_verts = [vert + self.getPos() for vert in self._local_verts]
        return max(world_verts, key=lambda v: v.dot(dir))