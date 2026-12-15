#!/usr/bin/env python3
"""
ROS 2 node that subscribes to /cmd_vel and drives the JetBot motors.

Parameters (declared below, typically set via config/motor_params.yaml):
    i2c_bus            - I2C bus number (default 1)
    pwm_frequency      - PCA9685 PWM frequency in Hz (default 1600)
    max_linear_speed   - m/s at which motors hit full speed (default 0.3)
    max_angular_speed  - rad/s at which motors hit full speed (default 1.0)
    cmd_timeout        - seconds without cmd_vel before motors stop (default 0.5)
"""

import time
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist

from .pca9685 import set_pwm_frequency
from .motor_hat import set_motor_speed, stop_all_motors, LEFT, RIGHT
from .mock_bus import open_bus


def clamp(value, low, high):
    if value < low:
        return low
    if value > high:
        return high
    return value


class JetBotMotors(Node):
    def __init__(self):
        super().__init__('jetbot_motors')

        # Declare parameters before reading them.
        self.declare_parameter('i2c_bus', 1)
        self.declare_parameter('pwm_frequency', 1600)
        self.declare_parameter('max_linear_speed', 0.3)
        self.declare_parameter('max_angular_speed', 1.0)
        self.declare_parameter('cmd_timeout', 0.5)

        i2c_bus       = self.get_parameter('i2c_bus').value
        pwm_frequency = self.get_parameter('pwm_frequency').value
        self.max_linear  = self.get_parameter('max_linear_speed').value
        self.max_angular = self.get_parameter('max_angular_speed').value
        self.cmd_timeout = self.get_parameter('cmd_timeout').value

        # Set up the hardware (or mock) bus.
        self.bus = open_bus(i2c_bus)
        set_pwm_frequency(self.bus, pwm_frequency)
        stop_all_motors(self.bus)

        self.stopped = True
        self.last_cmd_time = time.monotonic()

        self.create_subscription(Twist, 'cmd_vel', self.on_cmd_vel, 10)
        self.create_timer(0.1, self.watchdog)

        self.get_logger().info(
            f'Listening on /cmd_vel '
            f'(max_linear={self.max_linear}, max_angular={self.max_angular})'
        )

    def on_cmd_vel(self, msg):
        self.stopped = False
        self.last_cmd_time = time.monotonic()

        # Normalize to -1.0 .. 1.0 for each axis.
        linear  = clamp(msg.linear.x  / self.max_linear,  -1.0, 1.0)
        angular = clamp(msg.angular.z / self.max_angular, -1.0, 1.0)

        # Differential drive mixing:
        #   +angular.z = turn left  -> left slower, right faster
        #   +linear.x  = forward    -> both faster
        set_motor_speed(self.bus, LEFT,  linear - angular)
        set_motor_speed(self.bus, RIGHT, linear + angular)

    def watchdog(self):
        """Stop the motors if we haven't heard a command recently."""
        if time.monotonic() - self.last_cmd_time > self.cmd_timeout:
            if not self.stopped:
                stop_all_motors(self.bus)
                self.stopped = True

    def shutdown(self):
        stop_all_motors(self.bus)
        self.bus.close()


def main():
    rclpy.init()
    node = JetBotMotors()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.shutdown()
        node.destroy_node()
        try:
            rclpy.shutdown()
        except Exception:
            pass


if __name__ == '__main__':
    main()