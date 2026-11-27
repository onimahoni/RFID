#!/usr/bin/env python3
"""Run with APPLaunch stopped; verify complete GUI startup/exit on shared I2C1."""
from pathlib import Path
import subprocess, time, signal
from smbus2 import SMBus, i2c_msg
mux = Path('/sys/class/leds/grove_fun/brightness')
power = Path('/sys/class/leds/grove_5v_out/brightness')
binary = '/home/onimahoni/RFID-Fix/M5CardputerZero-RFID-fixed'
def keyboard():
    with SMBus(1) as b:
        w, r = i2c_msg.write(0x34, [2]), i2c_msg.read(0x34, 1)
        b.i2c_rdwr(w, r)
        return list(r)[0]
try:
    for attempt, sig in enumerate([signal.SIGTERM, signal.SIGINT, signal.SIGTERM], 1):
        mux.write_text('0')
        power.write_text('255')
        time.sleep(.2)
        mux.write_text('255')
        with open('/tmp/rfid-exit-test.log', 'ab') as log:
            app = subprocess.Popen([binary], cwd='/usr/share/APPLaunch/apps/rfid', stdout=log, stderr=log)
            time.sleep(2)
            assert app.poll() is None, f'GUI exited before signal: {app.returncode}'
            app.send_signal(sig)
            try:
                code = app.wait(timeout=10)
            except subprocess.TimeoutExpired:
                app.kill(); app.wait(); raise
        assert code == 0, f'app exit code {code}'
        assert mux.read_text().strip() == '0', 'Grove still connected to I2C'
        assert power.read_text().strip() == '0', 'Grove power still enabled'
        print(f'GUI exit {attempt}: code=0, mux=0, power=0, keyboard={keyboard()}', flush=True)
finally:
    mux.write_text('0')
    power.write_text('0')
