#!/usr/bin/env python3
"""Package only dpkg-owned RFID assets and the currently installed fixed binary."""
from pathlib import Path
import shutil, subprocess

version = '1.0.4-0cpz1'
out = Path.home() / 'RFID-Fix/packages'
out.mkdir(parents=True, exist_ok=True)
stage = out / ('stage-' + version)
if stage.exists():
    shutil.rmtree(stage)
stage.mkdir()
files = subprocess.check_output(['dpkg-query', '-L', 'rfid'], text=True).splitlines()
for name in files:
    src = Path(name)
    if src.is_file() and name.startswith('/usr/share/APPLaunch/'):
        dst = stage / name.lstrip('/')
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
meta = stage / 'DEBIAN'
meta.mkdir()
(meta / 'control').write_text('''Package: rfid
Version: 1.0.4-0cpz1
Architecture: arm64
Maintainer: onimahoni <onimahoni@users.noreply.github.com>
Section: utils
Priority: optional
Depends: libc6 (>= 2.38), libstdc++6 (>= 14), libgcc-s1
Homepage: https://github.com/onimahoni/RFID
Description: CardputerZero RFID with Grove ST25R3916 fixes
 Fixes Grove connection and exit freezes, CPZ Sym input, and NFC-A
 listener initialization and response timing. iPhone emulation remains
 experimental. Default load modulation is retained.
''')
# Preserve upstream data initialization without restarting a running app.
shutil.copy2('/var/lib/dpkg/info/rfid.postinst', meta / 'postinst')
(meta / 'postinst').chmod(0o755)
subprocess.run(['dpkg-deb','--root-owner-group','-b',str(stage),str(out / ('rfid_' + version + '_arm64.deb'))],check=True)
