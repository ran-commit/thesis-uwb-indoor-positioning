#!/usr/bin/env python3
import time
from smbus2 import SMBus

# ---------------------------------------------------------------------------
# PCA9685 register map
# (names match Adafruit's Adafruit_PWM_Servo_Driver.py; addresses from the
#  NXP datasheet Table 4)
# ---------------------------------------------------------------------------

PCA9685_ADDRESS = 0x60
I2C_BUS = 1

MODE1   = 0x00
MODE2   = 0x01
PRESCALE = 0xFE

# Each channel has 4 consecutive registers: ON_L, ON_H, OFF_L, OFF_H.
# Channel N's ON_L lives at LED0_ON_L + 4*N.
LED0_ON_L  = 0x06
LED0_ON_H  = 0x07
LED0_OFF_L = 0x08
LED0_OFF_H = 0x09

# Bit masks inside MODE1 (datasheet §7.3.1)
RESTART = 0x80
SLEEP   = 0x10
AI      = 0x20      # auto-increment register pointer
ALLCALL = 0x01

# Chip constants
OSCILLATOR_HZ = 25_000_000
COUNTER_STEPS = 4096          # 12-bit counter
MAX_DUTY      = 4095          # largest valid compare value
FULL_ON       = 4096          # special value: sets the "full on" bit


# ---------------------------------------------------------------------------
# Motor HAT wiring (from Adafruit Motor HAT / JetBot motor.py)
# Each entry is (PWM channel, forward channel, backward channel).
# ---------------------------------------------------------------------------

DC_MOTORS = (
    (8, 9, 10),     # motor 0 = left
    (13, 12, 11),   # motor 1 = right
)

LEFT  = 0
RIGHT = 1


# ---------------------------------------------------------------------------
# Low-level PCA9685 driver
# ---------------------------------------------------------------------------

def set_pwm_frequency(bus, freq):
    """Set the chip's PWM frequency in Hz. (Adafruit: setPWMFreq)"""

    # Sleep the chip so the prescaler can be changed safely.
    old_mode = bus.read_byte_data(PCA9685_ADDRESS, MODE1)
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

    bus.write_byte_data(PCA9685_ADDRESS, base,     on & 0xFF)
    bus.write_byte_data(PCA9685_ADDRESS, base + 1, on >> 8)
    bus.write_byte_data(PCA9685_ADDRESS, base + 2, off & 0xFF)
    bus.write_byte_data(PCA9685_ADDRESS, base + 3, off >> 8)


def set_pin(bus, channel, value):
    """
    Drive one channel fully on or fully off. (Adafruit: setPin)

    Uses the chip's dedicated FULL_ON / FULL_OFF bits rather than a
    compare value: writing 4096 (0x1000) to the ON register sets bit 4
    of LEDn_ON_H, which the datasheet defines as "channel always on".
    """

    if value == 0:
        set_pwm(bus, channel, 0, FULL_ON)    # always off
    else:
        set_pwm(bus, channel, FULL_ON, 0)    # always on


# ---------------------------------------------------------------------------
# Motor layer
# ---------------------------------------------------------------------------

def set_motor_speed(bus, motor_index, speed):
    """
    Drive one motor. speed is in -1.0 .. 1.0.
    (Adafruit: DCMotor.setSpeed + run(FORWARD / BACKWARD / RELEASE))
    """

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


def stop_all(bus):
    """Stop both motors. (Adafruit: DCMotor.run(RELEASE) on each.)"""
    set_motor_speed(bus, LEFT, 0.0)
    set_motor_speed(bus, RIGHT, 0.0)


# ---------------------------------------------------------------------------
# Demo
# ---------------------------------------------------------------------------

def main():
    bus = SMBus(I2C_BUS)
    set_pwm_frequency(bus, 1600)

    try:
        print("Forward...")
        set_motor_speed(bus, LEFT, 0.3)
        set_motor_speed(bus, RIGHT, 0.3)
        time.sleep(2)

        print("Backward...")
        set_motor_speed(bus, LEFT, -0.3)
        set_motor_speed(bus, RIGHT, -0.3)
        time.sleep(2)

        print("Spin left...")
        set_motor_speed(bus, LEFT, -0.3)
        set_motor_speed(bus, RIGHT, 0.3)
        time.sleep(1)

        print("Spin right...")
        set_motor_speed(bus, LEFT, 0.3)
        set_motor_speed(bus, RIGHT, -0.3)
        time.sleep(1)

    finally:
        print("Stop.")
        stop_all(bus)
        bus.close()


if __name__ == "__main__":
    main()