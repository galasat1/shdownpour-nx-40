# Downpour (shd-nx) + LSFG — quy trình khép kín (đã chạy thật 20/12/2026)

Kết quả: Switch V1 Erista, OC cầm tay CPU 1785 / GPU 768 / MEM 1600, 640x360 + FSR, khoá gốc 20 (p2_min_frame_vblanks = 3):
khung thật 20,0 fps, LSFG 200/200 khung mỗi 10 s, 0 lỗi -> hiển thị 40 fps. Xung gốc: chỉ 10–15 khung thật (CPU 76 ms, GPU 49 ms).

## Build (WSL, mã trong ~/shd_lsfg)
1. Một lần: `build_mesa_wsl.sh vamesa`, `wsl -u root ... build_mesa_wsl.sh root`, `build_mesa_wsl.sh` (Mesa/NVK -> ~/shd_lsfg/nvk-sdk-shd).
   Cần LLVM 20 + libllvmspirvlib-20 + bindgen >= 0.71 (cargo install bindgen-cli), Rust nightly + rust-src.
2. Một lần: SDK masseffect-nx @96b6e09 + patches/rexglue-sdk-masseffect-nx.patch (3 file guest_stack_sampler nằm ngoài sdk/ -> chuyển vào sdk/),
   FFmpeg/config.h lấy từ commit f010cd4; host rexglue: `CC=clang-20 CXX=clang++-20 CFLAGS=-march=native CXXFLAGS=-march=native tools/build_host.sh`.
3. Game: `build_shd_wsl.sh` (gọi `va_lsfg_shd.py`: móc present + log [lsfg-dem] + bộ đếm overlay; build ~1 giờ lần đầu, vài phút khi sửa nhỏ).
## Đẩy / trả
- `python day_shd_lsfg.py day` (giữ shd.nro.bak-20261220a, đẩy /config/lsfg, khoá gốc 20) | `tra` (trả bản gốc).
- Bật/tắt LSFG: `python ..\..\lsfg_bat.py 1|0`.
## Đo (không cần Vân)
- `powershell -File do_shd.ps1 <ten>`: mở Downpour -> Tiếp tục (auto save) -> đứng yên 60 s -> thoát -> in [lsfg-dem] + renderer CPU/GPU.
- Bật/tắt log chi tiết: `python shd_do.py bat|tat`.
- Xung: `python hoc_profile.py <TID> xem|goc_handheld|tra`. **Horizon OC chỉ đọc lại config.ini khi khởi động lại Switch.**
## Còn mở
- Overlay: Status Monitor bản sửa (FPS Counter "thật/hiển thị", `day_smo.py`, gốc .ovl.bak-20261220a) + port ghi FPS mỗi giây = khung thật, ticks[] = số khung đã hiện thật sự trong cửa sổ 1 giây (LSFG-1S). Kiểm 21:32: 8/8 ảnh 20/40 = log 20,0/40,0 (`kiem_overlay.ps1`).
- Văng 2345-0104 (bad_alloc trong Renderer::Draw) 1 lần ở xung gốc, lúc ghi driver cache 26 MB -> theo dõi khi chơi dài.
- Chữ tiếng Nga chưa Việt hoá ở 1 đoạn (Vân báo) -> quy trình Việt hoá riêng.

## 22/12/2026 - tang len x3 (gốc 20 -> 60 hiển thị), KHONG build lai, KHONG doi hinh, giu OC cu
- The: `/config/lsfg/lsfg.ini` multiplier = 3 (chi Downpour doc file chung nay; game khac co ini rieng).
  `shd.toml` p2_native_exact_texture_changed_only = true (mac dinh cua ma nguon; ban phat hanh de false = bam MOI texture moi khung, ton ~17 ms CPU/khung -> con ~3,7 ms).
  Sao luu: `lsfg.ini.bak-20261222a`, `shd.toml.bak-20261222a`. Save Van: `C:\port\work_shd_fps\save_2212_0151`.
- Do A/B: `do_ab.py dat ini:k=v toml:k=v` | `do_ab.py chay <ten> 30 [--tu-tieu-de]` (dung yen 30 s + chay/xoay camera 120 s co dinh, tu bao neu game vang).
- So (cung cho, OC 1785/768/1600, 360p+FSR): x2: dung 20/40, di chuyen 18,4/36,5 (min hien thi 29).
  x3 truoc sua texture: dung 17,8/53, di 16,2/48. x3 + sua texture: dung 20/60, di 17,1-17,6 that / 51-52 hien thi (min 43-45), loi 0.
- Nut that con lai khi di chuyen: CPU luong ring 35-56 ms (gom ca cho present LSFG). GPU 22-28 ms con du.
- DUNG: `p2_native_async_present = true` -> game bao "Ran out of memory" khi khoi dong (2345-0102). Giu false.
- Vang 1 lan 2345-0102 o `InputSystem::RefreshDevices` luc tai man (nghi do tay cam ao sys-botbase cam/rut), khong lap lai 3 lan sau.
