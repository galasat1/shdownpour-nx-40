"""Me 22/12/2026: LSFG nhanh Vulkan khong giu khoa hang doi (VkQueue) trong luc CHO (xin anh trong, cho fence slot).
Ly do (do that, shd_039): luong ve (ring) cho queue.lock ~30 ms/khung vi luong present giu khoa suot ~56 ms khi day 3 khung x3.
Va 3 cho: thu vien lsfg_switch (header, vk_backend, bridge) + SDK vulkan_presenter.cpp (dua mutex hang doi cho thu vien, log [lsfg-cho]).
Chay lai an toan (co dau SHD_LSW_KHOA). Sao luu .bak-20261222a lan dau.
python3 va_khoa_lsfg.py <masseffect-nx/sdk>"""
import sys, pathlib, shutil
SDK = pathlib.Path(sys.argv[1])
LSW = pathlib.Path('/mnt/c/port/tools/lsfg/lsfg_switch')
def sua(p, cap, dau='SHD_LSW_KHOA'):
    p = pathlib.Path(p); raw = p.read_bytes().decode('utf-8'); crlf = '\r\n' in raw; t = raw.replace('\r\n', '\n')
    if dau in t: print('da va', p.name); return
    b = p.with_name(p.name + '.bak-20261222a')
    if not b.exists(): shutil.copy2(p, b)
    for old, new, n in cap:
        if t.count(old) != n: raise SystemExit('%s: thay %d lan (can %d): %s' % (p.name, t.count(old), n, old[:70]))
        t = t.replace(old, new)
    if dau not in t: raise SystemExit('thieu dau ' + p.name)
    p.write_bytes((t.replace('\n', '\r\n') if crlf else t).encode('utf-8')); print('va xong', p.name)

# 1) header thu vien
sua(LSW / 'include/lsfg_switch.h', [(
"VkResult lsw_vk_present(LswVk *v, VkQueue queue, const VkPresentInfoKHR *info, PFN_vkQueuePresentKHR present_fn);\n",
"VkResult lsw_vk_present(LswVk *v, VkQueue queue, const VkPresentInfoKHR *info, PFN_vkQueuePresentKHR present_fn);\n"
"/* SHD_LSW_KHOA: neu port giu 1 mutex cho VkQueue trong luc goi lsw_vk_present, dua lock/unlock vao day;\n"
"   thu vien se NHA khoa trong luc cho (xin anh trong, cho fence) de luong khac van submit duoc. */\n"
"typedef void (*LswLockFn)(void *user);\n"
"void lsw_vk_set_queue_lock(LswLockFn lock, LswLockFn unlock, void *user);\n"
"/* Thoi gian cong don (ns) tu luc chay: [0] xin anh, [1] cho fence slot, [2] vkQueuePresent, [3] ca lsw_vk_present. */\n"
"void lsw_vk_timing(uint64_t ns_out[4]);\n", 1)])

