from vpython import *
import serial
import random

# ---------------- SERIAL ----------------
ser = serial.Serial('/dev/cu.usbserial-110', 9600, timeout=0.01)

# ---------------- SCENE ----------------
scene.width = 1000
scene.height = 600
scene.background = vector(0.1, 0.1, 0.1)
scene.camera.pos = vector(0, 5, -10)
scene.camera.axis = vector(0, -2, 10)

# ---------------- ROAD ----------------
road = box(pos=vector(0, -1, 0), size=vector(8, 0.05, 80), color=color.black)

lane_marks = []
for i in range(-40, 40, 4):
    lane_marks.append(box(pos=vector(0, -0.97, i),
                          size=vector(0.3, 0.02, 2),
                          color=color.white))

left_line = box(pos=vector(-2.5, -0.96, 0), size=vector(0.2, 0.02, 80), color=color.yellow)
right_line = box(pos=vector(2.5, -0.96, 0), size=vector(0.2, 0.02, 80), color=color.yellow)

# ---------------- LIGHTS ----------------
lights = []
for z in range(-40, 50, 8):
    poleL = cylinder(pos=vector(-3.8, -1, z), axis=vector(0, 2.5, 0), radius=0.05)
    lampL = sphere(pos=poleL.pos + vector(0, 2.5, 0), radius=0.12, emissive=True, color=color.yellow)

    poleR = cylinder(pos=vector(3.8, -1, z), axis=vector(0, 2.5, 0), radius=0.05)
    lampR = sphere(pos=poleR.pos + vector(0, 2.5, 0), radius=0.12, emissive=True, color=color.yellow)

    lights += [poleL, lampL, poleR, lampR]

# ---------------- BUILDINGS ----------------
buildings = []
for z in range(-40, 80, 12):
    buildings.append(box(pos=vector(-6, 1, z), size=vector(3, 3, 3),
                         color=vector(random.random(), random.random(), random.random())))
    buildings.append(box(pos=vector(6, 1, z), size=vector(3, 3, 3),
                         color=vector(random.random(), random.random(), random.random())))

# ---------------- PLAYER CAR ----------------
car = box(pos=vector(0, -0.7, -6), size=vector(1.2, 0.4, 2.2), color=color.red)

# ---------------- VARIABLES ----------------
speed = 0.22
enemy_speed = 0.09
enemies = []
spawn_timer = 0
game_running = False

title = label(pos=vector(0, 1, 0), text="FERRARI SENSOR RACER\nPress SPACE to Start",
              height=30, box=False, color=color.red)

# ---------------- CONTROLS ----------------
def keydown(evt):
    global game_running
    if evt.key == ' ':
        restart()

scene.bind('keydown', keydown)

# ---------------- FUNCTIONS ----------------
def restart():
    global game_running, enemies, speed
    title.visible = False
    for e in enemies:
        e.visible = False
    enemies = []
    car.pos = vector(0, -0.7, -6)
    speed = 0.22
    game_running = True

def spawn_enemy():
    lane = random.choice([-2, 0, 2])
    e = box(pos=vector(lane, -0.7, 40), size=vector(1.2, 0.4, 2.2), color=color.blue)
    enemies.append(e)

# ---------------- LOOP ----------------
ax = ay = 0

while True:
    rate(120)

    if game_running:
        # Serial read fast
        try:
            line = ser.readline().decode().strip()
            if "," in line:
                ax, ay = map(float, line.split(","))
        except:
            pass

        # Steering
        car.pos.x += ay * 0.12
        car.pos.x = max(-2.2, min(2.2, car.pos.x))

        # Speed from forward/back tilt
        target_speed = 0.22 + (-ax * 0.01)
        target_speed = max(0.18, min(0.34, target_speed))
        speed += (target_speed - speed) * 0.08

        # Move road
        road.pos.z -= speed
        for m in lane_marks:
            m.pos.z -= speed
            if m.pos.z < -40:
                m.pos.z += 80

        for l in lights:
            l.pos.z -= speed
            if l.pos.z < -40:
                l.pos.z += 80

        for b in buildings:
            b.pos.z -= speed
            if b.pos.z < -40:
                b.pos.z += 120

        # Spawn enemies
        spawn_timer += 1
        if spawn_timer > 35:
            spawn_enemy()
            spawn_timer = 0

        # Enemy movement + crash
        for e in enemies[:]:
            e.pos.z -= enemy_speed
            if mag(e.pos - car.pos) < 1.2:
                game_running = False
                title.text = "CRASH! GAME OVER\nPress SPACE to Restart"
                title.visible = True
            if e.pos.z < -10:
                e.visible = False
                enemies.remove(e)