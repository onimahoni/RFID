#include "nfc/nfc_i2c_device.hpp"
#include <cstdio>
int main() {
    for (int i=0; i<5; ++i) {
        nfc_app::I2cGroveNfcDevice device;
        std::string error;
        if (!device.open("/dev/i2c-1", 0x50, &error)) {
            std::fprintf(stderr, "open failed: %s\n", error.c_str());
            return 1;
        }
        if (!device.is_nfc_unit()) return 2;
        device.close();
        std::printf("connect/disconnect %d OK\n", i+1);
    }
}
