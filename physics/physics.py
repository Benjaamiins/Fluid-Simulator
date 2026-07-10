import pygame as pg
from object import Object

pg.init()
screen = pg.display.set_mode((1440, 1080))
clock = pg.time.Clock()
running = True
dt = 0

ORIGIN = pg.Vector3(0, 0, 0)

EPSILON = 1e-10

objects = []
objects.append(Object(100, 450, 0, 0, 20.0))
objects.append(Object(800, 400, 0, 0, 20.0))

def triple_product(a: pg.Vector3, b: pg.Vector3, c: pg.Vector3):
    return b * a.dot(c) - a * b.dot(c)

def lineCase(simplex, dir):
    B, A = simplex
    AB, AO = B - A, ORIGIN - A
    dir = triple_product(AB, AO, AB)
    if dir.length() == 0: #Incase AB and AO are parallel
        dir = AB.cross(pg.Vector3(1, 0, 0))
        if dir.length() == 0:
            dir = AB.cross(pg.Vector3(0, 1, 0))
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

def support(s1 : Object, s2: Object, dir : pg.Vector3): #Circle of r = 50 only
    s1fp = s1.pos + (50 * dir) #s1fp = s1.furthestPoint(dir)
    s2fp = s2.pos + (50 * -dir) #s2fp = s2.furthestPoint(-dir)
    return s1fp - s2fp

def GJK(s1: Object, s2: Object):
    posDif = s1.pos - s2.pos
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

    while True:
        #1 - For every edge, track normal, min dist, insertion index
        for a in range(len(polytope)):
            b = (a + 1) % len(polytope)

            A = polytope[a]
            B = polytope[b]

            edge = A - B

            norm = pg.Vector3(edge.y, -edge.x, 0).normalize()
            dist = norm.dot(A)
            index = b

            if dist < minDist:
                minDist = dist
                minNorm = norm
                minIndex = index

        #2 - Use support function using normal as dir
        p = support(s1, s2, minNorm)

        #3 - if norm.dot(p) > norm.dot(A):
                #insert point p to polytope
                #repeat from step 1
            #else:
                #return since this is the closest edge which borders the minkowski difference
        if minNorm.dot(p) - minNorm.dot(A) < EPSILON:
            return minDist, minNorm
        
        if minDist < EPSILON:
            return minDist, minNorm

        polytope.insert(minIndex, p)

while running:
    for event in pg.event.get():
        if event.type == pg.QUIT:
            running = False

    mouse_x, mouse_y = pg.mouse.get_pos()

    objects[0].setPos(mouse_x, mouse_y)
    screen.fill("black")
    collision, simplex = GJK(objects[0], objects[1])
    if collision:
        colour = "red"
        #print(EPA(objects[0], objects[1], simplex))
    else:
        colour = "white"

    for object in objects:
        object.update()
        object.draw(screen, colour)

    pg.display.flip()

    dt = clock.tick(180) / 1000

pg.quit()