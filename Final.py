from gpiozero import DistanceSensor, Servo, RGBLED, Buzzer, OutputDevice
from time import sleep

COMMON_ANODE = True
sensor = DistanceSensor(echo=24, trigger=23, max_distance=1.0)
servo = Servo(18)
led = RGBLED(red=12, green=16, blue=20)
buzzer = Buzzer(21)
laser = OutputDevice(17)

OUTER = 0.75
MID = 0.50
INNER = 0.25
CRITICAL = 0.15
def set_color(r, g, b):
    if COMMON_ANODE:
        led.color = (1 - r, 1 - g, 1 - b)
    else:
        led.color = (r, g, b)
def set_outputs(distance):
    buzzer.off()
    laser.off()

    # SEARCH
    if distance > OUTER:
        set_color(0, 1, 0)

    # OUTER 
    elif distance > MID:
        set_color(1, 1, 0)

    # MID 
    elif distance > INNER:
        set_color(1, 1, 0)

    # INNER 
    elif distance > CRITICAL:
        set_color(1, 0, 0)  
        buzzer.on()
    # CRITICAL 
    else:
        set_color(1, 0, 0)  
        buzzer.on()
        laser.on()

SCAN_POSITIONS = [-1, -0.5, 0, 0.5, 1]
STEP = 0.1
DELAY = 0.25


def get_distance():
    sleep(0.05)
    return sensor.distance

def scan_for_target():
    for pos in SCAN_POSITIONS:
        servo.value = pos
        sleep(DELAY)

        dist = get_distance()
        set_outputs(dist)

        if dist < OUTER:
            return pos

    return None

def track_target(start_pos):
    servo.value = start_pos

    while True:
        dist_center = get_distance()
        set_outputs(dist_center)

        if dist_center > OUTER:
            return

        left_pos = max(-1, servo.value - STEP)
        servo.value = left_pos
        sleep(DELAY)
        dist_left = get_distance()

        right_pos = min(1, servo.value + STEP)
        servo.value = right_pos
        sleep(DELAY)
        dist_right = get_distance()

        if dist_left < dist_center and dist_left < dist_right:
            servo.value = left_pos
        elif dist_right < dist_center:
            servo.value = right_pos

try:
    while True:
        pos = scan_for_target()

        if pos is not None:
            track_target(pos)

except KeyboardInterrupt:
    print("Stopping...")

finally:
    led.off()
    buzzer.off()
    laser.off()
    servo.detach()
