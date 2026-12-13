import pygame as pg
from collections import defaultdict
from object import *
from options import *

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

def support(s1, s2, dir : pg.Vector3):
    dir = dir.normalize()
    s1fp = s1.furthestPoint(dir)
    s2fp = s2.furthestPoint(-dir)
    return s1fp - s2fp

def GJK(s1: Object, s2: Object):
    posDif = s1.pos - s2.pos
    dir = posDif.normalize() if posDif.length() > EPSILON else pg.Vector3(1, 0, 0)
    simplex = [support(s1, s2, dir)]

    dir = (ORIGIN - simplex[0]).normalize()

    for _ in range(32):
        A = support(s1, s2, dir)
        if A.dot(dir) < 0:
            return False, simplex
        simplex.append(A)
        inside, newDir = handleSimplex(simplex, dir)
        if inside:
            return True, simplex
        dir = newDir

    return False, simplex

def EPA(s1, s2, simplex):
    polytope = simplex

    minDist = float("inf")
    minNorm = pg.Vector3()
    minIndex = 0

    A = pg.Vector3()
    B = pg.Vector3()

    for _ in range(10): #Max iterations
        minDist = float("inf")
        
        #1 - Find insertion index, min distance and normal of closest endge
        for a in range(len(polytope)):
            b = (a + 1) % len(polytope)

            A = polytope[a]
            B = polytope[b]

            edge = A - B
            if edge.length() < EPSILON:
                print("EPA edge length too small")
                continue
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

            #drawPolytope(screen, polytope)
            return minDist, minNorm
        
        polytope.insert(minIndex, p)

    #drawPolytope(screen, polytope)
    return minDist, minNorm


def circleCircle(objA: Circle, objB: Circle):
    d = objB.pos - objA.pos
    length = d.length()
    dist = objA.radius + objB.radius - length
    if dist <= 0:
        #Circles are not touching
        return None
    norm = d / length if length > EPSILON else pg.Vector3(1, 0, 0) #Same Center
    return dist, norm

def rectAxes(rect: Rect):
    #Rotated axes
    return pg.Vector3(1, 0, 0).rotate_z_rad(rect.angle), pg.Vector3(0, 1, 0).rotate_z_rad(rect.angle)

def rectCircle(rect: Rect, circle: Circle):
    ux, uy = rectAxes(rect)
    d = circle.pos - rect.pos
    lx, ly = d.dot(ux), d.dot(uy)

    cx = max(-rect.width, min(lx, rect.width))
    cy = max(-rect.height, min(ly, rect.height))

    if cx != lx or cy != ly:
        offX, offY = lx - cx, ly - cy
        length = (offX ** 2 + offY ** 2) ** 0.5
        if length >= circle.radius:
            return None
        return circle.radius - length, (ux * offX + uy * offY) / length

    gapX = rect.width - abs(lx)
    gapY = rect.height - abs(ly)
    if gapX < gapY:
        return circle.radius + gapX, ux * (1 if lx >= 0 else -1)
    return circle.radius + gapY, uy * (1 if ly >= 0 else -1)

def rectRect(objA: Rect, objB: Rect):
    d = objB.pos - objA.pos
    axesA, axesB = rectAxes(objA), rectAxes(objB)
    minDist, minNorm = float("inf"), None

    for axis in axesA + axesB:
        extentA = objA.width * abs(axesA[0].dot(axis)) + objA.height * abs(axesA[1].dot(axis))
        extentB = objB.width * abs(axesB[0].dot(axis)) + objB.height * abs(axesB[1].dot(axis))
        gap = d.dot(axis)
        overlap = extentA + extentB - abs(gap)
        if overlap <= 0:
            return None
        if overlap < minDist:
            minDist = overlap
            minNorm = axis if gap >= 0 else -axis

    return minDist, minNorm

def collide(objA : Object, objB: Object):
    #Circle-Circle
    if isinstance(objA, Circle) and isinstance(objB, Circle):
        return circleCircle(objA, objB)
    #Rect-Circle
    if isinstance(objA, Rect) and isinstance(objB, Circle):
            return rectCircle(objA, objB)
    #Circle-Rect
    if isinstance(objA, Circle) and isinstance(objB, Rect):
            hit = rectCircle(objB, objA)
            return (hit[0], -hit[1]) if hit else None
    #Rect-Rect
    if isinstance(objA, Rect) and isinstance(objB, Rect):
            return rectRect(objA, objB)

    #Any-Any
    collision, simplex = GJK(objA, objB)
    if not collision:
        return None
    return EPA(objA, objB, simplex)

