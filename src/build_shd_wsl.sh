#!/bin/bash
# Build Downpour (shd-nx) + LSFG tren WSL. Can: rexglue host, SDK da va, nvk-sdk-shd (build_mesa_wsl.sh), ../game/default.xex
set -e
W=/home/user/shd_lsfg
export REXGLUE=$W/masseffect-nx/sdk/out/host/rexglue REXSDK_DIR=$W/masseffect-nx/sdk NVK_SDK=$W/nvk-sdk-shd
export JOBS=${JOBS:-4}
python3 /mnt/c/port/tools/lsfg/ports/shd/va_lsfg_shd.py $REXSDK_DIR $W/shd-switch/shd
cd $W/shd-switch/shd
sh build.sh