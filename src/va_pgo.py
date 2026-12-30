"""va_pgo.py <shd>: them PROTO_PGO=GEN|USE (chep cach cua prototype-switch) vao CMake cua Downpour. 24/12/2026"""
import os, re, sys
S = sys.argv[1]; p = S + '/CMakeLists.txt'; s = open(p, encoding='utf-8').read()
q = open(os.path.expanduser('~/shd_lsfg/prototype-switch/prototype/CMakeLists.txt'), encoding='utf-8').read()
if 'PROTO_PGO "OFF"' not in s:
    i = q.index('set(PROTO_PGO "OFF"'); j = q.index('endif()', q.index('elseif(PROTO_PGO STREQUAL "USE")')) + len('endif()')
    b = q[i:j]; print(b)
    b = b.replace('prototype_recomp', 'shd_recomp').replace('(prototype ', '(shd ').replace(' prototype)', ' shd)').replace(' prototype ', ' shd ')
    s = s.rstrip() + '\n' + b + '\n'
    open(p, 'w', encoding='utf-8').write(s); print('=====\n' + b)
