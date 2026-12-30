"""Va LSFG (lsfg_switch, nhanh Vulkan) vao Downpour shd-nx.
python3 va_lsfg_shd.py <masseffect-nx/sdk> <shd-switch/shd>   (chay lai an toan: bo qua neu da va)"""
import sys, pathlib, re
sdk = pathlib.Path(sys.argv[1]); shd = pathlib.Path(sys.argv[2])
LSW = "/mnt/c/port/tools/lsfg/lsfg_switch"
p = sdk / "src/ui/vulkan/vulkan_presenter.cpp"; t = p.read_text()
if "SHD_LSFG" not in t:
    def sub(old, new, count=1):
        global t
        if t.count(old) != count: raise SystemExit("khong thay dung 1 cho: " + old[:70])
        t = t.replace(old, new)
    sub("#include <rex/ui/vulkan/util.h>\n", """#include <rex/ui/vulkan/util.h>
#ifdef SHD_LSFG
#include <lsfg_switch.h>
// LSFG (lsfg_switch): sinh khung giua 2 khung that ngay truoc khi present. Cau hinh sdmc:/config/lsfg/lsfg.ini.
static LswVk* g_shd_lsw = nullptr;
static bool g_shd_lsw_cfg = false;
static void ShdLswLog(int level, const char* msg) {
  if (level == 0) { REXLOG_ERROR("[lsfg] {}", msg); } else { REXLOG_WARN("[lsfg] {}", msg); }
}
#endif
""")
    sub("""VkSwapchainKHR VulkanPresenter::PaintContext::PrepareForSwapchainRetirement() {
  if (swapchain != VK_NULL_HANDLE) {
    submission_tracker.AwaitAllSubmissionsCompletion();
  }
""", """VkSwapchainKHR VulkanPresenter::PaintContext::PrepareForSwapchainRetirement() {
  if (swapchain != VK_NULL_HANDLE) {
    submission_tracker.AwaitAllSubmissionsCompletion();
  }
#ifdef SHD_LSFG
  if (g_shd_lsw) { lsw_vk_destroy(g_shd_lsw); g_shd_lsw = nullptr; }
#endif
""")
    sub("""    REXLOG_ERROR("VulkanPresenter: Failed to get swapchain images");
    paint_context_.DestroySwapchainAndVulkanSurface();
    return SurfacePaintConnectResult::kFailure;
  }
""", """    REXLOG_ERROR("VulkanPresenter: Failed to get swapchain images");
    paint_context_.DestroySwapchainAndVulkanSurface();
    return SurfacePaintConnectResult::kFailure;
  }
#ifdef SHD_LSFG
  {
    if (!g_shd_lsw_cfg) {
      g_shd_lsw_cfg = true;
      lsw_set_log(ShdLswLog);
      lsw_set_port_folder("sdmc:/switch/shd-nx");
      lsw_load_config(nullptr);
    }
    const LswConfig* lc = lsw_config();
    if (g_shd_lsw) { lsw_vk_destroy(g_shd_lsw); g_shd_lsw = nullptr; }
    if (lc && lc->enabled) {
      if (new_swapchain_format == VK_FORMAT_R8G8B8A8_UNORM || new_swapchain_format == VK_FORMAT_R8G8B8A8_SRGB) {
        const VulkanInstance* vi = vulkan_device_->vulkan_instance();
        LswVkCreateInfo ci{};
        ci.instance = vi->instance();
        ci.physical_device = vulkan_device_->physical_device();
        ci.device = device;
        {
          const VulkanDevice::Queue::Acquisition qa =
              vulkan_device_->AcquireQueue(paint_context_.present_queue_family, 0);
          ci.queue = qa.queue();
        }
        ci.queue_family_index = paint_context_.present_queue_family;
        ci.get_instance_proc_addr = vi->functions().vkGetInstanceProcAddr;
        ci.swapchain = paint_context_.swapchain;
        ci.extent = paint_context_.swapchain_extent;
        ci.swapchain_images = paint_context_.swapchain_images.data();
        ci.swapchain_image_count = uint32_t(paint_context_.swapchain_images.size());
        g_shd_lsw = lsw_vk_create(&ci);
        REXLOG_WARN("[lsfg] swapchain {}x{} {} anh -> LSFG {}", ci.extent.width, ci.extent.height,
                    ci.swapchain_image_count, g_shd_lsw ? "BAT" : "KHONG tao duoc (chay nhu cu)");
      } else {
        REXLOG_WARN("[lsfg] swapchain format {} khong phai RGBA8 -> tat LSFG", uint32_t(new_swapchain_format));
      }
    }
  }
#endif
""")
    sub("""    present_result = dfn.vkQueuePresentKHR(queue_acquisition.queue(), &present_info);}""",
"""#ifdef SHD_LSFG
    if (g_shd_lsw) {
      present_result = lsw_vk_present(g_shd_lsw, queue_acquisition.queue(), &present_info, dfn.vkQueuePresentKHR);
    } else
#endif
    present_result = dfn.vkQueuePresentKHR(queue_acquisition.queue(), &present_info);}""")
    p.write_text(t); print("da va", p)
