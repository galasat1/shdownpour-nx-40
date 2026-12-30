#!/bin/bash
# va_ffmpeg.sh: them nhanh Switch vao FFmpeg/config.h (truoc day lay tu commit f010cd4, nay khong con trong clone nong)
cd ~/shd_lsfg/masseffect-nx/sdk/thirdparty/FFmpeg || exit 1
grep -q config_switch_aarch64 config.h && { echo co san; exit 0; }
cp config.h config.h.bak-20261224a
python3 - <<'E'
s=open('config.h').read(); a='#else\n#error "no config"'; assert s.count(a)==1
open('config.h','w').write(s.replace(a,'#elif defined(__SWITCH__)\n#include "config_switch_aarch64.h"\n'+a)+'\n')
E
grep -n -A1 SWITCH config.h
grep -rn 'config_switch' ~/shd_lsfg/masseffect-nx/sdk/thirdparty/CMakeLists.txt ~/shd_lsfg/masseffect-nx/sdk/cmake | head
