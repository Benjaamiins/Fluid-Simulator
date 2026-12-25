import pygame as pg
from object import Circle, Rect
from simulator import *
from options import *
from fluid import Fluid

running = True
dt = 0
fluidClock = 0

mouse_x, mouse_y = 0, 0
objects = []

pg.init()
pg.display.set_caption("Fluid Simulator")
screen = pg.display.set_mode((WIDTH, HEIGHT))
clock = pg.time.Clock()
font = pg.font.Font('freesansbold.ttf', 32)

#Walls
objects.append(Rect(WIDTH/2, 0, WIDTH, 20, 10, WALL_COLOUR, True)) #Top
objects.append(Rect(WIDTH/2, HEIGHT, WIDTH, 20, 10, WALL_COLOUR, True)) #Bottom
objects.append(Rect(0, 540, 20, HEIGHT, 10, WALL_COLOUR, True)) #Left
objects.append(Rect(WIDTH, HEIGHT/2, 20, HEIGHT, 10, WALL_COLOUR, True)) #Right

#Objects
for i in range(10):
    for j in range(10):
        #objects.append(Circle((i * 35) + 200, (j * 35) + 200, 10, 15, "White", False))
        #objects.append(Rect((i * 35) + 600, (j * 35) + 200, 10, 10, 15, "White", False))
        pass

objects.append(Circle(850, 200, 20, 30, "Blue", False))
objects.append(Rect(500, 300, 50, 50, 100, "Green", False))
objects[5].angle = 0.2
objects.append(Circle(100, 450, 60, 50, "White", False))
objects.append(Circle(900, 500, 100, 70, "Purple", False))
"""
"""

for obj in objects:
        obj.accel = pg.Vector3(0, GRAVITY, 0)

fluid = Fluid()
fluid.addBlock(300, 50, 480, 400)

#Main loop
while running:
    for event in pg.event.get():
        if event.type == pg.QUIT:
            running = False

        if event.type == pg.MOUSEBUTTONDOWN:
            if pg.mouse.get_pressed()[0]: #Left
                newObj = Circle(mouse_x, mouse_y, 60, 50, "White", False)
                newObj.accel = pg.Vector3(0, GRAVITY, 0)
                objects.append(newObj)

    mouse_x, mouse_y = pg.mouse.get_pos()
    screen.fill("black")

    step = dt / SUBSTEPS
    for _ in range(SUBSTEPS):
        for objA, objB in findPairs(objects):
            contact = collide(objA, objB)
            if contact:
                dist, norm = contact
                resolveCollision(objA, objB, dist, norm)

        for object in objects:
            object.update(step)

        fluidClock += step
        while fluidClock >= FLUID_DT:
            fluid.step(FLUID_DT, objects)
            fluidClock -= FLUID_DT
            
    fluid.draw(screen)
    for object in objects:
        object.draw(screen)

    text_1 = font.render(f"x: {mouse_x}, y: {mouse_y}", True, "White")
    textRect_1 = text_1.get_rect().topleft = (5, 5)
    screen.blit(text_1, textRect_1)

    text_2 = font.render(f"Objects: {len(objects) - 4}", True, "White")
    textRect_2 = text_2.get_rect().topleft = (5, 40)
    screen.blit(text_2, textRect_2)

    text_3 = font.render(f"FPS: {clock.get_fps():.1f}", True, "White")
    textRect_3 = text_3.get_rect().topleft = (5, 75)
    screen.blit(text_3, textRect_3)

    pg.display.flip()

    dt = min(clock.tick(180) / 1000, MAX_DT)

pg.quit()