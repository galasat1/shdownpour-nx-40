"""va_zcull.py <shd> <sdk>: Downpour - ZCULL cho depth (bo TRANSFER_DST, xoa bang loadOp CLEAR, kieu GoW), noi bo tinh nhip, khoa sbrk. 24/12/2026.
Khoa toml: p2_native_zcull (mac dinh false)."""
import shutil, sys
S, K = sys.argv[1], sys.argv[2]
def va(p, cap, dau):
    s = open(p, encoding='utf-8').read()
    if dau in s: print('da va', p); return
    for a, b in cap:
        assert s.count(a) == 1, (p, s.count(a), a[:80]); s = s.replace(a, b)
    shutil.copy(p, p + '.bak-20261224a'); open(p, 'w', encoding='utf-8').write(s); print('OK', p)
va(S + '/src/native_p2/native_renderer.cpp', [
 ('REXCVAR_DEFINE_BOOL(p2_native_depth24,', '''REXCVAR_DEFINE_BOOL(p2_native_zcull, false, "Prototype2",
                    "Depth targets without TRANSFER_DST so NVK gives them a ZCULL plane; cleared by loadOp");
REXCVAR_DEFINE_BOOL(p2_native_depth24,'''),
 ('''               VK_IMAGE_USAGE_TRANSFER_SRC_BIT | VK_IMAGE_USAGE_TRANSFER_DST_BIT;
  info.initialLayout = VK_IMAGE_LAYOUT_UNDEFINED;
  if (!rex::ui::vulkan::util::CreateDedicatedAllocationImage(
          device, info, rex::ui::vulkan::util::MemoryPurpose::kDeviceLocal, rt->image,
          rt->memory)) {
    REXLOG_ERROR("[native] Could not create a {}x{} render target", rt->width, rt->height);''',
  '''               VK_IMAGE_USAGE_TRANSFER_SRC_BIT | VK_IMAGE_USAGE_TRANSFER_DST_BIT;
  // ZCULL (24/12/2026): NVK only culls hierarchically when nothing but a depth attachment writes the image.
  const bool zcull = key.is_depth && REXCVAR_GET(p2_native_zcull);
  if (zcull) info.usage &= ~VkImageUsageFlags(VK_IMAGE_USAGE_TRANSFER_DST_BIT);
  info.initialLayout = VK_IMAGE_LAYOUT_UNDEFINED;
  if (!rex::ui::vulkan::util::CreateDedicatedAllocationImage(
          device, info, rex::ui::vulkan::util::MemoryPurpose::kDeviceLocal, rt->image,
          rt->memory)) {
    REXLOG_ERROR("[native] Could not create a {}x{} render target", rt->width, rt->height);'''),
 ('''  if (key.is_depth) {
    VkClearDepthStencilValue clear = {1.0f, 0};''', '''  if (zcull) {
    VkMemoryBarrier to_depth = {VK_STRUCTURE_TYPE_MEMORY_BARRIER, nullptr, VK_ACCESS_TRANSFER_WRITE_BIT,
                                VK_ACCESS_DEPTH_STENCIL_ATTACHMENT_READ_BIT | VK_ACCESS_DEPTH_STENCIL_ATTACHMENT_WRITE_BIT};
    dfn().vkCmdPipelineBarrier(c, VK_PIPELINE_STAGE_ALL_COMMANDS_BIT,
                               VK_PIPELINE_STAGE_EARLY_FRAGMENT_TESTS_BIT | VK_PIPELINE_STAGE_LATE_FRAGMENT_TESTS_BIT, 0, 1,
                               &to_depth, 0, nullptr, 0, nullptr);
    VkRenderingAttachmentInfo at = {};
    at.sType = VK_STRUCTURE_TYPE_RENDERING_ATTACHMENT_INFO;
    at.imageView = rt->view;
    at.imageLayout = VK_IMAGE_LAYOUT_GENERAL;
    at.loadOp = VK_ATTACHMENT_LOAD_OP_CLEAR;
    at.storeOp = VK_ATTACHMENT_STORE_OP_STORE;
    at.clearValue.depthStencil = {1.0f, 0};
    VkRenderingInfo ri = {};
    ri.sType = VK_STRUCTURE_TYPE_RENDERING_INFO;
    ri.renderArea.extent = {info.extent.width, info.extent.height};
    ri.layerCount = 1;
    ri.pDepthAttachment = &at;
    ri.pStencilAttachment = HasStencil(rt->format) ? &at : nullptr;
    dfn().vkCmdBeginRendering(c, &ri);
    dfn().vkCmdEndRendering(c);
  } else if (key.is_depth) {
    VkClearDepthStencilValue clear = {1.0f, 0};'''),
 # doi co: anh depth cu khong chep sang duoc (khong TRANSFER_DST) -> chi mat depth cua dung khung do
 ('''  if (old) {
    VkImageCopy copy = {};
    copy.srcSubresource = {aspect, 0, 0, 1};''', '''  if (old && zcull) {
    retired_render_targets.push_back(
        {frame, old->image, old->view, old->sample_view, old->stencil_view, old->memory});
    if (old->alternate_image) {
      retired_render_targets.push_back({frame, old->alternate_image, old->alternate_view,
                                        VK_NULL_HANDLE, VK_NULL_HANDLE, old->alternate_memory});
    }
  } else if (old) {
    VkImageCopy copy = {};
    copy.srcSubresource = {aspect, 0, 0, 1};'''),
 ('''  VkMemoryBarrier after = {VK_STRUCTURE_TYPE_MEMORY_BARRIER, nullptr,
                           VK_ACCESS_TRANSFER_WRITE_BIT,
                           VK_ACCESS_COLOR_ATTACHMENT_READ_BIT |''', '''  VkMemoryBarrier after = {VK_STRUCTURE_TYPE_MEMORY_BARRIER, nullptr,
                           VkAccessFlags(VK_ACCESS_TRANSFER_WRITE_BIT |
                                         (zcull ? VK_ACCESS_DEPTH_STENCIL_ATTACHMENT_WRITE_BIT : 0)),
                           VK_ACCESS_COLOR_ATTACHMENT_READ_BIT |'''),
 ('''  dfn().vkCmdPipelineBarrier(cmd(), VK_PIPELINE_STAGE_TRANSFER_BIT,
                             VK_PIPELINE_STAGE_COLOR_ATTACHMENT_OUTPUT_BIT |
                                 VK_PIPELINE_STAGE_EARLY_FRAGMENT_TESTS_BIT |
                                 VK_PIPELINE_STAGE_LATE_FRAGMENT_TESTS_BIT,
                             0, 1, &after, 0, nullptr, 0, nullptr);
  RenderTarget* result = rt.get();''', '''  dfn().vkCmdPipelineBarrier(cmd(),
                             VkPipelineStageFlags(VK_PIPELINE_STAGE_TRANSFER_BIT |
                                                  (zcull ? VK_PIPELINE_STAGE_LATE_FRAGMENT_TESTS_BIT : 0)),
                             VK_PIPELINE_STAGE_COLOR_ATTACHMENT_OUTPUT_BIT |
                                 VK_PIPELINE_STAGE_EARLY_FRAGMENT_TESTS_BIT |
                                 VK_PIPELINE_STAGE_LATE_FRAGMENT_TESTS_BIT,
                             0, 1, &after, 0, nullptr, 0, nullptr);
  RenderTarget* result = rt.get();'''),
], 'p2_native_zcull')
va(S + '/switch_release_perf.cpp', [
 ('Result __real_nwindowQueueBuffer(NWindow*,s32,const NvMultiFence*);', 'Result __real_nwindowQueueBuffer(NWindow*,s32,const NvMultiFence*);\nvoid lsw_nhip_nop(const void*) __attribute__((weak));'),
 ('  const Result rc = __real_nwindowQueueBuffer(nw, slot, fence);\n', '  const Result rc = __real_nwindowQueueBuffer(nw, slot, fence);\n  if (lsw_nhip_nop && R_SUCCEEDED(rc)) lsw_nhip_nop(fence);\n'),
], 'lsw_nhip_nop')
va(S + '/CMakeLists.txt', [
 ('add_executable(shd ${SHD_APP_SOURCES})', 'add_executable(shd ${SHD_APP_SOURCES} "/mnt/c/port/tools/mau_ma_switch/nx_sbrk_khoa.c")'),
], 'nx_sbrk_khoa')
