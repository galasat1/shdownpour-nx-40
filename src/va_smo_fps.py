"""Va Status Monitor (ppkantorski 1.4.1+r5), CHI muc FPS Counter: khi co khung sinh them (LSFG) hien "that/hien thi", vd 20/40.
python3 va_smo_fps.py <smo>/source/modes/FPS_Counter.hpp"""
import sys, pathlib
p = pathlib.Path(sys.argv[1]); t = p.read_text()
if "LSFG" in t: print("da va"); raise SystemExit
def rep(o, n):
    global t
    if t.count(o) != 1: raise SystemExit("khong thay: " + o[:60])
    t = t.replace(o, n)
rep("    char FPSavg_c[8];\n", "    char FPSavg_c[16];\n")
rep("""                snprintf(FPSavg_c, sizeof FPSavg_c, "%2.1f", useOldFPSavg ? FPSavg_old : FPSavg);
            }
""", """                snprintf(FPSavg_c, sizeof FPSavg_c, "%2.1f", useOldFPSavg ? FPSavg_old : FPSavg);
            }
            // LSFG / frame generation: game bao FPS that (NxFps->FPS) thap hon hẳn nhip hien thi (FPSavg) -> hien "that/hien thi".
            {
                const float shown = useOldFPSavg ? FPSavg_old : FPSavg;
                if (FPS > 0 && FPS < 254 && shown < 254.0f && shown >= 1.5f * (float)FPS) {
                    snprintf(FPSavg_c, sizeof FPSavg_c, "%u/%d", (unsigned)FPS, (int)round(shown));
                }
            }
""")
p.write_text(t); print("da va", p)