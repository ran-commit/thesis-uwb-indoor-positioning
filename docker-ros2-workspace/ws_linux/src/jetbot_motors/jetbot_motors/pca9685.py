#!/usr/bin/env python3
"""
PCA9685 16-channel PWM driver.

Register names and function names match Adafruit's
Adafruit_PWM_Servo_Driver.py. Register addresses and bit meanings
are from the NXP PCA9685 datasheet (Table 4, §7.3.1, §7.3.3).

This module knows nothing about ROS. It takes a `bus` object
(anything with read_byte_data / write_byte_data / close) so that
callers can pass a real SMBus or a mock.
"""

import time

# ---------------------------------------------------------------------------
# PCA9685 register map
# ---------------------------------------------------------------------------

PCA9685_ADDRESS = 0x60

MODE1    = 0x00
MODE2    = 0x01
PRESCALE = 0xFE

# Each channel has 4 consecutive registers: ON_L, ON_H, OFF_L, OFF_H.
# Channel N's ON_L lives at LED0_ON_L + 4*N.
LED0_ON_L  = 0x06
LED0_ON_H  = 0x07
LED0_OFF_L = 0x08
LED0_OFF_H = 0x09

# MODE1 bits (datasheet §7.3.1)
RESTART = 0x80
SLEEP   = 0x10
AI      = 0x20
ALLCALL = 0x01

# Chip constants
OSCILLATOR_HZ = 25_000_000
COUNTER_STEPS = 4096
MAX_DUTY      = 4095
FULL_ON       = 4096
LOW_BYTE_MASK = 0xFF


# ---------------------------------------------------------------------------
# Functions
# ---------------------------------------------------------------------------

def set_pwm_frequency(bus, freq):
    """Set the chip's PWM frequency in Hz. (Adafruit: setPWMFreq)"""

    old_mode = bus.read_byte_data(PCA9685_ADDRESS, MODE1)

    # Sleep the chip so the prescaler can be changed safely.
    bus.write_byte_data(PCA9685_ADDRESS, MODE1, (old_mode & 0x7F) | SLEEP)
    time.sleep(0.005)

    # prescale = oscillator / (4096 * freq) - 1     (datasheet §7.3.1)
    prescale = int(OSCILLATOR_HZ / COUNTER_STEPS / freq - 1)
    bus.write_byte_data(PCA9685_ADDRESS, PRESCALE, prescale)

    # Wake the chip, then pulse RESTART so the new prescaler takes effect.
    awake_mode = old_mode & ~SLEEP
    bus.write_byte_data(PCA9685_ADDRESS, MODE1, awake_mode)
    time.sleep(0.005)
    bus.write_byte_data(PCA9685_ADDRESS, MODE1, awake_mode | RESTART)


def set_pwm(bus, channel, on, off):
    """Set one channel's ON/OFF counts (0..4095). (Adafruit: setPWM)"""

    base = LED0_ON_L + 4 * channel

    bus.write_byte_data(PCA9685_ADDRESS, base,     on  & LOW_BYTE_MASK)
    bus.write_byte_data(PCA9685_ADDRESS, base + 1, on  >> 8)
    bus.write_byte_data(PCA9685_ADDRESS, base + 2, off & LOW_BYTE_MASK)
    bus.write_byte_data(PCA9685_ADDRESS, base + 3, off >> 8)


def set_pin(bus, channel, value):
    """Drive one channel fully on (1) or fully off (0). (Adafruit: setPin)"""

    if value == 0:
        set_pwm(bus, channel, 0, FULL_ON)    # always off
    else:
        set_pwm(bus, channel, FULL_ON, 0)    # always on