else: print("presenter da co SHD_LSFG")
c = shd / "CMakeLists.txt"; ct = c.read_text()
if "lsfg_switch" not in ct:
    old = 'add_subdirectory("${REXSDK_DIR}" rexglue-sdk)\n'
    if ct.count(old) != 1: raise SystemExit("khong thay add_subdirectory SDK")
    ct = ct.replace(old, old + f'''# LSFG (lsfg_switch, chi nhanh Vulkan)
set(LSFG_SWITCH_DEKO3D OFF CACHE BOOL "" FORCE)
set(LSFG_SWITCH_GL OFF CACHE BOOL "" FORCE)
set(LSFG_SWITCH_VK_INCLUDE "${{REXSDK_DIR}}/thirdparty/vulkan-headers/include" CACHE PATH "" FORCE)
add_subdirectory("{LSW}" lsfg_switch)
target_include_directories(rexui PRIVATE "{LSW}/include")
target_compile_definitions(rexui PRIVATE SHD_LSFG=1 LSFG_SWITCH_VULKAN=1 USE_VULKAN=1)
''')
    old2 = "target_link_libraries(shd PRIVATE shd_recomp rex::runtime)\n"
    if ct.count(old2) != 1: raise SystemExit("khong thay link shd")
    ct = ct.replace(old2, "target_link_libraries(shd PRIVATE shd_recomp rex::runtime lsfg_switch)\n")
    c.write_text(ct); print("da va", c)
else: print("CMake da co lsfg_switch")

# Bo dem FPS cho overlay (Status Monitor): cong ca khung LSFG da hien
# Chi SDK switch_perf.cpp (Downpour khong dung). switch_release_perf.cpp GIU fps moi giay = khung that (Status Monitor: FPS that), nhip khung ticks[] cong LSFG o switch_saltynx.cpp.
for sp in (sdk / "src/ui/switch_perf.cpp",):
  if not sp.exists(): continue
  s = sp.read_text()
  if "lsw_extra_presented" not in s:
    def rep(old, new, sp=sp):
        global s
        if s.count(old) != 1: raise SystemExit("switch_perf: khong thay " + old[:60])
        s = s.replace(old, new)
    rep("struct TicOverlay {\n  u64 tic = 0;\n  u64 presented = 0;\n",
        "// LSFG: so khung sinh them da hien (lsfg_switch); weak de build khong co LSFG van chay.\n"
        "extern \"C\" __attribute__((weak)) uint64_t lsw_extra_presented(void);\n"
        "static inline u64 ShdLswExtra() { return lsw_extra_presented ? lsw_extra_presented() : 0; }\n\n"
        "struct TicOverlay {\n  u64 tic = 0;\n  u64 presented = 0;\n  u64 extra = 0;\n")
    rep("    presented = g_counters[0].load(std::memory_order_relaxed);\n    // Publish",
        "    presented = g_counters[0].load(std::memory_order_relaxed);\n    extra = ShdLswExtra();\n    // Publish")
    rep("    const double fps = seconds > 0.0 ? double(presented_now - presented) / seconds : 0.0;\n",
        "    const u64 extra_now = ShdLswExtra();\n"
        "    const double fps = seconds > 0.0 ? double((presented_now - presented) + (extra_now - extra)) / seconds : 0.0;\n"
        "    extra = extra_now;\n")
    sp.write_text(s); print("da va", sp)
  else: print(sp.name, "da co lsw_extra_presented")

# Log dem khung LSFG moi 10 giay (doc so, khong doan)
p = sdk / "src/ui/vulkan/vulkan_presenter.cpp"; t = p.read_text()
if "ShdLswLogStats" not in t:
    def sub2(old, new):
        global t
        if t.count(old) != 1: raise SystemExit("presenter(stats): khong thay " + old[:60])
        t = t.replace(old, new)
    sub2("static bool g_shd_lsw_cfg = false;\n", """static bool g_shd_lsw_cfg = false;
// Moi 10 giay ghi 1 dong: khung that, khung LSFG da hien, lan dung ngoai, lan loi, fps hien thi.
static void ShdLswLogStats() {
  static auto last = std::chrono::steady_clock::now();
  static LswVkStats prev{};
  const auto now = std::chrono::steady_clock::now();
  const double sec = std::chrono::duration<double>(now - last).count();
  if (sec < 10.0) return;
  LswVkStats s{};
  lsw_vk_stats(&s);
  const uint64_t that = s.calls - prev.calls, sinh = s.extra_shown - prev.extra_shown;
  REXLOG_WARN("[lsfg-dem] {:.1f}s: that {} ({:.1f} fps), LSFG hien {} , sinh_ok {}, dung_ngoai {}, loi {} -> hien thi {:.1f} fps",
              sec, that, that / sec, sinh, s.generated_ok - prev.generated_ok, s.passthrough - prev.passthrough,
              s.fallback - prev.fallback, (that + sinh) / sec);
  prev = s;
  last = now;
}
""")
    sub2("      present_result = lsw_vk_present(g_shd_lsw, queue_acquisition.queue(), &present_info, dfn.vkQueuePresentKHR);\n",
         "      present_result = lsw_vk_present(g_shd_lsw, queue_acquisition.queue(), &present_info, dfn.vkQueuePresentKHR);\n      ShdLswLogStats();\n")
    p.write_text(t); print("da va log dem", p)
