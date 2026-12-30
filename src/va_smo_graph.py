"""Va Status Monitor (ppkantorski 1.4.1+r5), muc FPS Graph: khi co khung sinh them (LSFG) hien "that/hien thi", vd 30/60 (Van 26/12/2026).
python3 va_smo_graph.py <smo>/source/modes/FPS_Graph.hpp   (di cung va_smo_fps.py cho muc FPS Counter)"""
import sys, pathlib
p = pathlib.Path(sys.argv[1]); t = p.read_text()
if "LSFG" in t: print("da va"); raise SystemExit
def rep(o, n):
    global t
    if t.count(o) != 1: raise SystemExit("khong thay: " + o[:60])
    t = t.replace(o, n)
rep("    char FPSavg_c[8];\n", "    char FPSavg_c[16];\n")
# dong cuoi cua khoi dinh dang so: chen ngay sau, truoc khi khoi do dong lai
i = t.index('snprintf(FPSavg_c, sizeof(FPSavg_c), "%.1f", useOldFPSavg ? FPSavg_old : FPSavg);')
j = t.index("\n", i) + 1
k = t.index("\n", j) + 1 if t[j:t.index("\n", j)].strip() == "}" else j
t = t[:k] + """                // LSFG: NxFps->FPS = khung that, FPSavg = nhip hien thi -> "that/hien thi"
                {
                    const float shown = useOldFPSavg ? FPSavg_old : FPSavg;
                    if (FPS > 0 && FPS < 254 && shown < 254.0f && shown >= 1.5f * (float)FPS)
                        snprintf(FPSavg_c, sizeof(FPSavg_c), "%u/%d", (unsigned)FPS, (int)round(shown));
                }
""" + t[k:]
p.write_text(t); print("da va", p)
