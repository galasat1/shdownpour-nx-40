#!/bin/bash
# build_pgo.sh GEN|USE|OFF [jobs]: build Downpour theo PGO, cung thu muc build. NRO -> ports\moi_2412\shd_<che do>.nro
W=/home/user/shd_lsfg; cd $W/shd-switch/shd; M=$1; J=${2:-6}
export DEVKITPRO=/opt/devkitpro REXSDK_DIR=$W/masseffect-nx/sdk
cmake -S . -B build/switch -G Ninja -DCMAKE_BUILD_TYPE=Release -DCMAKE_TOOLCHAIN_FILE="$PWD/cmake/switch-devkitA64.cmake" \
  -DREXSDK_DIR="$REXSDK_DIR" -DREXGLUE_SWITCH_NVK_SDK=$W/nvk-sdk-shd -DPROTO_PGO=$M -DPROTO_PGO_DATA=$W/pgo-data > $W/cfg.log 2>&1 || { tail -5 $W/cfg.log; exit 1; }
cmake --build build/switch -j$J > $W/game_$M.log 2>&1 && { cp build/switch/shd.nro /mnt/c/port/tools/lsfg/ports/moi_2412/shd_$M.nro; ls -la build/switch/shd.nro; echo SHD_${M}_XONG; } \
 || { grep -n 'error\|undefined\|multiple def' $W/game_$M.log | cut -c1-300 | head -12; echo SHD_${M}_LOI; }
date +%T