def drawPolytope(screen, polytope):
    for a in range(len(polytope)):
        b = (a + 1) % len(polytope)
        pg.draw.line(screen, "Orange", polytope[a][:2] + pg.Vector2(WIDTH // 2, HEIGHT // 2), polytope[b][:2] + pg.Vector2(WIDTH // 2, HEIGHT // 2))
    pg.draw.circle(screen, "Red", pg.Vector2(WIDTH // 2, HEIGHT // 2), 5)

def det(a: pg.Vector3, b: pg.Vector3) -> float:
    return a.x * b.y - a.y * b.x

def contactPoint(objA: Object, objB: Object, norm: pg.Vector3) -> pg.Vector3:
    pointsA = objA.supportPoints(norm)
    pointsB = objB.supportPoints(-norm)
    tangent = pg.Vector3(-norm.y, norm.x, 0)

    lo = max(min(p.dot(tangent) for p in pointsA), min(p.dot(tangent) for p in pointsB))
    hi = min(max(p.dot(tangent) for p in pointsA), max(p.dot(tangent) for p in pointsB))
    depth = (pointsA[0].dot(norm) + pointsB[0].dot(norm)) / 2

    return tangent * ((lo + hi) / 2) + norm * depth

def pointVel(obj: Object, r: pg.Vector3) -> pg.Vector3:
    return obj.vel + pg.Vector3(-obj.angVel * r.y, obj.angVel * r.x, 0)

def effectiveInvMass(objA: Object, objB: Object, rA: pg.Vector3, rB: pg.Vector3, dir: pg.Vector3) -> float:
    return (objA.invMass + objB.invMass
            + det(rA, dir) ** 2 * objA.invInertia
            + det(rB, dir) ** 2 * objB.invInertia)

def applyImpulse(objA: Object, objB: Object, rA: pg.Vector3, rB: pg.Vector3, impulse: pg.Vector3):
    objA.vel -= impulse * objA.invMass
    objA.angVel -= det(rA, impulse) * objA.invInertia
    objB.vel += impulse * objB.invMass
    objB.angVel += det(rB, impulse) * objB.invInertia

def resolveCollision(objA : Object, objB : Object, dist: float, norm: pg.Vector3):
    invMassA, invMassB = objA.invMass, objB.invMass

    contact = contactPoint(objA, objB, norm)
    rA = contact - objA.pos
    rB = contact - objB.pos

    dv = pointVel(objB, rB) - pointVel(objA, rA)
    vAlongNorm = norm.dot(dv)

    #Only push apart if approaching
    if vAlongNorm < 0:
        j = -(1 + RESTITUTION) * vAlongNorm / effectiveInvMass(objA, objB, rA, rB, norm)
        applyImpulse(objA, objB, rA, rB, j * norm)

        #Friction
        dv = pointVel(objB, rB,) - pointVel(objA, rA)
        tangent = dv - norm * dv.dot(norm)
        if tangent.length() > EPSILON:
            tangent = tangent.normalize()
            jt = -dv.dot(tangent) / effectiveInvMass(objA, objB, rA, rB, tangent)
            jt = max(-FRICTION * j, min(jt, FRICTION * j))
            applyImpulse(objA, objB, rA, rB, jt * tangent)

    percent = 1 #Might need to be lower
    slop = 0.1
    correction = (max(dist - slop, 0) / (invMassA + invMassB)) * percent * norm

    objA.pos += invMassA * -correction
    objB.pos += invMassB * correction

def findPairs(objects):
    #Add to grid
    grid = defaultdict(list)
    for obj in objects:
            min_x, max_x, min_y, max_y = obj.getMinMaxCells()
            for x in range(min_x, max_x + 1):
                 for y in range(min_y, max_y + 1):
                    grid[(x, y)].append(obj)

    #Find pairs from grid
    pairs = set() #Doenst allow duplicates
    for cell in grid.values():
        for i in range(len(cell)):
            for j in range(i + 1, len(cell)):
                objA, objB = cell[i], cell[j]
                if objA.fixed and objB.fixed:
                    continue
                pairs.add((objA, objB))

    return pairs