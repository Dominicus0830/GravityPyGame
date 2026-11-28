import pygame
import physics
from physics import *
from math import sqrt
import sys

WHITE = (235, 235, 240)
GRAY = (130,135,150)
ORANGE = (230, 100, 40)
GREEN = (90,200,120)
RED =   (220, 70, 70)
YELLOW = (240, 200,80)
width, height = 1000, 700

dt = 1/120
power = 4
maxDrag = 120
max_time = 15

levels = [
    {
        "size": (1000, 700),
        "planets": [Planet(500, 380, 60, 3.0e6, (95,115,145))],
        "start": (100, 550),
        "target": (880, 300),
    },
    {
        "size": (1300, 910),
        "planets": [Planet(380, 560, 60, 3.0e6, (95,115,145)),
                    Planet(650, 300, 40, 1.4e6, (140,155,180)),
                    Planet(900, 620, 55, 2.6e6, (120,100,140)),
                    Planet(1080, 380, 35, 1.0e6, (140,155,180))],
        "start": (110, 780),
        "target": (1180, 200),
    },
    {
        "size": (1600, 1120),
        "planets": [Planet(360,300,50,2.2e6,(95,115,145)),
                    Planet(420,820,55,2.6e6,(120,100,140)),
                    Planet(760,560,70,4.0e6,(95,115,145)),
                    Planet(1100,280,45,1.8e6,(140,155,180)),
                    Planet(1180,830,50,2.2e6,(120,100,140))],
        "start": (110, 560),
        "target": (1480, 950),
    },
]

stage = 0
method = 2

planets = []
start = (0,0)
target = (0,0)
mapW, mapH = width, height
scale = 1
body = None
trail = []
state = "aim"
dragging = False
dragPos = (0,0)
t = 0


def reset():
    global planets, start, target, mapW, mapH, scale, body, trail, state, dragging, dragPos, t
    lv = levels[stage]
    planets = lv["planets"]
    start = lv["start"]
    target = lv["target"]
    mapW = lv["size"][0]
    mapH = lv["size"][1]
    scale = min(width/mapW, height/mapH)
    body = None
    trail = []
    state = "aim"
    dragging = False
    dragPos = start
    t = 0


def to_pixels(x,y):
    return int(x*scale), int(y*scale)


def getvelocity():
    dx = start[0] - dragPos[0]
    dy = start[1] - dragPos[1]
    d = sqrt(dx*dx + dy*dy)
    m = maxDrag / scale
    if d > m:
        dx = dx/d*m
        dy = dy/d*m
    vx = dx*power
    vy = dy*power
    return vx, vy


def preview():
    vx, vy = getvelocity()
    ghost = Body(start[0], start[1], vx, vy)
    pts = []
    for i in range(240):
        physics.step(ghost, planets, dt, method)
        hit = False
        for j in range(len(planets)):
            p = planets[j]
            if circle_hit(ghost.x, ghost.y, ghost.radius, p.x, p.y, p.radius) == True:
                hit = True
        if hit == True:
            break
        if i%6 == 0:
            pts.append((ghost.x, ghost.y))
    return pts


def main():
    global stage, method, body, trail, state, dragging, dragPos, t

    pygame.init()
    screen = pygame.display.set_mode([width,height])
    pygame.display.set_caption("gravity")
    font = pygame.font.SysFont("arial", 18)
    font2 = pygame.font.SysFont("arial", 40, bold=True)

    done = False
    clock = pygame.time.Clock()
    reset()

    while not done:

        clock.tick(60)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                done=True

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    done = True
                if event.key == pygame.K_1:
                    method = 0
                if event.key == pygame.K_2:
                    method = 1
                if event.key == pygame.K_3:
                    method = 2
                if event.key == pygame.K_4:
                    method = 3
                if event.key == pygame.K_r:
                    reset()
                if event.key == pygame.K_SPACE:
                    stage = stage + 1
                    if stage >= len(levels):
                        stage = 0
                    reset()

            if state == "aim":
                if event.type == pygame.MOUSEBUTTONDOWN:
                    if event.button == 1:
                        mx = event.pos[0]/scale
                        my = event.pos[1]/scale
                        if sqrt((mx-start[0])**2 + (my-start[1])**2) < 40/scale:
                            dragging = True
                            dragPos = (mx, my)
                if event.type == pygame.MOUSEMOTION:
                    if dragging == True:
                        dragPos = (event.pos[0]/scale, event.pos[1]/scale)
                if event.type == pygame.MOUSEBUTTONUP:
                    if event.button == 1 and dragging == True:
                        dragging = False
                        vx, vy = getvelocity()
                        print("shoot", vx, vy)
                        if sqrt(vx*vx + vy*vy) > 20:
                            body = Body(start[0], start[1], vx, vy)
                            state = "fly"
                            trail = []
                            t = 0

        if state == "fly":
            b = body
            for i in range(2):
                physics.step(b, planets, dt, method)
                t = t + dt

                for p in planets:
                    if circle_hit(b.x, b.y, b.radius, p.x, p.y, p.radius):
                        bounce(b, p)

                #목표 맞았는지
                if circle_hit(b.x, b.y, b.radius, target[0], target[1], 18/scale):
                    state = "clear"
                    break

            trail.append((b.x, b.y))
            #print(b.x, b.y, b.vx, b.vy)

            if b.x < -300 or b.x > mapW+300 or b.y < -300 or b.y > mapH+300:
                state = "fail"
            if t > max_time:
                state = "fail"

        screen.fill((12, 14, 28))

        for p in planets:
            pos = to_pixels(p.x, p.y)
            pygame.draw.circle(screen, (40, 45, 70), pos, int(p.radius*2*scale), 1)
            pygame.draw.circle(screen, (40, 45, 70), pos, int(p.radius*3*scale), 1)
            pygame.draw.circle(screen, (40, 45, 70), pos, int(p.radius*4*scale), 1)
            pygame.draw.circle(screen, p.color, pos, int(p.radius*scale))

        tpos = to_pixels(target[0], target[1])
        pygame.draw.circle(screen, WHITE, tpos, 18)
        pygame.draw.circle(screen, ORANGE, tpos, 13)
        pygame.draw.circle(screen, WHITE, tpos, 8)

        spos = to_pixels(start[0], start[1])
        pygame.draw.circle(screen, GRAY, spos, 14, 2)

        if state == "aim":
            if dragging == True:
                pygame.draw.line(screen, GRAY, spos, to_pixels(dragPos[0], dragPos[1]), 2)
                pp = preview()
                for i in range(len(pp)):
                    pygame.draw.circle(screen, (120, 120, 140), to_pixels(pp[i][0], pp[i][1]), 2)
            pygame.draw.circle(screen, YELLOW, spos, 6)

        if len(trail) > 1:
            pts = []
            for i in range(len(trail)):
                pts.append(to_pixels(trail[i][0], trail[i][1]))
            pygame.draw.lines(screen, ORANGE, False, pts, 2)
        if body != None:
            pygame.draw.circle(screen, YELLOW, to_pixels(body.x, body.y), 6)

        screen.blit(font.render("stage " + str(stage+1) + "   " + names[method], True, WHITE), (10, 10))

        if state == "clear":
            img = font2.render("CLEAR", True, GREEN)
            screen.blit(img, (width//2 - img.get_width()//2, height//2 - 20))
        else:
            if state == "fail":
                img = font2.render("MISS", True, RED)
                screen.blit(img, (width//2 - img.get_width()//2, height//2 - 20))

        pygame.display.flip()

    pygame.quit()
    sys.exit()


main()