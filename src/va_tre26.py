#!/usr/bin/env python3
"""va_tre26.py [--tra] : Downpour, khung TRE hien ngay (cung benh Dead Space / SH3, kb 26 muc BI).
sub_82D20CE0 = D3D::SwapCallback: 8 bit thap cua r3 = khung tre duoc di ngay neu nhip moi qua X %. Dat 100.
Tat khi choi: shd_tre_di_ngay = false trong shd.toml. Khong doi hinh, xung, tran fps (p2_min_frame_vblanks)."""
import os, sys, shutil
p = os.path.expanduser('~/shd_lsfg/shd-switch/shd/src/shd_d3d_hooks.cpp'); bk = p + '.goc_tre'
if '--tra' in sys.argv: shutil.copyfile(bk, p); os.utime(p); sys.exit('da tra ' + p)
t = open(p, newline='').read()
if 'shd_tre_di_ngay' in t: sys.exit('da va san')
if '82D20CE0' in t: sys.exit('KHAC: da co moc')
if not os.path.exists(bk): shutil.copyfile(p, bk)
inc = '' if '<rex/cvar.h>' in t else '#include <rex/cvar.h>\n'
open(p, 'w', newline='').write(inc + t.rstrip('\n') + '''

// ---- va_tre26 (Me, 26/12/2026): a late frame is shown at once. Direct3D's swap callback gets, in the low byte of its
// parameter, how far into a refresh (percent) a late frame may still be shown; past it the frame waits for the next one.
REXCVAR_DEFINE_BOOL(shd_tre_di_ngay, true, "Silent Hill", "Khung tre hien ngay, khong cho nhip man hinh ke tiep");
REX_EXTERN(__imp__sub_82D20CE0);
REX_EXTERN(sub_82D20CE0) {
  if (REXCVAR_GET(shd_tre_di_ngay)) ctx.r3.u64 = (ctx.r3.u64 & ~0xFFull) | 100;
  __imp__sub_82D20CE0(ctx, base);
}
'''); print('DA VA', p)