else: print("presenter da co ShdLswLogStats")

# Status Monitor: nhip khung (ticks[]) tinh ca khung LSFG -> overlay FPS trung binh = fps hien thi; fps moi giay = khung that
sx = sdk / "src/ui/switch_saltynx.cpp"; s = sx.read_text()
if "lsw_extra_presented" not in s:
    old = """  const uint64_t now = armGetSystemTick();
  if (g_tick_previous != 0) {
    const uint64_t jump = now - g_tick_previous;
    block->ticks[g_tick_pos] = uint32_t(jump > 0xFFFFFFFFull ? 0xFFFFFFFFull : jump);
    g_tick_pos = (g_tick_pos + 1) % 10;
    ++g_frames;
    block->frame_number = g_frames;
  }
  g_tick_previous = now;
"""
    new = """  const uint64_t now = armGetSystemTick();
  // LSFG: khung sinh them da hien tu lan Beat truoc -> chia deu khoang thoi gian cho (1 + so khung sinh).
  static uint64_t extra_prev = 0;
  const uint64_t extra_now = lsw_extra_presented ? lsw_extra_presented() : 0;
  uint64_t extra = extra_now - extra_prev;
  extra_prev = extra_now;
  if (extra > 3) extra = 3;
  if (g_tick_previous != 0) {
    const uint64_t jump = (now - g_tick_previous) / (1 + extra);
    for (uint64_t k = 0; k <= extra; ++k) {
      block->ticks[g_tick_pos] = uint32_t(jump > 0xFFFFFFFFull ? 0xFFFFFFFFull : jump);
      g_tick_pos = (g_tick_pos + 1) % 10;
      ++g_frames;
    }
    block->frame_number = g_frames;
  }
  g_tick_previous = now;
"""
    if s.count(old) != 1: raise SystemExit("switch_saltynx: khong thay doan Beat")
    s = s.replace(old, new)
    s = s.replace('#include "rex/ui/switch_saltynx.h"\n', '#include "rex/ui/switch_saltynx.h"\n\n// LSFG (lsfg_switch): weak de build khong LSFG van chay.\nextern "C" __attribute__((weak)) unsigned long long lsw_extra_presented(void);\n', 1)
    sx.write_text(s); print("da va", sx)
else: print("switch_saltynx da co lsw_extra_presented")

# Ban 2 (20/12 21:3x): FPS trung binh = SO KHUNG THAT SU DA HIEN trong cua so 1 giay (that + LSFG), khong uoc luong
sx = sdk / "src/ui/switch_saltynx.cpp"; s = sx.read_text()
if "LSFG-1S" not in s:
    i0 = s.find("  // LSFG: khung sinh them da hien tu lan Beat truoc")
    i1 = s.find("  g_tick_previous = now;\n", i0)
    if i0 < 0 or i1 < 0: raise SystemExit("switch_saltynx: khong thay khoi LSFG cu")
    new = """  // LSFG-1S: khi co LSFG, ticks[] = khoang trung binh cua SO KHUNG DA HIEN THAT SU (khung that + khung LSFG
  // dem boi lsfg_switch) trong cua so ~1 giay -> overlay FPS trung binh = fps hien thi do that, cung cua so voi FPS moi giay.
  static uint64_t win_start = 0, win_real = 0, win_extra0 = 0;
  const uint64_t extra_now = lsw_extra_presented ? lsw_extra_presented() : 0;
  const uint64_t freq = armGetSystemTickFreq();
  if (win_start == 0) { win_start = now; win_extra0 = extra_now; win_real = 0; }
  else { ++win_real; }
  if (extra_now != 0) {
    if (now - win_start >= freq) {
      const double sec = double(now - win_start) / double(freq);
      const double shown = double(win_real + (extra_now - win_extra0)) / sec;
      const uint32_t per = shown > 0.5 ? uint32_t(double(freq) / shown) : 0xFFFFFFFFu;
      for (unsigned i = 0; i < 10; ++i) block->ticks[i] = per;
      win_start = now; win_extra0 = extra_now; win_real = 0;
    }
    if (g_tick_previous != 0) { ++g_frames; block->frame_number = g_frames; }
  } else if (g_tick_previous != 0) {
    const uint64_t jump = now - g_tick_previous;
    block->ticks[g_tick_pos] = uint32_t(jump > 0xFFFFFFFFull ? 0xFFFFFFFFull : jump);
    g_tick_pos = (g_tick_pos + 1) % 10;
    ++g_frames;
    block->frame_number = g_frames;
  }
"""
    s = s[:i0] + new + s[i1:]
    sx.write_text(s); print("da va LSFG-1S", sx)
else: print("switch_saltynx da co LSFG-1S")