import pygame as pg
from object import *
from simulator import *
from options import *

running = True
dt = 0

mouse_x, mouse_y = 0, 0
objects = []

pg.init()
screen = pg.display.set_mode((WIDTH, HEIGHT))
clock = pg.time.Clock()
font = pg.font.Font('freesansbold.ttf', 32)

#Walls
objects.append(Rect(WIDTH/2, 0, WIDTH, 20, 10, "White", True)) #Top
objects.append(Rect(WIDTH/2, HEIGHT, WIDTH, 20, 10, "White", True)) #Bottom
objects.append(Rect(0, 540, 20, HEIGHT, 10, "White", True)) #Left
objects.append(Rect(WIDTH, HEIGHT/2, 20, HEIGHT, 10, "White", True)) #Right

#Objects
objects.append(Circle(850, 200, 20, 30, "Blue", False))
objects.append(Polygon(500, 700, 40, "Green", [(50, 50), (50, -50), (-50, -50), (-50, 50)], False))
objects.append(Circle(100, 450, 60, 50, "White", False))
objects.append(Circle(900, 500, 100, 70, "Purple", False))

grid = {}

for obj in objects:
        obj.accel = pg.Vector3(0, 1000, 0)

while running:
    for event in pg.event.get():
        if event.type == pg.QUIT:
            running = False

        if event.type == pg.MOUSEBUTTONDOWN:
            if pg.mouse.get_pressed()[0]: #Left
                newObj = Circle(mouse_x, mouse_y, 60, 50, "White", False)
                newObj.accel = pg.Vector3(0, 1000, 0)
                objects.append(newObj)

    mouse_x, mouse_y = pg.mouse.get_pos()
    screen.fill("black")


    for object in objects:
         x, y, _ = object.pos
         hash_coord(x, y)
    """
    #Least number of checks - see collision table
    for i in range(len(objects)):
        for j in range(i):
            objA : Object = objects[i]
            objB : Object = objects[j]

            
            
            collision, simplex = GJK(objA, objB)
            if collision:
                dist, norm = EPA(objA, objB, simplex)
                resolveCollision(objA, objB, dist, norm)
    """
                
    for object in objects:
        object.update(dt)
        object.draw(screen)

    text = font.render(f"x: {mouse_x}, y: {mouse_y}", True, "White")
    textRect = text.get_rect()
    textRect.topleft = (20, 20)
    screen.blit(text, textRect)

    pg.display.flip()

    dt = clock.tick(180) / 1000

pg.quit()