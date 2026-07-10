import pygame
import math

pygame.init()
screen = pygame.display.set_mode((1440, 1080))
clock = pygame.time.Clock()
running = True
dt = 0

particle_radius = 10
gravity = -9.81 * 30

pos_x = []
pos_y = []
vel_x = []
vel_y = []

walls = [
    {
        "cx": 1060,
        "cy": 690,
        "hx": 10,
        "hy": 200
    },
    {
        "cx": 380,
        "cy": 690,
        "hx": 10,
        "hy": 200
    },
    {
        "cx": 720,
        "cy": 900,
        "hx": 350,
        "hy": 10
    }
]

def generateParticles(num_x, num_y, spacing):
    spawn_x = screen.get_width() / 2
    spawn_y = screen.get_height() / 2

    spacing += 2 * particle_radius

    for x in range(-num_x // 2, num_x // 2):
        for y in range(-num_y // 2, num_y // 2):
            pos_x.append(spawn_x + (x * spacing))
            pos_y.append(spawn_y + (y * spacing))
            vel_x.append(0)
            vel_y.append(0)

#Signed distance field for a rect with no rotation
def sdf_box(px, py, cx, cy, hx, hy): #Point XY, Rect center XY, Rect lengths/2
    dx = abs(px - cx) - hx - particle_radius
    dy = abs(py - cy) - hy - particle_radius

    ax = max(dx, 0.0)
    ay = max(dy, 0.0)

    outside = math.sqrt(ax*ax + ay*ay)
    inside = min(max(dx, dy), 0.0)

    return outside + inside

generateParticles(10, 10, 20)

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    screen.fill("black")


    #drawing walls
    for wall in walls:
        #expected center at (400, 880)

        cx = wall["cx"]
        cy = wall["cy"]
        hx = wall["hx"]
        hy = wall["hy"]

        wall = (cx - hx, cy - hy, hx * 2, hy * 2)
        pygame.draw.rect(screen, "white", wall)
 
    #debugging
    if pygame.mouse.get_pressed()[0]:
        mouse_x, mouse_y = pygame.mouse.get_pos()
        #print(mouse_x, mouse_y)
        #print(dist)
        
        wall_dist = []
        for wall in walls:
            wall_dist.append(sdf_box(mouse_x, mouse_y, wall["cx"], wall["cy"], wall["hx"], wall["hy"]))
        
        dist = min(wall_dist)

        if dist < 0:
            colour = (255, 0, 0)
        else:
            colour = (0, 255, 0)
        pygame.draw.circle(screen, colour, [mouse_x, mouse_y], 10)

    #drawing + updating particles
    for particle in range(len(pos_x)):
        vel_y[particle] += gravity * dt
        pos_x[particle] -= vel_x[particle] * dt
        pos_y[particle] -= vel_y[particle] * dt

        wall_dist = []
        for wall in walls:
            wall_dist.append(sdf_box(pos_x[particle], pos_y[particle], wall["cx"], wall["cy"], wall["hx"], wall["hy"]))
        
        dist = min(wall_dist)
        
        if dist < 0:
            colour = (255, 0, 0)
        else:
            colour = (0, 180, 255)

        pygame.draw.circle(screen, colour, [pos_x[particle], pos_y[particle]], particle_radius)

    pygame.display.flip()

    dt = clock.tick(180) / 1000

pygame.quit()