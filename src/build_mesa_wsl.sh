#!/bin/bash
# Build Mesa/NVK cho Downpour (shd-nx) tren WSL Ubuntu x86_64, khong Docker.
# Dua theo mesa-switch build-switch.sh + shd-switch tools/proot/mesa_p2_build.sh.
# Phan root (1 lan): bash build_mesa_wsl.sh root   | phan chinh: bash build_mesa_wsl.sh
set -e
W=/home/user/shd_lsfg; M=$W/mesa-switch; LX=$W/libexec; OUT=$W/nvk-sdk-shd
export DEVKITPRO=/opt/devkitpro; PL=$DEVKITPRO/portlibs/switch
if [ "$1" = vamesa ]; then cd $M; git apply --check ~/hoc/shd-switch/patches/mesa-switch.patch 2>/dev/null && git apply ~/hoc/shd-switch/patches/mesa-switch.patch && echo VA_OK; git status --short | head -3; exit 0; fi
if [ "$1" = root ]; then
  cp $M/src/gallium/winsys/nouveau/drm/nouveau.h $M/src/nouveau/headers/nv_device_info.h $PL/include/
  if [ ! -f $PL/lib/libdl.a ]; then
    cd /tmp; echo "void __mesa_switch_stub_lib(void) {}" > stub_posix.c
    $DEVKITPRO/devkitA64/bin/aarch64-none-elf-gcc -c stub_posix.c -o stub_posix.o
    for L in dl rt util; do $DEVKITPRO/devkitA64/bin/aarch64-none-elf-ar rcs $PL/lib/lib$L.a stub_posix.o; done
  fi
  echo ROOT_OK; exit 0
fi
NT=/home/user/.rustup/toolchains/nightly-x86_64-unknown-linux-gnu/bin
rustup target add --toolchain nightly aarch64-unknown-linux-gnu >/dev/null
cd $M
git apply --check ~/hoc/shd-switch/patches/mesa-switch.patch 2>/dev/null && git apply ~/hoc/shd-switch/patches/mesa-switch.patch && echo "vá mesa-switch.patch"
mkdir -p $LX
cp rustc-switch-wrapper.sh $LX/rustc; cp bindgen-switch-wrapper.sh $LX/bindgen; cp bindgen-atomic-shim.h $LX/; chmod +x $LX/rustc $LX/bindgen
sed -e "s#/usr/local/libexec#$LX#g" switch_cross_file.txt > $W/switch_cross_wsl.txt
export MESA_SWITCH_RUSTC=$NT/rustc MESA_SWITCH_BINDGEN=/home/user/.cargo/bin/bindgen MESA_SWITCH_RUST_TARGET=aarch64-unknown-linux-gnu
export PATH="$NT:/home/user/.cargo/bin:$PATH"
echo "=== native host tools"
[ -x builddir-native/src/compiler/clc/mesa_clc ] || {
  printf "[binaries]\nllvm-config = '/usr/lib/llvm-20/bin/llvm-config'\n" > $W/llvm20.ini
  meson setup builddir-native --wipe --native-file $W/llvm20.ini -Dvulkan-drivers= -Dgallium-drivers= -Dshader-cache=true -Dplatforms= \
    -Dglx=disabled -Degl=disabled -Dopengl=false -Dgles1=disabled -Dgles2=disabled -Dtools=[] -Dllvm=enabled \
    -Dmesa-clc=enabled -Dprecomp-compiler=enabled -Dinstall-mesa-clc=true
  ninja -C builddir-native src/compiler/clc/mesa_clc src/compiler/spirv/vtn_bindgen2; }
export PATH="$LX:$M/builddir-native/src/compiler/clc:$M/builddir-native/src/compiler/spirv:$PATH"
echo "=== cross"
NVK_BUILD_ID="$(find src/nouveau/compiler src/nouveau/vulkan src/nouveau/nil src/compiler/nir src/compiler/spirv -type f \( -name '*.c' -o -name '*.h' -o -name '*.rs' -o -name '*.py' \) -print0 | LC_ALL=C sort -z | xargs -0 cat | sha1sum | cut -c1-40)"
printf "[binaries]\nrust = '%s'\n" "$NT/rustc" > $W/mesa-native.ini
meson setup builddir-switch --wipe --cross-file $W/switch_cross_wsl.txt --native-file $W/mesa-native.ini \
  --buildtype=release -Doptimization=1 -Db_lto=false -Db_ndebug=true -Dvulkan-drivers=nouveau \
  -Dgallium-drivers=nouveau -Dshader-cache=true -Dgallium-rusticl=false -Dplatforms=switch -Dglx=disabled \
  -Degl=disabled -Dopengl=false -Dgles1=disabled -Dgles2=disabled -Dllvm=disabled -Dshared-glapi=disabled \
  -Dshared-llvm=disabled -Dmesa-clc=system -Dprecomp-compiler=system -Dcpp_rtti=false -Dnvk-build-id="$NVK_BUILD_ID"
ninja -j6 -C builddir-switch src/nouveau/vulkan/libvulkan.a src/nouveau/compiler/libnak_rs.a
mkdir -p $OUT/lib $OUT/include; rm -f $OUT/lib/libvulkan.a
cp -r include/vulkan include/vk_video $OUT/include/ 2>/dev/null || cp -r include/vulkan $OUT/include/
cd builddir-switch
printf "CREATE $OUT/lib/libvulkan.a\nADDLIB src/nouveau/vulkan/libvulkan.a\nADDLIB src/nouveau/compiler/libnak_rs.a\nSAVE\nEND\n" | $DEVKITPRO/devkitA64/bin/aarch64-none-elf-ar -M
ls -la $OUT/lib; echo "=== MESA OK"