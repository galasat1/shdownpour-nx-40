"""va_map.py (WSL): AllocFixed cua rexglue Switch: map ngay that bai (0xD401, van luc nap 24/12) -> thu lai 20 lan x 1 ms, van hong thi ghi lai trang thai vung nho
va de handler map luc cham toi (nhu truoc khi co RexGmMapCommittedRange) thay vi tra null lam game van."""
import os
p = os.path.expanduser('~/shd_lsfg/masseffect-nx/sdk/src/core/memory_switch.cpp'); s = open(p).read()
if 'thu lai map' not in s:
    open(p + '.bak-20261224a', 'w').write(s)
    a = s[s.index('  if (ToGm(access) == REX_GM_WRITE &&\n      !RexGmMapCommittedRange('):s.index('  return base_address;\n}\n\nbool DeallocFixed')]
    b = '''  if (ToGm(access) == REX_GM_WRITE &&
      !RexGmMapCommittedRange(static_cast<uint8_t*>(base_address), length)) {
    // thu lai map (Me 24/12/2026): xem ports/shd/va_map.py
    const uint32_t dau = RexGmLastResult();
    bool ok = false;
    int n = 0;
    for (; n < 20 && !ok; ++n) {
      std::this_thread::sleep_for(std::chrono::milliseconds(1));
      ok = RexGmMapCommittedRange(static_cast<uint8_t*>(base_address), length);
    }
    REXLOG_ERROR("AllocFixed: map committed 0x{:016X} + 0x{:X} failed 0x{:08X}, after {} retries {}",
                 reinterpret_cast<uintptr_t>(base_address), length, dau, n,
                 ok ? "OK" : "still failing: left to fault-in");
  }
'''
    s = s.replace(a, b).replace('#include <cstring>\n', '#include <chrono>\n#include <cstring>\n#include <thread>\n', 1)
    open(p, 'w').write(s); print('OK', p)
