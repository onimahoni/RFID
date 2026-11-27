// SPDX-License-Identifier: MIT
#pragma once
#include <cstdint>

// Linux evdev codes emitted by the CPZ kernel's Sym layer. These are already
// translated by the keyboard driver; Sym (KEY_MODE=383) is not an Alt modifier.
// Reference: /usr/share/keymaps/tca8418_keypad_m5stack_keymap.map.
inline char cardputer_sym_character(uint32_t code)
{
    switch (code) {
        case 26: return '!';
        case 27: return '@';
        case 39: return '#';
        case 40: return '$';
        case 41: return '%';
        case 43: return '^';
        case 51: return '&';
        case 52: return '*';
        case 53: return '(';
        case 94: return ')';
        case 55: return '~';
        case 69: return '`';
        case 70: return '_';
        case 71: return '-';
        case 72: return '+';
        case 73: return '=';
        case 74: return '[';
        case 75: return ']';
        case 76: return '{';
        case 77: return '}';
        case 79: return ';';
        case 80: return ':';
        case 81: return '\'';
        case 82: return '"';
        case 83: return '<';
        case 85: return '>';
        case 86: return '\\';
        case 89: return '|';
        case 90: return ',';
        case 91: return '.';
        case 92: return '/';
        case 93: return '?';
        default: return '\0';
    }
}

#include <array>

struct RfidKeyText {
    uint32_t codepoint = 0;
    uint32_t mods = 0;
    char utf8[8] = {};
};

// RFID edits text on key release. Preserve the text and modifiers calculated
// on press, even if Shift/Sym is released before the character key.
class RfidKeyTextState {
    struct Press { RfidKeyText text; bool active = false; };
    std::array<Press, 768> pressed_{};
public:
    template <class Decode>
    RfidKeyText on_key(uint32_t key, int state, uint32_t mods, Decode decode) {
        if (key >= pressed_.size()) return decode(key, mods);
        auto &press = pressed_[key];
        if (state == 1 || !press.active) press.text = decode(key, mods);
        const auto text = press.text;
        press.active = state != 0;
        return text;
    }
};
