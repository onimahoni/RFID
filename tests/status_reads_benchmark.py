#!/usr/bin/env python3
"""Measure status reads only, not NFC latency. Close NFC apps; power Grove/I2C first."""
from smbus2 import SMBus, i2c_msg
import statistics, time, json
with SMBus(1) as bus:
    def read(reg, length=1):
        write, result = i2c_msg.write(0x50, [reg | 0x40]), i2c_msg.read(0x50, length)
        bus.i2c_rdwr(write, result)
    def original():
        for _ in range(2):
            for reg in (0x1a, 0x1b, 0x1c, 0x1d): read(reg)
        read(0x1e); read(0x1f)
    def first():
        read(0x1c); read(0x1a, 2); read(0x1d); read(0x1e, 2)
    def second():
        read(0x1c, 2); read(0x1a, 2); read(0x1e, 2)
    samples = {name: [] for name in ('original', 'first', 'second')}
    for _ in range(30):
        for name, operation in (('original', original), ('first', first), ('second', second)):
            start = time.perf_counter_ns(); operation()
            samples[name].append((time.perf_counter_ns() - start) / 1000)
print(json.dumps({name: round(statistics.median(values), 1) for name, values in samples.items()}))
