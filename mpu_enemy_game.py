from vpython import *
import serial
from serial import SerialException
import random

# SERIAL (your Arduino port)
ser = serial.Serial('/dev/cu.usbserial-110', 9600)

scene.background = color.gray(0.15)
scene.width = 900
scene.height = 600

# TOP CAMERA VIEW
scene.camera.pos = vector(0, 8, 0)
scene.camera.axis = vector(0, -8, 0)
scene.up = vector(0, 0, -1)

arena_size = 6

# Ground
ground = box(pos=vector(0, -1, 0),
             size=vector(arena_size, 0.2, arena_size),
             texture=textures.wood)

# Player Ball
ball = sphere(radius=0.3, color=color.cyan)
ball.pos = vector(0, -0.6, 0)

# Walls / Buildings
box(pos=vector(-3, 0, 0), size=vector(0.2, 2, 6), texture=textures.stones)
box(pos=vector(3, 0, 0), size=vector(0.2, 2, 6), texture=textures.stones)
box(pos=vector(0, 0, 3), size=vector(6, 2, 0.2), texture=textures.stones)

hits = 0
enemies = []

label_hits = label(pos=vector(0, 2.5, 0),
                   text="Hits: 0/3",
                   height=20,
                   box=False)

ax = 0.0
ay = 0.0


def spawn_enemy():
    e_ball = sphere(radius=0.3, color=color.red)
    e_ball.pos = vector(random.uniform(-2.5, 2.5), -0.6, 3)
    e_ball.velocity = vector(0, 0, -0.03)
    enemies.append(e_ball)


spawn_timer = 0

while True:
    rate(100)

    # SERIAL READ
    try:
        line = ser.readline().decode().strip()
        ax, ay = map(float, line.split(","))
    except SerialException as err:
        print("Serial error:", err)
    except ValueError:
        pass

    # BALL CONTROL
    ball.pos.x += ay * 0.05
    ball.pos.z += ax * 0.05

    ball.pos.x = max(-2.7, min(2.7, ball.pos.x))
    ball.pos.z = max(-2.7, min(2.7, ball.pos.z))

    # ENEMY SPAWN
    spawn_timer += 1
    if spawn_timer > 80:
        spawn_enemy()
        spawn_timer = 0

    # COLLISION
    for e_ball in enemies[:]:
        e_ball.pos += e_ball.velocity

        if mag(e_ball.pos - ball.pos) < 0.6:
            hits += 1
            label_hits.text = f"Hits: {hits}/3"
            e_ball.visible = False
            enemies.remove(e_ball)

            if hits >= 3:
                label(pos=vector(0, 0, 0),
                      text="GAME OVER",
                      height=40,
                      color=color.red)
                sleep(2)
                hits = 0
                ball.pos = vector(0, -0.6, 0)
                label_hits.text = "Hits: 0/3"