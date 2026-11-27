#!/bin/sh
set -eu
cd "$(dirname "$0")"
test -e lvgl || ln -s /home/onimahoni/cpz-lvgl lvgl
flags='-DLV_CONF_INCLUDE_SIMPLE -DLV_FONT_MONTSERRAT_16=1 -DLV_FONT_UNSCII_8=1'
gcc -c main/hal/hal_paths_rfid.c -Imain -o paths.o
gcc -c main/hal/hal_settings_rfid.c -Imain -o settings.o
gcc -c $flags -I. lvgl/src/font/lv_font_montserrat_16.c -o font16.o
gcc -c $flags -I. lvgl/src/font/lv_font_unscii_8.c -o font8.o
find /home/onimahoni/FeinwerkCPZ/obj -name 'lvgl-*.o' > lvgl-objects.list
g++ -std=c++17 -O1 $flags -I. -Imain -Imain/include -Imain/ui/components -Ivendor main/src/main.cpp paths.o settings.o font16.o font8.o $(cat lvgl-objects.list) -lm -lpthread -o M5CardputerZero-RFID-fixed
