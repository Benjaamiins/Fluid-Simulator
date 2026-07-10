import pygame as pg

class Object:
    def __init__(self, x: float, y: float, vx, vy, mass: float):
        self.pos = pg.Vector3(x, y, 0)
        self.vel = pg.Vector3(vx, vy, 0)
        self.mass = mass

        #self.verts = [(50, 50, 0), (50, -50, 0), (-50, -50, 0), (-50, 50, 0)]

    def stats(self):
        print(f"pX: {self.pos.x}, pY: {self.pos.y}")
        print(f"vX: {self.vel.x}, vY: {self.vel.y}")
        print(f"Mass: {self.mass}")

    def draw(self, screen, colour):
        #pg.draw.polygon(screen, "White", [pg.Vector3(vert + self.pos)[:2] for vert in self.verts])
        pg.draw.circle(screen, colour, self.pos[:2], 50)

    def update(self):
        self.pos += self.vel

    def setPos(self, newX, newY):
        self.pos = pg.Vector3(newX, newY, 0)