import pygame as pg
from object import *

WIDTH = 1440
HEIGHT = 1080

pg.init()
screen = pg.display.set_mode((WIDTH, HEIGHT))
clock = pg.time.Clock()
running = True
dt = 0

ORIGIN = pg.Vector3(0, 0, 0)

EPSILON = 1e-3

objects = []
objects.append(Circle(800, 400, 0, 30, "Blue"))
objects.append(Polygon(500, 700, 0, "Green", [(50, 50), (50, -50), (-50, -50), (-50, 50)]))
objects.append(Circle(100, 450, 0, 50, "White"))
objects.append(Circle(900, 500, 0, 70, "Purple"))

def triple_product(a: pg.Vector3, b: pg.Vector3, c: pg.Vector3):
    return b * a.dot(c) - a * b.dot(c)

def lineCase(simplex, dir):
    B, A = simplex
    AB, AO = B - A, ORIGIN - A
    dir = triple_product(AB, AO, AB)
    if dir.length() < EPSILON: #Incase AB and AO are parallel
        dir = pg.Vector3(AB.y, -AB.x, 0)
        if dir.length() < EPSILON:
            print("This shouldnt happen")
            dir = pg.Vector3(-AB.y, AB.x, 0)
    return False, dir.normalize()

def triangleCase(simplex, dir):
    C, B, A = simplex
    AB, AC, AO = B - A, C - A, ORIGIN - A
    ABnorm = triple_product(AC, AB, AB)
    ACnorm = triple_product(AB, AC, AC)
    if ABnorm.dot(AO) > 0:
        simplex.pop(2)
        dir = ABnorm.normalize()
        return False, dir
    elif ACnorm.dot(AO) > 0:
        simplex.pop(1)
        dir = ACnorm.normalize()
        return False, dir
    return True, pg.Vector3()

def handleSimplex(simplex, dir):
    if len(simplex) == 2:
        return lineCase(simplex, dir)
    return triangleCase(simplex, dir)

def support(s1, s2, dir : pg.Vector3): #Circle of r = 50 only
    dir = dir.normalize()
    s1fp = s1.furthestPoint(dir)
    s2fp = s2.furthestPoint(-dir)
    return s1fp - s2fp

def GJK(s1: Object, s2: Object):
    posDif = s1.getPos() - s2.getPos()
    dir = posDif.normalize() if posDif.length() > EPSILON else pg.Vector3(1, 0, 0)
    simplex = [support(s1, s2, dir)]

    dir = (ORIGIN - simplex[0]).normalize()

    while True:
        A = support(s1, s2, dir)
        if A.dot(dir) < 0:
            return False, simplex
        simplex.append(A)
        inside, newDir = handleSimplex(simplex, dir)
        if inside:
            return True, simplex
        dir = newDir

def EPA(s1, s2, simplex):
    polytope = simplex

    minDist = float("inf")
    minNorm = pg.Vector3()
    minIndex = 0

    A = pg.Vector3()
    B = pg.Vector3()

    for _ in range(20): #Max iterations
        minDist = float("inf")
        
        #1 - Find insertion index, min distance and normal of closest endge
        for a in range(len(polytope)):
            b = (a + 1) % len(polytope)

            A = polytope[a]
            B = polytope[b]

            edge = A - B
            if edge.length() < EPSILON:
                print("It broke :(")
                break
            norm = pg.Vector3(edge.y, -edge.x, 0).normalize()
            dist = norm.dot(A)

            if dist < 0: #Make sure its outwards facing
                dist = -dist
                norm = -norm

            if dist < minDist:
                minDist = dist
                minNorm = norm
                minIndex = b
        
        #2 - Run support function using normal as dir
        p = support(s1, s2, minNorm)

        #3 - Check if we converged
        if abs(minDist - minNorm.dot(p)) < EPSILON:
            #The polytope has converged, any more points add negligible precision

            drawPolytope(screen, polytope)
            return minDist, minNorm
        
        polytope.insert(minIndex, p)

    drawPolytope(screen, polytope)
    return minDist, minNorm

def drawPolytope(screen, polytope):
    for a in range(len(polytope)):
        b = (a + 1) % len(polytope)
        pg.draw.line(screen, "Orange", polytope[a][:2] + pg.Vector2(WIDTH // 2, HEIGHT // 2), polytope[b][:2] + pg.Vector2(WIDTH // 2, HEIGHT // 2))
    pg.draw.circle(screen, "Red", pg.Vector2(WIDTH // 2, HEIGHT // 2), 5)

while running:
    for event in pg.event.get():
        if event.type == pg.QUIT:
            running = False

    mouse_x, mouse_y = pg.mouse.get_pos()

    objects[0].setPos(mouse_x, mouse_y)
    screen.fill("black")

    #Least number of checks - see collision table
    for i in range(len(objects)):
        for j in range(i):
            collision, simplex = GJK(objects[i], objects[j])
            if collision:
                dist, norm = EPA(objects[i], objects[j], simplex)
                #print(objects[i].getColour(), objects[j].getColour(), dist)

    for object in objects:
        object.update()
        object.draw(screen)

    pg.display.flip()

    dt = clock.tick(180) / 1000

pg.quit()