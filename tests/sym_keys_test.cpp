#include "cardputer_sym_keys.hpp"
#include <cassert>
#include <initializer_list>
#include <cstring>
int main() {
    // Actual CPZ Sym keycodes from its installed keymap, in printed row order.
    const unsigned codes[] = {26,27,39,40,41,43,51,52,53,94,55,69,70,71,72,73,
                              74,75,76,77,79,80,81,82,83,85,86,89,90,91,92,93};
    const char expected[] = "!@#$%^&*()~`_-+=[]{};:'\"<>\\|,./?";
    assert(sizeof(codes)/sizeof(*codes) == std::strlen(expected));
    for (unsigned i=0; i<std::strlen(expected); ++i)
        assert(cardputer_sym_character(codes[i]) == expected[i]);
    // URI punctuation, and ordinary/navigation/modifier keys must remain distinct.
    const unsigned uri[] = {35,20,20,25,80,92,92,18,45,30,50,25,38,18,91,46,24,50};
    assert(cardputer_sym_character(uri[4]) == ':');
    assert(cardputer_sym_character(uri[5]) == '/');
    assert(cardputer_sym_character(uri[14]) == '.');
    for (unsigned code : {1u,2u,28u,30u,57u,105u,383u})
        assert(cardputer_sym_character(code) == 0);
    RfidKeyTextState state;
    auto decode = [](unsigned code, unsigned mods) {
        RfidKeyText text;
        text.mods = mods;
        text.codepoint = cardputer_sym_character(code);
        if (code == 30) text.codepoint = mods & 1 ? 'A' : 'a';
        return text;
    };
    for (unsigned code : {91u,92u}) {
        const auto press = state.on_key(code, 1, 0, decode);
        const auto release = state.on_key(code, 0, 0, decode);
        assert(press.codepoint != 0 && release.codepoint == press.codepoint);
    }
    assert(state.on_key(30, 1, 1, decode).codepoint == 'A');
    assert(state.on_key(30, 2, 0, decode).codepoint == 'A');
    const auto release = state.on_key(30, 0, 0, decode);
    assert(release.codepoint == 'A' && release.mods == 1);
    assert(state.on_key(30, 1, 0, decode).codepoint == 'a');
}
