# CPZ v5 ST25R3916 Grove connection fix

Based on CardputerZero/RFID commit 8edf204.

The selection immediately calls connect_current(). During the reproduced hang,
RFID was blocked in rt_mutex_schedule and the internal TCA8418 keyboard and
M5IOE1 reported I2C errors. Isolating Grove restored the internal bus.

Changes:
- Probe 0x50 with ST25R3916 IC identity command 0x7f; never use the
  GroveNFC bridge FW_VER frame [0x00, 0x02] on the raw NFC chip.
- Use the CPZ board LED interfaces grove_fun and grove_5v_out when available.
  CPZ v5 power is controlled through M5IOE1, not BCM17.
- Isolate Grove from I2C1 before power off, and restore supply before I2C mode.
- Stop the raw NFC chip using its own commands when closing it.
- Discovery uses the identity read instead of an unaddressed byte read.

Build on CPZ with ./build-device-fix.sh. It reuses the existing
/home/onimahoni/FeinwerkCPZ LVGL objects and /home/onimahoni/cpz-lvgl headers.
Two additional original LVGL font objects are compiled for RFID.

Scope: connection freeze. Boot-time behavior and full tag read/write/emulation
are separate checks; they are not established by a successful connection test.

## Validation 2026-11-27

- Device driver probe: five successful open/close cycles on bus 1, address 0x50.
- Keyboard register read succeeded after the test; no new kernel I2C errors.
- Full AArch64 GUI compiled with LLVM 23 using the device's GCC 14 C++ and
  Linux headers; linked on the CPZ against existing LVGL objects.
- ldd resolved every dependency.
- Fixed binary installed at the original RFID executable path.
- Original SHA256: 7efe1ba10c6254a55113e5fca8b8b802efb9d9bb3145ceae9cb30d56536d4e96
- Fixed SHA256: 86b0672e53bf7eed16cb35011ba7c1527298789de42dfc914e13dafd59a3f7f9
- Backup on device: /home/onimahoni/RFID-Fix/backup/M5CardputerZero-RFID.original
- The initial installed fix was followed by a reported freeze on application exit; see the follow-up below.

## Follow-up: freeze on application exit

The initial fix missed main.cpp's final power-off. The GPIO helper now always
isolates Grove before every power-off request, including application exit.
Validation: tests/app_exit_test.py started the full GUI three times with Grove
powered and connected to I2C1, then exited via SIGTERM/SIGINT/SIGTERM. All three
exited with code 0, mux=0, power=0, and successful internal keyboard reads.
The launcher was restarted after the test. Second fix installed successfully.
SHA256: 817e6e3cae2d00a054ff623592cb0df2dc0fe7a701e91a6eea5af3f41ab5e31d


## CPZ Sym keyboard layer

Observed physical Sym events: KEY_MODE (383), symbol codes 26/27/90/91.
The board keymap defines 32 characters including code 91 = period and code 92 = slash.
RFID instead expected extended symbol codes. Its URI modal processes releases,
but main.cpp only provided codepoints on presses, so fixing the map alone was
insufficient. The queue now preserves text and modifiers through release/repeat.

Validation: all 32 mappings plus release/repeat and early Shift release passed
on host and CPZ. The complete app's real URI editor displayed example.com/a.b
from injected CPZ evdev events. The edit was cancelled without changing the URI
or writing a tag. Updated binary installed at the existing launcher path.

## NTAG/iPhone emulation: initialization and response latency

The listener previously started without the complete analog front-end setup.
The NFC-A listener now resets the chip, applies the documented protection
sequence, configures 3.3V/I2C and receiver settings, and waits for the oscillator.
The raw-chip stop path also clears TX/RX bits using this helper's set/clear order.
The user reported that iPhone reads became possible, but remained inconsistent.

Subsequent response-path work:
- Read ERROR before MAIN (MAIN clears ERROR), with adjacent register pairs.
- Reuse the latched error flags instead of polling all IRQ registers twice.
- Read both FIFO count bytes and write both TX length bytes together.
- Remove a redundant MAIN read immediately before requesting transmission.
- Reduce the NTAG worker's extra idle pause from 2ms to 100us.
- Gate verbose listener traces behind RFID_NFC_TRACE; default off.
- STATUS exports frame counts and RX-poll-to-TX-request timings. These are
  software-path measurements, excluding reader discovery and RF airtime.

The initial device status-read benchmark (30 alternating measurements) improved
from 4848.4us to 2120.3us median; it is not an end-to-end NFC benchmark. The second
revision removes another status transaction and a pre-TX read. An observed
second-revision response sample averaged 4619us, max 4679us. User feedback:
only somewhat better; moving the phone was still needed.

No global I2C clock increase was applied. The shared BQ27220 needs special
waiting/write handling above 100kHz (TI BQ27220 TRM, section 5.3), which has not
been established for every board driver.

A temporary, bounded comparison uses RFID_NFC_PT_MOD=3f (other accepted values:
4f, 5f, 6f). The default remains manufacturer value 5f. PT_MOD must be programmed
before passive-target mode. Actual AUX_MOD_B=10 and AAT_A/B=00/FF already matched
the reference; no missing load-modulation enable was found.

References:
- https://raw.githubusercontent.com/m5stack/M5Unit-NFC/main/src/unit/unit_ST25R3916.cpp (readInterrupts)
- https://www.st.com/resource/en/datasheet/st25r3916.pdf (registers 0x28 B / 0x29 A)
- https://www.ti.com/lit/ug/sluubd4a/sluubd4a.pdf (I2C timing constraints)
