"""Me 22/12/2026 (buoc 2): truoc moi lan present LSFG, cho GPU xong khung that TRUOC (fence slot) NGOAI khoa hang doi.
Ly do (do that, shd_042): vkQueuePresent giu khoa ~25-48 ms vi Mesa 'throttle' cho fence ben trong -> luong ring cho queue.lock.
Cho truoc ngoai khoa thi throttle gan nhu khong phai cho. Chay lai an toan (dau SHD_LSW_KHOA2)."""
import pathlib, shutil
p = pathlib.Path('/mnt/c/port/tools/lsfg/lsfg_switch/third_party/bridge/lsfg_bridge.cpp')
raw = p.read_bytes().decode('utf-8'); crlf = '\r\n' in raw; t = raw.replace('\r\n', '\n')
if 'SHD_LSW_KHOA2' in t: print('da va'); raise SystemExit
b = p.with_name(p.name + '.bak-20261222b')
if not b.exists(): shutil.copy2(p, b)
old = "        FrameSlot& slot = prepareSlot();\n"
assert t.count(old) == 1, 'khong thay prepareSlot'
t = t.replace(old,
"        // SHD_LSW_KHOA2: cho GPU xong khung that truoc ngoai khoa hang doi (de vkQueuePresent khong phai cho trong khoa)\n"
"        if (slotCursor > 0) {\n"
"            FrameSlot& prev = slots.at((slotCursor - 1) % slots.size());\n"
"            if (prev.pending) (void)Unlocked(1, [&] { return prev.completion.wait(*vulkan); });\n"
"        }\n" + old)
p.write_bytes((t.replace('\n', '\r\n') if crlf else t).encode('utf-8')); print('va xong')
