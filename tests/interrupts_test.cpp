#include "st25r_interrupts.hpp"
#include <cassert>
int main() {
    unsigned calls=0;
    uint8_t error=0xa5;
    auto read=[&](uint8_t reg, uint8_t *out, unsigned len) {
        ++calls;
        if (reg==0x1c && len==2) { out[0]=error;out[1]=0x01;error=0;return true; }
        if (reg==0x1a && len==2) { out[0]=0x10;out[1]=0x08;error=0;return true; }
        return false;
    };
    uint32_t value=0;
    assert(st25r_interrupt_snapshot(read,value));
    // Simulated hardware clears ERROR when MAIN is read. A5 must survive.
    assert(value==0x1008a501 && calls==2);
    value=0;
    assert(!st25r_interrupt_snapshot([](uint8_t,uint8_t*,unsigned){return false;},value));
    assert(value==0);
}
