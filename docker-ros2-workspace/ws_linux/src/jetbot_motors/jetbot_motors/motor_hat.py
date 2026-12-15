#!/usr/bin/env python3
"""
Adafruit Motor HAT motor abstraction.

Channel mapping matches the Adafruit Motor HAT / JetBot motor.py:

    (PWM channel, forward channel, backward channel)

The PWM channel controls speed; the forward and backward channels
control direction by being driven fully on/off.
"""

from .pca9685 import set_pwm, set_pin, MAX_DUTY


# Motor HAT wiring: (PWM channel, forward channel, backward channel)
DC_MOTORS = (
    (8, 9, 10),     # motor 0 = left
    (13, 12, 11),   # motor 1 = right
)

LEFT  = 0
RIGHT = 1


def set_motor_speed(bus, motor_index, speed):
    """Drive one motor at speed in -1.0 .. 1.0."""

    if speed > 1.0:
        speed = 1.0
    if speed < -1.0:
        speed = -1.0

    pwm_channel, forward_channel, backward_channel = DC_MOTORS[motor_index]
    duty = int(abs(speed) * MAX_DUTY)

    if speed >= 0:
        set_pin(bus, forward_channel, 1)
        set_pin(bus, backward_channel, 0)
    else:
        set_pin(bus, forward_channel, 0)
        set_pin(bus, backward_channel, 1)

    set_pwm(bus, pwm_channel, 0, duty)


def stop_all_motors(bus):
    """Stop both motors."""
    set_motor_speed(bus, LEFT, 0.0)
    set_motor_speed(bus, RIGHT, 0.0)