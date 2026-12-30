p = r'C:\port\AI_Workspace\kb\18_TONG_HOP_PORT.md'
t = open(p, encoding='utf-8', newline='').read()
for a, b in [('Mini hiện số thay đồ thị: `[mini] use_fps_graph=false` (`mini_so.py`).', 'Số phải TO như mặc định (Vân 26/12 03:23): `[mini] use_fps_graph=true` (`mini_so.py to`), không đổi sang dòng số nhỏ.'),
             ('CHỜ log máy xác nhận', 'đã chạy trên máy: khung trễ còn 0-2/10 s')]:
    assert t.count(a) == 1, a; t = t.replace(a, b)
open(p, 'w', encoding='utf-8', newline='').write(t); print('OK')
