"""va_log_nhip.py <sdk>: them dong 'nhip' vao [lsfg-dem] cua Downpour (24/12/2026)"""
import sys
p = sys.argv[1] + '/src/ui/vulkan/vulkan_presenter.cpp'; s = open(p, encoding='utf-8').read()
if 'lsw_nhip_bao' not in s:
    a = '    for (int i = 0; i < 4; ++i) tp[i] = tn[i];\n  }\n  prev = s;\n'
    assert s.count(a) == 1
    s = s.replace(a, '    for (int i = 0; i < 4; ++i) tp[i] = tn[i];\n  }\n  { char b[400] = ""; lsw_nhip_bao(b, sizeof b); REXLOG_WARN("[lsfg-dem]   {}", b); }\n  prev = s;\n')
    open(p, 'w', encoding='utf-8').write(s); print('OK')
