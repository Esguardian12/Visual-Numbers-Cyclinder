import pygame, random, sys, math, time
pygame.init()
W, H = 1000, 700
screen = pygame.display.set_mode((W,H))
pygame.display.set_caption("Cylinder Cake Slice")
clock = pygame.time.Clock()
BG = (0, 0, 0)
CAKE_COLOR = (0, 200, 0)
KNIFE_COLOR = (220, 220, 220)
FONT = pygame.font.SysFont("Consolas", 20)
GRAVITY = 0.5
FORM_TIME = 5.0
PAUSE_AFTER_FORM = 0.8
KNIFE_SPEED = 400
def project3D(x, y, z, cam_z=900):
    f = cam_z / (cam_z + z)
    px = W/2 + (x - W/2) * f
    py = H/2 + (y - H/2) * f
    return px, py, f
class Digit3D:
    def __init__(self, tx, ty, tz):
        self.tx = float(tx)
        self.ty = float(ty)
        self.tz = float(tz)
        pad = 200
        side = random.choice(['t','b','l','r','f','k'])
        if side == 't':
            self.x=random.uniform(-pad,W+pad)
            self.y=-random.uniform(80,350)
            self.z=random.uniform(-80,80)
        elif side == 'b':
            self.x=random.uniform(-pad,W+pad)
            self.y=H+random.uniform(80,350)
            self.z=random.uniform(-80,80)
        elif side == 'l': 
            self.x=random.uniform(80,350)
            self.y=random.uniform(-pad,H+pad)
            self.z=random.uniform(-80,80)
        elif side =='r':
            self.x=W+random.unifrom(80,350)
            self.y=random.uniform(-pad,H+pad)
            self.z=-250
        else:
            self.x=random.uniform(-pad,W+pad)
            self.y=random.unifrom(-pad,H+pad)
            self.z=250
        self.vx=self.vy=self.vz=0.0
        self.vx_phys=self.vy_phys=self.vz=0.0
        self.freed=False
        self.char=str(random.randint(0,9))
    def update_toward(self, t):
        if self.freed:
            self.vy_phs += GRAVITY
            self.x += self.vx_phys
            self.y += self.vy_phys
            self.z += self.vz_phys
            return
        ease = t*t*t
        self.vx +=(self.tx - self.x) * ease * 0.04
        self.vy +=(self.ty - self.y) * ease * 0.04
        self.vz +=(self.tz - self.z) * ease * 0.04
        self.vx *= 0.90
        self.vy *= 0.90
        self.vz *= 0.90
        self.x += self.vx
        self.y += self.vy
        self.z += self.vz
    def update_physics(self):
         if self.freed: 
            self.vy_phys += GRAVITY
            self.x += self.vx_phys
            self.y += self.vy_phys
            self.z += self.vz_phys
    def draw(self, surf):
        px, py, f = project3D(self.x, self.y, self.z)
        surf.blit(FONT.render(self.char, True, CAKE_COLOR), (int(px), int(py)))
    def release(self, vx, vy, vz):
        if not self.freed:
            self.freed=True
            self.vx_phys=vx+random.uniform(-1,1)
            self.vy_phys=vy+random.uniform(-1,1)
            self.vz_phys=vz+random.uniform(-1,1)
def build_cyclinder_cake(center_x, center_y, radius, height, layers):
    digits = []
    layer_h = height/layers
    for layer in range(layers):
        y = center_y + height/2 - layer * layer_h
        circumference = int(radius * math.pi)
        for i in range(circumference):
            angle = (i/circumference)*2*math.pi
            x = center_x + radius * math.cos(angle)
            z = radius * math.sin(angle)
            digits.append(Digit3D(x, y, z))
        return digits
class Knife:
    def __init__(self, cake_top_y, cx):
        self.width = 7
        self.active = False
        self.done = False
        self.x = cx
        self.y = cake_top_y - 260
        self.z = 0
        self.end_y = cake_top_y + 300
        self.speed = KNIFE_SPEED
    def start(self):
        self.active = True
        self.done = False
    def update(self, dt):
        if not self.active: return
        dy = self.end_y - self.y 
        if abs(dy)<2:
            self.y = self.end_y
            self.active = False
            self.done = True
        else:
            self.y += self.speed*dt 
    def draw(self, surf):
        if not self.active and not self.done: return
        pygame.draw.line(surf, KNIFE_COLOR,(self.x,self.y),(self.x,self.y+60),)
    def get_line(self):
        return self.x,self.y,self.x,self.y+60
def run():
    center_x = W//2
    center_y = H//2+70
    radius = 150
    height = 220
    layers = 12
    digits = build_cyclinder_cake(center_x, center_y, radius, height, layers)
    knife = Knife(center_y-height/2,center_x)
    start = time.time()
    formed = False 
    auto_cut = 0.0
    last = time.time()
    running = True
    while running:
        now = time.time()
        dt = now-last
        last = now
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if ev.type == pygame.KEYDOWN:
                if ev.key == pygame.K_ESCAPE:
                    pygame.quit();sys.exit()
                if ev.key == pygame.K_SPACE:
                    if not knife.active and not knife.done:
                        knife.start()
        elapsed = now-start
        t = min(1.0,elapsed/FORM_TIME)
        if not formed:
            for d in digits:
                d.update_toward(t)
            if t >= 1.0:
                formed = True
                auto_cut = 0.0
        else:
            if not knife.active and not knife.done:
                auto_cut += dt
                if auto_cut > PAUSE_AFTER_FORM:
                    knife.start()
        knife.update(dt)
        if knife.active or knife.done:
            kx,ky1,kx2,ky2 = knife.get_line()
            for d in digits:
                if not d.freed and ky1 <= d.y <= ky2:
                    vx = (d.x-center_x)*0.05
                    vz = (d.z-0)*0.05
                    d.release(vx,0,vz)
        for d in digits:
            d.update_physics()
        screen.fill(BG)
        digits_sorted = sorted (digits, key = lambda x:x.z, reverse = True)
        for d in digits_sorted:
            d.draw(screen)
        knife.draw(screen)            
pygame.display.flip()
clock.tick(60)
pygame.quit()