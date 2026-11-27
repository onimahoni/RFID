#!/usr/bin/env python3
"""Run with APPLaunch stopped. Opens RFID's URI editor, types but never saves."""
from pathlib import Path
import os, struct, subprocess, time, tempfile, json
ROOT=Path('/home/onimahoni/RFID-Fix')
fd=os.open('/dev/input/by-path/platform-3f804000.i2c-event',os.O_WRONLY)
def key(code):
    for value in (1,0):
        os.write(fd,struct.pack('llHHi',0,0,1,code,value))
        os.write(fd,struct.pack('llHHi',0,0,0,0,0))
        time.sleep(.035)
def command(text):
    status=Path('/tmp/applaunch_nfc_automation.status')
    if status.exists():status.unlink()
    Path('/tmp/applaunch_nfc_automation.cmd').write_text(text+'\n')
    for _ in range(120):
        if status.exists():return status.read_text()
        time.sleep(.1)
    raise RuntimeError('RFID automation timed out')
log=(ROOT/'tests/sym-input.log').open('w')
work=tempfile.TemporaryDirectory(prefix='rfid-sym-test-')
rfid=Path(work.name)/'rfid'
rfid.mkdir()
(rfid/'last_transport.json').write_text(json.dumps({'kind':'I2C','path':'/dev/i2c-1:0x50'}))
env=dict(os.environ,HOME=work.name,M5CZ_NFC_ROOT_DIR=str(rfid))
app=subprocess.Popen([str(ROOT/'M5CardputerZero-RFID-sym-fixed')],cwd='/usr/share/APPLaunch/apps/rfid',env=env,stdout=log,stderr=log)
try:
    time.sleep(1)
    assert app.poll() is None
    result=command('SCAN')
    print(result.strip(),flush=True)
    assert result.startswith('OK'), result
    # Right twice: READ -> SAVED -> EMU -> action menu -> Set URL.
    key(106);key(106);key(28);key(28)
    time.sleep(.4)
    for _ in range(40):key(14)
    # Built-in CPZ evdev codes, including the real Sym . (91) and / (92).
    codes=[18,45,30,50,25,38,18,91,46,24,50,92,30,91,48]
    for code in codes:key(code)
    time.sleep(.5)
    (ROOT/'tests/sym-input.rgb565').write_bytes(Path('/dev/fb0').read_bytes()[:320*170*2])
    print('Typed example.com/a.b through evdev; framebuffer captured; input not saved.',flush=True)
    key(1) # cancel, never write a tag or alter the stored URI
finally:
    os.close(fd)
    app.terminate()
    try:app.wait(timeout=10)
    except subprocess.TimeoutExpired:app.kill();app.wait()
    log.close()
    work.cleanup()
