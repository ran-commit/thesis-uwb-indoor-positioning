#!/usr/bin/env python3
import time
from smbus2 import SMBus

BUS, ADDR = 1, 0x60
bus = SMBus(BUS)

# PCA9685 init (1600 Hz)
bus.write_byte_data(ADDR, 0x00, 0x00); time.sleep(0.01)
bus.write_byte_data(ADDR, 0x00, (bus.read_byte_data(ADDR,0x00)&0x7F)|0x10)
bus.write_byte_data(ADDR, 0xFE, int(25_000_000/4096/1600 - 1))
bus.write_byte_data(ADDR, 0x00, 0xA1); time.sleep(0.01)

def pwm(ch, duty):
    b = 0x06 + 4*ch
    bus.write_byte_data(ADDR, b,   0)
    bus.write_byte_data(ADDR, b+1, 0)
    bus.write_byte_data(ADDR, b+2, duty & 0xFF)
    bus.write_byte_data(ADDR, b+3, duty >> 8)

# JetBot Adafruit Motor HAT v2 mapping
LEFT_PWM,  LEFT_FWD,  LEFT_BWD  = 8,  9, 10
RIGHT_PWM, RIGHT_FWD, RIGHT_BWD = 13, 12, 11

def set_motor(pwm_ch, fwd_ch, bwd_ch, speed):
    speed = max(-1.0, min(1.0, speed))
    duty = int(abs(speed) * 4095)
    if speed >= 0:
        pwm(fwd_ch, 4095); pwm(bwd_ch, 0)
    else:
        pwm(fwd_ch, 0);    pwm(bwd_ch, 4095)
    pwm(pwm_ch, duty)

def stop():
    pwm(LEFT_PWM, 0); pwm(RIGHT_PWM, 0)

try:
    print("Forward...");    set_motor(LEFT_PWM,LEFT_FWD,LEFT_BWD, 0.3); set_motor(RIGHT_PWM,RIGHT_FWD,RIGHT_BWD, 0.3); time.sleep(2)
    print("Backward...");   set_motor(LEFT_PWM,LEFT_FWD,LEFT_BWD,-0.3); set_motor(RIGHT_PWM,RIGHT_FWD,RIGHT_BWD,-0.3); time.sleep(2)
    print("Spin left...");  set_motor(LEFT_PWM,LEFT_FWD,LEFT_BWD,-0.3); set_motor(RIGHT_PWM,RIGHT_FWD,RIGHT_BWD, 0.3); time.sleep(1)
    print("Spin right..."); set_motor(LEFT_PWM,LEFT_FWD,LEFT_BWD, 0.3); set_motor(RIGHT_PWM,RIGHT_FWD,RIGHT_BWD,-0.3); time.sleep(1)
finally:
    print("Stop."); stop(); bus.close()
