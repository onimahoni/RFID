// SPDX-License-Identifier: MIT
#pragma once
#include <cstdint>

// Reading MAIN clears ERROR on this chip. Preserve ERROR first, then read the
// adjacent ERROR/PASSIVE and MAIN/TIMER pairs in two transfers. Reading
// PASSIVE before MAIN does not clear ERROR. See M5Unit-NFC readInterrupts().
template <class Read>
bool st25r_interrupt_snapshot(Read read, uint32_t &value)
{
    uint8_t error_passive[2] = {}, main_timer[2] = {};
    if (!read(0x1c, error_passive, 2) || !read(0x1a, main_timer, 2))
        return false;
    value = (uint32_t(main_timer[0]) << 24) | (uint32_t(main_timer[1]) << 16) |
            (uint32_t(error_passive[0]) << 8) | error_passive[1];
    return true;
}