# 2) bridge
sua(LSW / 'third_party/bridge/lsfg_bridge.h', [(
"void lsfg_nx_reset_history(LsfgNxRuntime *runtime);\n",
"void lsfg_nx_reset_history(LsfgNxRuntime *runtime);\n"
"/* SHD_LSW_KHOA */\nvoid lsfg_nx_set_queue_lock(void (*lock)(void *), void (*unlock)(void *), void *user);\n"
"void lsfg_nx_timing(uint64_t ns_out[4]);\n", 1)])
sua(LSW / 'third_party/bridge/lsfg_bridge.cpp', [
("constexpr uint32_t kMaxGeneratedFrames = 3;\n",
"constexpr uint32_t kMaxGeneratedFrames = 3;\n\n"
"// SHD_LSW_KHOA: nha khoa hang doi cua port trong luc cho (Me 22/12/2026)\n"
"void (*g_qlock)(void *) = nullptr;\nvoid (*g_qunlock)(void *) = nullptr;\nvoid *g_quser = nullptr;\n"
"std::atomic<uint64_t> g_tns[4];\n"
"uint64_t TNow() { return uint64_t(std::chrono::duration_cast<std::chrono::nanoseconds>(std::chrono::steady_clock::now().time_since_epoch()).count()); }\n"
"template <class F> auto Unlocked(int slot, F f) {\n"
"    const uint64_t t0 = TNow();\n"
"    if (g_qunlock) g_qunlock(g_quser);\n"
"    auto r = f();\n"
"    if (g_qlock) g_qlock(g_quser);\n"
"    g_tns[slot].fetch_add(TNow() - t0, std::memory_order_relaxed);\n"
"    return r;\n}\n"
"template <class F> auto Timed(int slot, F f) {\n"
"    const uint64_t t0 = TNow(); auto r = f(); g_tns[slot].fetch_add(TNow() - t0, std::memory_order_relaxed); return r;\n}\n", 1),
("#include <array>\n", "#include <array>\n#include <atomic>\n#include <chrono>\n", 1),
("            if (!slot.completion.wait(*vulkan))\n",
 "            if (!Unlocked(1, [&] { return slot.completion.wait(*vulkan); }))\n", 1),
("            const VkResult acqRes = vulkan->df().AcquireNextImageKHR(\n                vulkan->dev(), swapchain, UINT64_MAX,\n                slot.acquired.at(g - 1u).handle(), VK_NULL_HANDLE, &genImageIndex);\n",
 "            const VkResult acqRes = Unlocked(0, [&] { return vulkan->df().AcquireNextImageKHR(\n                vulkan->dev(), swapchain, UINT64_MAX,\n                slot.acquired.at(g - 1u).handle(), VK_NULL_HANDLE, &genImageIndex); });\n", 1),
("        const VkResult acquireResult = vulkan->df().AcquireNextImageKHR(\n            vulkan->dev(), swapchain, UINT64_MAX,\n            slot.acquired.at(finalSlotIdx).handle(), VK_NULL_HANDLE, &restoredImageIndex);\n",
 "        const VkResult acquireResult = Unlocked(0, [&] { return vulkan->df().AcquireNextImageKHR(\n            vulkan->dev(), swapchain, UINT64_MAX,\n            slot.acquired.at(finalSlotIdx).handle(), VK_NULL_HANDLE, &restoredImageIndex); });\n", 1),
("        return vulkan->df().QueuePresentKHR(queue, &generated);\n",
 "        return Timed(2, [&] { return vulkan->df().QueuePresentKHR(queue, &generated); });\n", 1),
("        return vulkan->df().QueuePresentKHR(queue, &output);\n",
 "        return Timed(2, [&] { return vulkan->df().QueuePresentKHR(queue, &output); });\n", 1),
("        *result = runtime->present(queue, *presentInfo, timestamps, generatedCount, outGeneratedPresented);\n",
 "        *result = Timed(3, [&] { return runtime->present(queue, *presentInfo, timestamps, generatedCount, outGeneratedPresented); });\n", 1),
("extern \"C\" void lsfg_nx_destroy(LsfgNxRuntime *runtime) {\n",
 "extern \"C\" void lsfg_nx_set_queue_lock(void (*lock)(void *), void (*unlock)(void *), void *user) {\n"
 "    g_qlock = lock; g_qunlock = unlock; g_quser = user;\n}\n"
 "extern \"C\" void lsfg_nx_timing(uint64_t ns_out[4]) {\n    for (int i = 0; i < 4; ++i) ns_out[i] = g_tns[i].load(std::memory_order_relaxed);\n}\n\n"
 "extern \"C\" void lsfg_nx_destroy(LsfgNxRuntime *runtime) {\n", 1),
])

# 3) vk_backend
sua(LSW / 'src/vk_backend.cpp', [(
"void lsw_vk_destroy(LswVk *v) {\n",
"// SHD_LSW_KHOA\nvoid lsw_vk_set_queue_lock(LswLockFn lock, LswLockFn unlock, void *user) { lsfg_nx_set_queue_lock(lock, unlock, user); }\n"
"void lsw_vk_timing(uint64_t ns_out[4]) { lsfg_nx_timing(ns_out); }\n\n"
"void lsw_vk_destroy(LswVk *v) {\n", 1)])

# 4) SDK presenter
sua(SDK / 'src/ui/vulkan/vulkan_presenter.cpp', [
("        g_shd_lsw = lsw_vk_create(&ci);\n",
 "        g_shd_lsw = lsw_vk_create(&ci);\n"
 "        // SHD_LSW_KHOA: thu vien nha mutex hang doi nay trong luc cho anh/fence -> luong ring van submit duoc\n"
 "        lsw_vk_set_queue_lock(\n"
 "            [](void* m) { static_cast<std::recursive_mutex*>(m)->lock(); },\n"
 "            [](void* m) { static_cast<std::recursive_mutex*>(m)->unlock(); },\n"
 "            &vulkan_device_->queue_families()[paint_context_.present_queue_family].queues[0]->mutex);\n", 1),
("  prev = s;\n  last = now;\n",
 "  {\n    static uint64_t tp[4] = {};\n    uint64_t tn[4];\n    lsw_vk_timing(tn);\n"
 "    const double k = that ? 1e6 * double(that) : 1.0;\n"
 "    REXLOG_WARN(\"[lsfg-cho] moi khung that: xin anh {:.1f} ms, cho slot {:.1f} ms, vkQueuePresent {:.1f} ms, ca present LSFG {:.1f} ms\",\n"
 "                (tn[0] - tp[0]) / k, (tn[1] - tp[1]) / k, (tn[2] - tp[2]) / k, (tn[3] - tp[3]) / k);\n"
 "    for (int i = 0; i < 4; ++i) tp[i] = tn[i];\n  }\n"
 "  prev = s;\n  last = now;\n", 1),
])
print('XONG')
