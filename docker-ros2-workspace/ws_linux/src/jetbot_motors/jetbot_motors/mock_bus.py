#!/usr/bin/env python3
"""
Mock I2C bus and bus factory.

Set JETBOT_MOCK=1 in the environment to get a MockBus instead of a
real SMBus. The MockBus records every write so tests can inspect what
would have been sent to the chip.
"""

import os
from smbus2 import SMBus


class MockBus:
    """Stand-in for SMBus so the node runs without hardware."""

    def __init__(self):
        self.writes = []     # every (address, register, value) we would have sent

    def read_byte_data(self, address, register):
        return 0

    def write_byte_data(self, address, register, value):
        self.writes.append((address, register, value))

    def close(self):
        pass


def open_bus(bus_number):
    """Return a real SMBus, or MockBus if JETBOT_MOCK is set."""

    if os.environ.get("JETBOT_MOCK"):
        return MockBus()
    return SMBus(bus_number)