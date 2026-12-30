#!/bin/bash
# build_het.sh: sau dung_lai_cay.sh -> mesa + host rexglue + game. Log ~/shd_lsfg/{mesa,host,game}.log
W=/home/user/shd_lsfg; P=/mnt/c/port/tools/lsfg/ports/shd
cd $W
echo "== mesa $(date +%T)"; bash $P/build_mesa_wsl.sh > mesa.log 2>&1 && echo MESA_OK || { echo MESA_LOI; grep -n -i "error" mesa.log | head -15; tail -8 mesa.log; exit 1; }
echo "== host $(date +%T)"; cd $W/masseffect-nx/sdk
ls; ls ../tools | head -30
CC=clang-20 CXX=clang++-20 CFLAGS=-march=native CXXFLAGS=-march=native bash $W/shd-switch/shd/tools/build_host.sh > $W/host.log 2>&1 \
 || CC=clang-20 CXX=clang++-20 CFLAGS=-march=native CXXFLAGS=-march=native bash $W/masseffect-nx/tools/build_host.sh > $W/host.log 2>&1
find $W/masseffect-nx -name rexglue -type f; tail -5 $W/host.log
echo "== xong $(date +%T)"
