"""Va Status Monitor (ppkantorski 1.4.1+r5), muc MINI: khi co khung sinh them (LSFG) hien "that/hien thi", vd 30/60 (Van 26/12/2026: Mini + FPS Counter).
python3 va_smo_mini.py <smo>/source/modes/Mini.hpp   (di cung va_smo_fps.py cho muc FPS Counter)"""
import sys, pathlib
p = pathlib.Path(sys.argv[1]); t = p.read_text()
if "LSFG" in t: print("da va"); raise SystemExit
def rep(o, n):
    global t
    if t.count(o) != 1: raise SystemExit("khong thay: " + o[:60])
    t = t.replace(o, n)
rep('    char graphFpsAvg_c[8] = "";', '    char graphFpsAvg_c[16] = "";')
rep('width = renderer->getTextDimensions("144.4", false, fontsize).first;',
    'width = std::max(renderer->getTextDimensions("144.4", false, fontsize).first, renderer->getTextDimensions("60/120", false, fontsize).first);')
rep("""                    char Temp_s[24];
                    if (settings.useIntegerFPS)
""", """                    char Temp_s[48];
                    // LSFG: NxFps->FPS = khung that, FPSavg = nhip hien thi -> "that/hien thi"
                    const uint32_t fpsRealSnap = FPS;
                    if (fpsRealSnap > 0 && fpsRealSnap < 254 && fpsAvgSnap < 254.0f && fpsAvgSnap >= 1.5f * (float)fpsRealSnap)
                        snprintf(Temp_s, sizeof(Temp_s), "%u/%d [%d - %d]", (unsigned)fpsRealSnap, (int)round(fpsAvgSnap), (int)round(FPSmin), (int)round(FPSmax));
                    else if (settings.useIntegerFPS)
""")
rep("""                            snprintf(graphFpsAvg_c, sizeof(graphFpsAvg_c), "%.1f", FPSavg);
""", """                            snprintf(graphFpsAvg_c, sizeof(graphFpsAvg_c), "%.1f", FPSavg);
                        if (FPS > 0 && FPS < 254 && FPSavg >= 1.5f * (float)FPS)
                            snprintf(graphFpsAvg_c, sizeof(graphFpsAvg_c), "%u/%d", (unsigned)FPS, (int)round(FPSavg));
""")
p.write_text(t); print("da va", p)
