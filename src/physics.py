import math


class Planet():
    def __init__(self, x, y, radius, gm, color):
        self.x = x
        self.y = y
        self.radius = radius
        self.gm = gm
        self.color = color


class Body():
    def __init__(self, x, y, vx, vy, radius=6):
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.radius = radius


def gravity(x, y, planets):
    ax = 0
    ay = 0
    for p in planets:
        dx = p.x - x
        dy = p.y - y
        r = math.sqrt(dx*dx + dy*dy)
        if r < p.radius*0.5: #이거 없으면 가까이 갔을때 튕겨나감
            r = p.radius*0.5
        a = p.gm / (r*r)
        ax = ax + a*dx/r
        ay = ay + a*dy/r
    return ax, ay


def euler(b,planets,dt):
    ax, ay = gravity(b.x, b.y, planets)
    b.x = b.x + b.vx*dt
    b.y = b.y + b.vy*dt
    b.vx = b.vx + ax*dt
    b.vy = b.vy + ay*dt


def semi_implicit(b,planets,dt):
    ax, ay = gravity(b.x, b.y, planets)
    b.vx = b.vx + ax*dt
    b.vy = b.vy + ay*dt
    b.x = b.x + b.vx*dt
    b.y = b.y + b.vy*dt


def verlet(b, planets, dt):
    ax1, ay1 = gravity(b.x, b.y, planets)
    b.x = b.x + b.vx*dt + 0.5*ax1*dt*dt
    b.y = b.y + b.vy*dt + 0.5*ay1*dt*dt
    ax2, ay2 = gravity(b.x, b.y, planets)
    # 평균
    b.vx = b.vx + 0.5*(ax1 + ax2)*dt
    b.vy = b.vy + 0.5*(ay1 + ay2)*dt


# 빼낀코드 https://prappleizer.github.io/Tutorials/RK4/RK4_Tutorial.html
def rk4(b, planets, dt):
    x = b.x
    y = b.y
    vx = b.vx
    vy = b.vy

    k1x = vx
    k1y = vy
    k1vx, k1vy = gravity(x, y, planets)

    k2x = vx + k1vx*dt/2
    k2y = vy + k1vy*dt/2
    k2vx, k2vy = gravity(x + k1x*dt/2, y + k1y*dt/2, planets)

    k3x = vx + k2vx*dt/2
    k3y = vy + k2vy*dt/2
    k3vx, k3vy = gravity(x + k2x*dt/2, y + k2y*dt/2, planets)

    k4x = vx + k3vx*dt
    k4y = vy + k3vy*dt
    k4vx, k4vy = gravity(x + k3x*dt, y + k3y*dt, planets)

    b.x = b.x + (k1x + 2*k2x + 2*k3x + k4x)*dt/6
    b.y = b.y + (k1y + 2*k2y + 2*k3y + k4y)*dt/6
    b.vx = b.vx + (k1vx + 2*k2vx + 2*k3vx + k4vx)*dt/6
    b.vy = b.vy + (k1vy + 2*k2vy + 2*k3vy + k4vy)*dt/6


names = ["euler", "semi-implicit", "verlet", "rk4"]

def step(b, planets, dt, method):
    if method == 0:
        euler(b, planets, dt)
    if method == 1:
        semi_implicit(b, planets, dt)
    if method == 2:
        verlet(b, planets, dt)
    if method == 3:
        rk4(b, planets, dt)


def energy(b, planets):
    ke = 0.5*(b.vx*b.vx + b.vy*b.vy)
    pe = 0
    for p in planets:
        r = math.sqrt((p.x-b.x)**2 + (p.y-b.y)**2)
        if r < 1:
            r = 1
        pe = pe - p.gm/r
    return ke + pe


def circle_hit(x1,y1,r1,x2,y2,r2):
    d2 = (x2-x1)**2 + (y2-y1)**2
    if d2 <= (r1+r2)**2:
        return True
    else:
        return False


def bounce(b, p, e=0.6):
    dx = b.x - p.x
    dy = b.y - p.y
    dist = math.sqrt(dx*dx + dy*dy)
    nx = dx/dist
    ny = dy/dist

    b.x = p.x + nx*(p.radius + b.radius)
    b.y = p.y + ny*(p.radius + b.radius)

    vn = b.vx*nx + b.vy*ny
    #print("bounce", vn)
    if vn < 0:
        b.vx = b.vx - (1+e)*vn*nx
        b.vy = b.vy - (1+e)*vn*ny
