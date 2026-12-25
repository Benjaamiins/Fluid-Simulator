import math
import numpy as np
import pygame as pg
from options import *
from object import *

def restDensity():
    reach = int(FLUID_H // FLUID_SPACING) + 1

    density = 0.0
    for x in range(-reach, reach + 1):
        for y in range(-reach, reach + 1):
            r = np.hypot(x, y) * FLUID_SPACING

            if 0 < r < FLUID_H:
                a = 1 - r / FLUID_H
                density += a**2
                
    return density

class Fluid:
    def __init__(self):
        self.pos = np.empty((0, 2)) #Empty array of (x, y)
        self.vel = np.empty((0, 2))
        self.restDensity = restDensity()

    def addBlock(self, x: float, y: float, width: float, height: float):
        xs = np.arange(x, x + width, FLUID_SPACING)
        ys = np.arange(y, y + height, FLUID_SPACING)
        gx, gy = np.meshgrid(xs, ys)
        points = np.column_stack((gx.ravel(), gy.ravel()))
        points = points[:FLUID_MAX_PARTICLES - len(self.pos), :]
        self.pos = np.vstack([self.pos, points])
        self.vel = np.vstack([self.vel, np.zeros((len(points), 2))])

    def draw(self, screen):
        for x, y in self.pos.tolist():
            pg.draw.circle(screen, (0, 150, 255), (x, y), FLUID_DRAW_RADIUS)

    def density(self, i, j, a):
        n = len(self.pos)
        a2 = a * a
        a3 = a2 * a

        dens = np.bincount(i, a2, n) + np.bincount(j, a2, n)
        near = np.bincount(i, a3, n) + np.bincount(j, a3, n)
        return dens, near

    def viscosity(self, i, j, unit, a, dt):
        n = len(self.pos)
        vel = self.vel
        u = ((vel[i] - vel[j]) * unit).sum(1)
        keep = u > 0

        ii, jj, uu, aa, nn = i[keep], j[keep], u[keep], a[keep], unit[keep]

        impulse = nn * (dt * aa * (FLUID_VISCOSITY * uu + FLUID_VISCOSITY_QUAD * uu * uu) * 0.5)[:, None]
        for axis in (0, 1):
                vel[:, axis] += np.bincount(jj, impulse[:, axis], n) - np.bincount(ii, impulse[:, axis], n)

    def neighborsSlow(self):
        p = self.pos
        i, j = np.triu_indices(len(p), 1)

        d = p[j] - p[i]
        r = np.hypot(d[:, 0], d[:, 1])
        keep = (r < FLUID_H) & (r > 1e-6)

        #"Keep" acts like a mask for only close pairs
        i, j, d, r = i[keep], j[keep], d[keep], r[keep]

        n = d / r[:, None]
        a = 1 - r / FLUID_H
        return i, j, n, a

    def neighbors(self):
        n = len(self.pos)
        cell = np.floor(self.pos / FLUID_H).astype(np.int64)
        key = cell[:, 0] * 1_000_000 + cell[:, 1]
        order = np.argsort(key, kind="stable")
        sortedKeys = key[order]

        I, J = [], []
        for dx, dy in ((0, 0), (1, -1), (1, 0), (1, 1), (0, 1)):
            target = key + dx * 1_000_000 + dy
            start = np.searchsorted(sortedKeys, target, "left")
            counts = np.searchsorted(sortedKeys, target, "right") - start
            total = counts.sum() #Num of 
            if total == 0: #No pairs
                continue
            i = np.repeat(np.arange(n), counts)
            j = order[np.arange(total) + np.repeat(start - (np.cumsum(counts) - counts), counts)]
            if dx == 0 and dy == 0:
                keep = i < j
                i, j = i[keep], j[keep]
            I.append(i)
            J.append(j)

        if not I:
            #No pairs, return 4 empty arrays
            return np.empty(0, int), np.empty(0, int), np.empty((0, 2)), np.empty(0)
        i, j = np.concatenate(I), np.concatenate(J)
        d = self.pos[j] - self.pos[i]
        r = np.hypot(d[:, 0], d[:, 1])
        keep = (r < FLUID_H) & (r > 1e-6)
        i, j, d, r = i[keep], j[keep], d[keep], r[keep]
        n = d / r[:, None]
        a = 1 - r / FLUID_H
        return i, j, n, a

    def surface(self, body, margin: float):
        pos = self.pos
        cx, cy = body.pos.x, body.pos.y

        #Find bounding box extents
        if isinstance(body, Circle):
            ex = ey = body.radius
        elif isinstance(body, Rect):
            cos, sin = abs(math.cos(body.angle)), abs(math.sin(body.angle))
            ex = body.width * cos + body.height * sin
            ey = body.width * sin + body.height * cos
        else:
            return None #Object type not supported

        #Broad phase using bounding box
        idx = np.nonzero(
            (np.abs(pos[:, 0] - cx) < ex + margin) &
            (np.abs(pos[:, 1] - cy) < ey + margin)
            )[0]
        if not idx.size:
            return None
        dx, dy = pos[idx, 0] - cx, pos[idx, 1] - cy

        #Narrow phase
        if isinstance(body, Circle):
            dist = np.hypot(dx, dy)
            safe = np.where(dist > FLUID_EPSILON, dist, 1)
            nx = np.where(dist > FLUID_EPSILON, dx / safe, 0)
            ny = np.where(dist > FLUID_EPSILON, dy / safe, -1)
            s = dist - body.radius
        elif isinstance(body, Rect):
            cos, sin = math.cos(body.angle), math.sin(body.angle)
            localX, localY = dx * cos + dy * sin, -dx * sin + dy * cos #Rotate point so the rectangle essentialy loses its rotation

            ox = localX - np.clip(localX, -body.width, body.width)
            oy = localY - np.clip(localY, -body.height, body.height)
            dist = np.hypot(ox, oy)
            outside = dist > FLUID_EPSILON
            safe = np.where(outside, dist, 1)
            gapX, gapY = body.width - np.abs(localX), body.height - np.abs(localY)
            sideX = gapX < gapY
            nlx = np.where(outside, ox / safe, np.where(sideX, np.sign(localX) + (localX == 0), 0))
            nly = np.where(outside, oy / safe, np.where(sideX, 0, np.sign(localY) + (localY == 0)))
            s = np.where(outside, dist, -np.minimum(gapX, gapY))
            nx, ny = nlx * cos - nly * sin, nlx * sin + nly * cos

        keep = s < margin
        return idx[keep], s[keep], nx[keep], ny[keep]

    def pushBody(self, body, idx, pushX, pushY, contactX, contactY, dt):
        if body.fixed:
            return
        impulseX, impulseY = -pushX * (FLUID_PARTICLE_MASS / dt), -pushY * (FLUID_PARTICLE_MASS / dt)
        rx, ry = contactX - body.pos.x, contactY - body.pos.y
        body.vel.x += impulseX.sum() * body.invMass
        body.vel.y += impulseY.sum() * body.invMass
        body.angVel += (rx * impulseY - ry * impulseX).sum() * body.invInertia

    def collideBody(self, body, dt):
        hit = self.surface(body, FLUID_PARTICLE_RADIUS)
        if hit is None or not hit[0].size:
            return
        idx, s, nx, ny = hit
        pos, vel = self.pos, self.vel

        #Correct position
        depth = FLUID_PARTICLE_RADIUS - s
        pos[idx, 0] += nx * depth
        pos[idx, 1] += ny * depth
        contactX, contactY = pos[idx, 0] - nx * FLUID_PARTICLE_RADIUS, pos[idx, 1] - ny * FLUID_PARTICLE_RADIUS

        #Velocity of contact point on body
        bvx = body.vel.x - body.angVel * (contactY - body.pos.y)
        bvy = body.vel.y + body.angVel * (contactX - body.pos.x)

        relx, rely = vel[idx, 0] - bvx, vel[idx, 1] - bvy
        into = nx * relx + ny * rely
        approaching = into < 0
        tx, ty = relx - into * nx, rely - into * ny #Tangential velocity
        dvx = np.where(approaching, tx * (1 - FLUID_FRICTION), relx) - relx
        dvy = np.where(approaching, ty * (1 - FLUID_FRICTION), rely) - rely

        #Divide momentum by number of bodies
        if not body.fixed:
            share = body.mass / (body.mass + FLUID_PARTICLE_MASS * approaching.sum())
            dvx *= share
            dvy *= share

        vel[idx, 0] += dvx
        vel[idx, 1] += dvy

        #Actually push the body
        self.pushBody(body, idx, dvx * dt, dvy * dt, contactX, contactY, dt)

    def step(self, dt: float, bodies: list):
        n = len(self.pos)
        pos = self.pos

        #1 - Gravity
        self.vel[:, 1] += GRAVITY * dt
        prev = pos.copy()
        pos += self.vel * dt

        #2 - Density
        i, j, unit, a = self.neighbors()
        dens, near = self.density(i, j, a)

        #3 - Double Density Relaxation
        P = FLUID_STIFFNESS * (dens - self.restDensity)
        Q = FLUID_NEAR_STIFFNESS * near

        a2 = a * a
        push = dt**2 * ((P[i] + P[j]) * a + (Q[i] + Q[j]) * a2) / 4
        push = np.minimum(push, FLUID_MAX_PUSH)
        shift = unit * push[:, None]

        for axis in (0, 1):
            pos[:, axis] += np.bincount(j, shift[:, axis], n) - np.bincount(i, shift[:, axis], n)

        #4 - Bounds
        minX = 20 + FLUID_PARTICLE_RADIUS
        minY = 20 + FLUID_PARTICLE_RADIUS
        maxX = WIDTH - 20 - FLUID_PARTICLE_RADIUS
        maxY = HEIGHT - 20 - FLUID_PARTICLE_RADIUS
        pos[:] = np.clip(self.pos, [minX, minY], [maxX, maxY])

        self.vel = (self.pos - prev) / dt

        #5 - Viscosity
        self.viscosity(i, j, unit, a, dt)

        for body in bodies:
            self.collideBody(body, dt)