import pygame
import physics
from physics import *
from math import sqrt

def run():
    pygame.init()
    screen = pygame.display.set_mode([1000, 700])
    pygame.display.set_caption("compare")
    clock = pygame.time.Clock()

    p = Planet(500, 370, 30, 2.0e6, (95, 115, 145))
    r = 150
    dt = 0.05
    # 크게 크게ㅔㅔㅔㅔㅔ
    colors = [(220, 70, 70), (240, 200, 80), (90, 200, 120), (80, 140, 230)]

    v = sqrt(p.gm / r)
    bodies = []
    trails = []
    e0 = []
    for i in range(4):
        b = Body(p.x + r, p.y, 0, -v, 5)
        bodies.append(b)
        trails.append([])
        e0.append(energy(b, [p]))
    time = 0

    done = False
    while not done:
        clock.tick(60)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                done = True

        for k in range(2):
            for i in range(4):
                physics.step(bodies[i], [p], dt, i)
            time = time + dt
        for i in range(4):
            trails[i].append((bodies[i].x, bodies[i].y))
            if len(trails[i]) > 2000:
                trails[i].pop(0)

        screen.fill((12, 14, 28))
        pygame.draw.circle(screen, (70, 70 , 100), (p.x, p.y), r, 1)
        pygame.draw.circle(screen, p.color, (p.x, p.y), p.radius)
        for i in range(4):
            if len(trails[i]) > 1:
                pygame.draw.lines(screen, colors[i], False, trails[i], 1)
            pygame.draw.circle(screen, colors[i], (int(bodies[i].x), int(bodies[i].y)), 5)
        pygame.display.flip()

    print("time", round(time, 1))
    for i in range(4):
        b = bodies[i]
        err = (energy(b, [p]) - e0[i]) / abs(e0[i])  * 100
        dist = sqrt( (b.x - p.x) ** 2 + (b.y - p.y) ** 2)
        print(names[i], "E변화", round(err, 3), "%", "반지름", round(dist, 1))

    pygame.quit()


if __name__ == "__main__":
    run()
