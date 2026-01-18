from vpython import *
import serial
import random

ser = serial.Serial('/dev/cu.usbserial-110', 9600, timeout=0.01)

scene.width = 1000
scene.height = 600
scene.background = vector(0.1, 0.1, 0.1)

scene.camera.pos = vector(0, 5, -10)
scene.camera.axis = vector(0, -2, 10)

# ROAD
road = box(pos=vector(0, -1, 0), size=vector(8, 0.05, 80), color=color.black)

lane_marks = []
for i in range(-40, 40, 4):
    lane_marks.append(box(pos=vector(0, -0.97, i),
                          size=vector(0.3, 0.02, 2),
                          color=color.white))

left_line = box(pos=vector(-2.5, -0.96, 0), size=vector(0.2, 0.02, 80), color=color.yellow)
right_line = box(pos=vector(2.5, -0.96, 0), size=vector(0.2, 0.02, 80), color=color.yellow)

# PLAYER
car = box(pos=vector(0, -0.7, -6), size=vector(1.2, 0.4, 2.2), color=color.red)

speed_player = 0.18
speed_enemy = 0.08

enemies = []
spawn_timer = 0
game_running = False
game_over_label = None

# MENU
title = label(pos=vector(0,2,0), text="FERRARI SENSOR RACER", height=40, box=False, color=color.red)
info = label(pos=vector(0,1,0), text="Press START to Play", height=20, box=False)

def start_game(b):
    global game_running
    title.visible = False
    info.visible = False
    b.visible = False
    game_running = True

start_btn = button(text="START GAME", bind=start_game)

def restart_game(b):
    global game_running, game_over_label, enemies
    for e in enemies:
        e.visible = False
    enemies.clear()
    car.pos = vector(0,-0.7,-6)
    game_over_label.visible = False
    b.visible = False
    game_running = True

restart_btn = button(text="RESTART", bind=restart_game)
restart_btn.visible = False

def spawn_enemy():
    e = box(size=vector(1.2,0.4,2.2), color=color.blue)
    e.pos = vector(random.choice([-2,0,2]), -0.7, 40)
    enemies.append(e)

while True:
    rate(120)

    if game_running:

        # SERIAL STEERING
        if ser.in_waiting:
            try:
                line = ser.readline().decode().strip()
                parts = line.split(",")
                if len(parts) == 2:
                    ay = float(parts[1])
                    car.pos.x += ay * 0.15
            except:
                pass

        car.pos.x = max(-2.3, min(2.3, car.pos.x))

        # MOVE ROAD
        road.pos.z -= speed_player
        for m in lane_marks:
            m.pos.z -= speed_player
            if m.pos.z < -40:
                m.pos.z += 80

        # SPAWN
        spawn_timer += 1
        if spawn_timer > 40:
            spawn_enemy()
            spawn_timer = 0

        # ENEMIES
        for e in enemies[:]:
            e.pos.z -= speed_enemy

            if mag(e.pos-car.pos) < 1.3:
                game_running = False
                restart_btn.visible = True
                game_over_label = label(pos=vector(0,1,0),
                                        text="💥 GAME OVER",
                                        height=30,
                                        color=color.red)

            if e.pos.z < -10:
                e.visible = False
                enemies.remove(e)