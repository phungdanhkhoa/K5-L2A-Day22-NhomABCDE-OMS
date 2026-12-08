# Báo cáo cá nhân Day 22 OMS

- **Họ và tên**: Nguyễn Công Quý
- **MSSV**: 2A202603149
- **Vai trò**: Người A — Annotator OMS trống (Job 1) & Pose 17 (Job 1)
- **Ca học & gói dữ liệu**: Ca sáng (`class-a`), ảnh gốc `960×640`, nguồn SVIRO RGB Renault Zoe (`capture_kind=synthetic`, `license_id=CC-BY-NC-SA-4.0`)
- **Seat map & schema áp dụng**: `zoe_rear_v1` (`config/seat_maps/zoe_rear.json`: `S1`/`S2` là `not_present`; `S3` trái ảnh, `S4` giữa, `S5` phải ảnh là `observable`), OMS `oms_v1`, Pose `pose17_v1`

## Phần việc phụ trách

- **CP1 Calibration (cục bộ — không nộp)**: Hoàn tất phân tích 4 ảnh calibration `d22_c01.jpg`–`d22_c04.jpg` đối chiếu theo `docs/GUIDELINE.md`, `config/seat_maps/zoe_rear.json` và `demo/checkpoints/D3_corrected.xml` (ghi chú lưu cục bộ tại `work/nguoi_a_handoff/CP1_calibration_notes.md`, **tuyệt đối không** đưa vào `exports/before/` hay `exports/after/`).
- **OMS (Task OMS — Job 1, ảnh trống `prelabel=none`)**: Vẽ mới toàn bộ box (`person`, `child_seat`, `item`) và gán đầy đủ thuộc tính (`seat`, `age`, `belt`, `can_review`, `occluded`) cho 5 ảnh: `d22_wa01.jpg`, `d22_wa02.jpg`, `d22_wa03.jpg`, `d22_wa04.jpg`, `d22_wa05.jpg` (tổng cộng **8 box**: 6 `person`, 2 `child_seat`, 0 `item`).
- **Pose 17 (Task Pose — Job 1, `pose_required=true`)**: Gán skeleton 17 điểm theo quy ước **phía ảnh 1-based** (`1` = mũi; chẵn `2–16` = bên phải ảnh; lẻ `3–17` = bên trái ảnh) và thuộc tính `seat` cho 4 ảnh: `d22_wa01.jpg`, `d22_wa03.jpg`, `d22_wa04.jpg`, `d22_wa05.jpg` (tổng cộng **5 skeleton**, `0` box; loại trừ đúng `d22_wa02.jpg` vì `pose_required=false`).
- **Quy ước dữ liệu & vệ sinh repo**: Không commit ảnh JPEG của gói lớp (`d22_wa*.jpg`), không commit gói ZIP upload CVAT, prelabel hoặc file calibration lên GitHub; chỉ bàn giao XML đã xóa khối `<meta>` (`oms_lab strip-metadata`) và báo cáo cá nhân này.

### Bảng tổng hợp nhãn OMS (Job 1 — 5 ảnh, 8 box)

| Ảnh (`960×640`) | `annotation_uid` (OMS) | Lớp | `seat` | BBox `[xtl, ytl, xbr, ybr]` | `age` | `belt` | `can_review` | `occluded` | Kiểm khớp Pose |
|---|---|---|---|---|---|---|---|---|---|
| `d22_wa01.jpg` | `5e9645d59de0d484-b1` | `person` | `S3` | `[91.0, 97.0, 447.0, 639.0]` | `adult` | `not_fastened` | `false` | `1` | Khớp `5e9645d59de0d484-p1` (`S3`) |
| `d22_wa02.jpg` | `ddd885ab7006c632-b1` | `person` | `S5` | `[509.0, 51.0, 947.0, 639.0]` | `adult` | `not_fastened` | `false` | `1` | Không Pose (`pose_required=false`) |
| `d22_wa03.jpg` | `09241bf1f71a235d-b1` | `person` | `S3` | `[0.0, 236.0, 398.0, 639.0]` | `adult` | `unknown` | `false` | `1` | Khớp `09241bf1f71a235d-p1` (`S3`) |
| `d22_wa03.jpg` | `09241bf1f71a235d-b2` | `person` | `S5` | `[515.0, 104.0, 845.0, 639.0]` | `adult` | `not_fastened` | `false` | `1` | Khớp `09241bf1f71a235d-p2` (`S5`) |
| `d22_wa04.jpg` | `f6e264590a999ac9-b1` | `person` | `S3` | `[9.0, 258.0, 338.0, 630.0]` | `child` | `not_fastened` | `true` | `0` | Khớp `f6e264590a999ac9-p1` (`S3`) |
| `d22_wa04.jpg` | `f6e264590a999ac9-b2` | `child_seat` | `S3` | `[38.0, 175.0, 396.0, 639.0]` | — | — | — | `1` | Cùng `S3` với `f6e264590a999ac9-b1` |
| `d22_wa05.jpg` | `1716d68b98201d4c-b1` | `person` | `S3` | `[172.0, 384.0, 342.0, 595.0]` | `child` | `unknown` | `true` | `0` | Khớp `1716d68b98201d4c-p1` (`S3`) |
| `d22_wa05.jpg` | `1716d68b98201d4c-b2` | `child_seat` | `S3` | `[1.0, 361.0, 384.0, 639.0]` | — | — | — | `1` | Cùng `S3` với `1716d68b98201d4c-b1` |

### Bảng tổng hợp nhãn Pose 17 (Job 1 — 4 ảnh, 5 skeleton)

| Ảnh (`960×640`) | `annotation_uid` (Pose) | `seat` | Scope | Visible | Occluded | Outside (`outside=1`) | Ghi chú kiểm chéo |
|---|---|---|---|---:|---:|---:|---|
| `d22_wa01.jpg` | `5e9645d59de0d484-p1` | `S3` | `IN_SCOPE` | 11 (`1–3, 6–13`) | 2 (`4, 5`) | 4 (`14–17`) | Gối/cổ chân ngoài khung dưới (`y > 640`); chuẩn phía ảnh chẵn > lẻ. |
| `d22_wa03.jpg` | `09241bf1f71a235d-p1` | `S3` | `UNCERTAIN_SCOPE` | 5 (`6, 8, 10–12`) | 8 (`1–5, 7, 9, 13`) | 4 (`14–17`) | Nghiêng sâu sát cửa trái; kích hoạt `R_SCOPE` (`REVIEW`) có chủ đích. |
| `d22_wa03.jpg` | `09241bf1f71a235d-p2` | `S5` | `IN_SCOPE` | 12 (`1–3, 5–13`) | 1 (`4`) | 4 (`14–17`) | Tai trái ảnh (`5`) nhìn rõ, tai phải ảnh (`4`) khuất tóc; gối/cổ chân ngoài khung. |
| `d22_wa04.jpg` | `f6e264590a999ac9-p1` | `S3` | `IN_SCOPE` | 15 (`1–3, 6–17`) | 2 (`4, 5`) | 0 | Trẻ trong `child_seat`, toàn thân trong khung; đã sửa gối `14, 15` & tay phải `8, 10` ở vòng 2. |
| `d22_wa05.jpg` | `1716d68b98201d4c-p1` | `S3` | `IN_SCOPE` (giáp biên) | 6 (`12–17`) | 7 (`1–7`) | 4 (`8–11`) | Trẻ sơ sinh trong ghế nôi vùng tối mạnh; khuỷu/cổ tay `8–11` không suy được → `outside=1`. |

*(Ghi chú kỹ thuật: `annotation_uid` trên sinh ra trực tiếp từ `oms_lab.normalize` theo chuẩn deterministic hash `sha256(file_name)[:16]` trên hai tệp XML cuối của Job 1; khi Reviewer gộp vào bản 20 ảnh với `qc/pack_manifest.jsonl`, hậu tố thứ tự `-b1/-b2/-p1/-p2` giữ nguyên tương ứng từng đối tượng.)*

## Đóng góp và kiểm chéo

### 1. Phối hợp kiểm chéo OMS ↔ Pose và tự kiểm 2 vòng (Self-QC)

- **Đồng bộ 100% mã ghế (`seat`) giữa OMS và Pose**: Với 4 ảnh `pose_required=true`, mọi cặp `(image_uid, seat)` của `person` trong OMS khớp 100% với skeleton trong Pose (`d22_wa01`: `S3`; `d22_wa03`: `S3`, `S5`; `d22_wa04`: `S3`; `d22_wa05`: `S3`). Không sử dụng `shape_id` của CVAT làm khóa liên kết; loại đúng `d22_wa02.jpg` khỏi file Pose.
- **Kiểm tra phân biệt `S3`/`S4`/`S5` và chống bỏ sót trong bóng tối**: Với mọi ảnh Job 1 (đặc biệt `d22_wa04.jpg`, `d22_wa05.jpg` và vùng tối bên phải `d22_wa03.jpg`), đã rà soát thêm bản tăng sáng vùng tối (shadow-lift) và đối chiếu ảnh cabin trống `d22_d06.jpg` để đảm bảo: (i) không gán `S1`/`S2`, (ii) xác nhận `S4` trống hoàn toàn (chỉ có khóa cài dây đỏ cố định của xe), (iii) xác nhận `S4/S5` trống trên `d22_wa01`, `d22_wa04`, `d22_wa05`, và (iv) không vẽ tràn lên tựa đầu cố định của xe hoặc nhầm vệt nắng thành `item`.
- **Kiểm tra chéo độc lập (Double-Blind QC) & sửa lỗi vòng 1 → vòng 2**: Toàn bộ sản phẩm Job 1 được đối chiếu độc lập với bản kiểm mù (sealed blind inventory) và soi overlay phóng đại 3× cho từng khớp:
  - OMS đạt **PASS ngay vòng 1**: khớp 8/8 box, 0 FP, 0 FN, đồng thuận 100% mọi thuộc tính (`label`, `seat`, `age`, `belt`, `can_review`, `occluded`), blind IoU từ **0,9575 đến 0,9977** (trung bình **0,9799**, vượt xa ngưỡng `≥ 0,85` của rubric).
  - Pose 17 qua 2 vòng rà soát: phát hiện và khắc phục triệt để 2 lỗi vị trí/trạng thái khớp quan trọng ở `d22_wa04.jpg` `S3` và `d22_wa03.jpg` `S3` cùng 1 tinh chỉnh vai `6` ở `d22_wa01.jpg` `S3` (`(362, 294) → (352, 292)`, giảm sai lệch trung bình `7,6 px → 6,8 px`), đưa toàn bộ 5 skeleton đạt **PASS vòng 2**.
- **Hỗ trợ CP3 cho Người E (Reviewer / Trưởng nhóm)**: Chuẩn bị sẵn tệp ghi chú CP3 (`work/nguoi_a_handoff/CP3_notes_for_Khoa.md`) chứa các dòng mẫu chuẩn CSV cho `qc/review_log.csv`, 8 mục đối chiếu cho `qc/qc_form.csv`, tóm tắt ca khó ghép vào `report/team/group_report.md`, và hướng dẫn upload CVAT 2.75 / gộp XML sạch vào `exports/before/` & `exports/after/`.

### 2. Các ca khó cụ thể đã giải quyết

1. **Ca 1 — Trẻ em trên `child_seat` & sửa lệch khớp Pose vòng 1→2 (`d22_wa04.jpg`, `S3`)**:
   - **OMS (`f6e264590a999ac9-b1`, `f6e264590a999ac9-b2`)**: Tách riêng đủ 2 box trên cùng `seat=S3`: `person` (`age=child`, `belt=not_fastened`, `can_review=true`, `occluded=0`, ôm trọn từ tóc đến đế ủng đen tại `[9, 258, 338, 630]`) và `child_seat` (`seat=S3`, `occluded=1`, mép trên `y=175` dừng sát viền ghế trẻ em, không ăn lên tựa đầu xám cố định của xe). Vùng ngực áo xanh thông thoáng không có dây đai chéo vai–hông và dây đỏ xe treo dọc cột C → `belt=not_fastened`; bật bắt buộc `can_review=true` (tạo cờ `R_PENDING` hợp lệ, tránh `R_CHILD_REVIEW_FLAG`).
   - **Pose vòng 1 → vòng 2 (`f6e264590a999ac9-p1`, `IN_SCOPE`, `15 visible / 2 occluded / 0 outside`)**: Ở vòng 1, hai điểm gối `14` (`(273, 474)`) và `15` (`(179, 480)`) bị đặt cao lên đùi (lệch tối đa `33,5 px`), còn khuỷu phải ảnh `8` (`(322, 416)`) rơi xuống thấp hơn cổ tay `10` (`(308, 406)`). Ở vòng 2, đã dời chính xác về tâm xương bánh chè ngay trên cổ ủng (`14: (259, 502)`, `15: (165, 492)`) và siết đúng tay phải phối cảnh ngắn (`6: (302, 360) → 8: (318, 406) → 10: (305, 412)`), hạ sai lệch so với tham chiếu kiểm mù từ trung bình `8,5 px` / tối đa `33,5 px` xuống còn **trung bình `4,4 px` / tối đa `8,0 px`** (đồng thuận trạng thái `17/17`).

2. **Ca 2 — Người nghiêng sâu che khuất mặt & quyết định `UNCERTAIN_SCOPE` (`d22_wa03.jpg`, `S3`)**:
   - **OMS (`09241bf1f71a235d-b1`)**: Hành khách `adult` ngồi hông trên `S3` nhưng nghiêng gập sâu về phía cửa trái ảnh, cánh tay và đầu cắt sát biên trái (`xtl=0`, `ybr=639`, `occluded=1`). Vì vùng ngực và bụng bị xoay khuất không đủ bằng chứng xác nhận dây an toàn, gán bảo thủ `belt=unknown` (tuân thủ `GUIDELINE.md` và tránh lỗi xung đột `R_BELT_OCC` khi `occluded=1`).
   - **Pose vòng 1 → vòng 2 (`09241bf1f71a235d-p1`, `UNCERTAIN_SCOPE` / `R_SCOPE`)**: Ở vòng 1, vai trái ảnh `7` và khuỷu trái ảnh `9` bị đặt nhầm sang vùng ngực/cổ tay với trạng thái `visible` (tạo tay trên/cẳng tay bất thường và nâng khống scope lên `IN_SCOPE`), đồng thời khuỷu phải ảnh `8` đặt ở nếp gấp trong tay áo `(201, 602)`. Ở vòng 2, đã chuyển đúng `7: (188, 378)` và `9: (176, 428)` sang `occluded` sau cổ áo/ngực, cân tâm khuỷu `8` về `(220, 608)` (giảm sai lệch từ `12,8 / 24,7 px` xuống **`5,6 / 8,0 px`**, đồng thuận trạng thái `16/17`). Tổng còn đúng **5 điểm `visible`** (`6, 8, 10, 11, 12`) + 8 điểm `occluded` gồm mốc đầu `1–5` + 4 điểm `outside` (`14–17`) → phân loại trung thực `UNCERTAIN_SCOPE` (tạo `R_SCOPE` `REVIEW`, `0 ERROR`), khớp trực tiếp ghi chú *"người nghiêng hết vai thường không đủ xương map được"* trong `docs/DECISIONS.md`; giữ nguyên box OMS và giữ skeleton kèm bằng chứng cho Reviewer/Coach đối chiếu.

3. **Ca 3 — Cabin cực tối, trẻ sơ sinh trong ghế nôi ngược chiều (`d22_wa05.jpg`, `S3`)**:
   - **OMS (`1716d68b98201d4c-b1`, `1716d68b98201d4c-b2`)**: Cabin thiếu sáng nghiêm trọng; qua nâng sáng shadow-lift và đối chiếu hình học ghế nôi cùng loại trên `d22_c01.jpg` / `d22_d02.jpg`, xác nhận có trẻ sơ sinh render SVIRO (`synthetic_person`, không phải búp bê) nằm trong ghế nôi đặt ngược chiều trên `S3` và xác nhận `S4`, `S5` trống 100%. Vẽ đủ 2 box `person` (`age=child`, `belt=unknown`, `can_review=true`, `occluded=0`, `[172, 384, 342, 595]`) và `child_seat` (`seat=S3`, `occluded=1`, `[1, 361, 384, 639]`). Vùng thân trên chìm bóng tối + thành nôi che → `belt=unknown`, bật bắt buộc `can_review=true` (`R_PENDING`).
   - **Pose (`1716d68b98201d4c-p1`, `IN_SCOPE` giáp biên)**: Đạt đúng ngưỡng **6 điểm `visible`** ở phần thân dưới (`12–17`: hông, gối, cổ chân mang tất nhìn thấy ngay trên ảnh gốc, đối chiếu khớp giải phẫu với ảnh sáng `d22_c01.jpg`), **7 điểm `occluded`** cho đầu và vai trong lòng nôi (`1–7`), và **4 điểm `outside=1`** cho khuỷu/cổ tay (`8–11`) nằm hoàn toàn trong vùng bóng đen `RGB 0–3` không đủ căn cứ suy đoán (đúng quy định `GUIDELINE.md`, không đặt tọa độ giả). Đã ghi chú rõ tính chất giáp biên ánh sáng yếu để Reviewer lưu ý.

## Bằng chứng

- **Ảnh phụ trách**:
  - OMS (5 ảnh): `d22_wa01.jpg`, `d22_wa02.jpg`, `d22_wa03.jpg`, `d22_wa04.jpg`, `d22_wa05.jpg`.
  - Pose 17 (4 ảnh): `d22_wa01.jpg`, `d22_wa03.jpg`, `d22_wa04.jpg`, `d22_wa05.jpg` (`d22_wa02.jpg` có `pose_required=false`).
  - Calibration CP1 (4 ảnh — lưu cục bộ, **không** nằm trong `exports/`): `d22_c01.jpg`, `d22_c02.jpg`, `d22_c03.jpg`, `d22_c04.jpg`.
- **Mã annotation (`annotation_uid`) liên quan**:
  - OMS (8 box): `5e9645d59de0d484-b1`, `ddd885ab7006c632-b1`, `09241bf1f71a235d-b1`, `09241bf1f71a235d-b2`, `f6e264590a999ac9-b1` (`R_PENDING`), `f6e264590a999ac9-b2`, `1716d68b98201d4c-b1` (`R_PENDING`), `1716d68b98201d4c-b2`.
  - Pose (5 skeleton): `5e9645d59de0d484-p1`, `09241bf1f71a235d-p1` (`R_SCOPE` / `UNCERTAIN_SCOPE`), `09241bf1f71a235d-p2`, `f6e264590a999ac9-p1`, `1716d68b98201d4c-p1`.
- **Kết quả kiểm tra định lượng & tự động (`oms_lab` + kiểm mù + CVAT 2.75)**:
  - **Double-blind OMS IoU** (8/8 box): `min = 0,9575`, `mean = 0,9799`, `max = 0,9977`; `0 FP`, `0 FN`, khớp 100% lớp và thuộc tính.
  - **Pose 17 vòng 2** (`n = 46` khớp cùng `visible` trên 5 skeleton): sai lệch trung bình **`7,00 px`** (`d22_wa01` S3: `6,8 / 13,0 px`; `d22_wa03` S3: `5,6 / 8,0 px`; `d22_wa03` S5: `8,6 / 15,0 px`; `d22_wa04` S3: `4,4 / 8,0 px`; `d22_wa05` S3: `14,6 / 21,0 px`); 100% đúng chuẩn phía ảnh 1-based và khớp 100% `(image_uid, seat)` với OMS.
  - **`oms_lab normalize`**: `0` parse warnings cho cả OMS (5 ảnh, 8 box, 0 pose) và Pose (4 ảnh, 0 box, 5 pose); cả hai XML bàn giao đều không còn khối `<meta>`.
  - **`oms_lab check --config config/lab.yaml --fail-on-confirmed-errors`**: exit code `0`, **`0 ERROR`**; chỉ còn đúng `2` cảnh báo `R_PENDING` bắt buộc cho 2 box trẻ em (`f6e264590a999ac9-b1`, `1716d68b98201d4c-b1`) và `1` cảnh báo `R_SCOPE` có chủ đích (`09241bf1f71a235d-p1`).
  - **Mô phỏng nộp bài đủ 20 ảnh (`class-a`)**: `oms_lab strip-metadata` (`rc=0`), `oms_lab verify-submission` (`rc=0`, hợp lệ toàn bộ schema và đồng bộ OMS↔Pose), `oms_lab metrics` trên lát cắt Job 1 đạt **`Release`** (`error_rate = 0.0`, `n = 8`, `n_bad = 0`, `label = seat = age = belt = iou_pass_rate = 1.0`).
  - **Kiểm tra tương thích CVAT 2.75**: Cả 2 gói upload (`job1_oms_cvat11.zip`, `job1_pose_cvat11.zip`) qua kiểm thử parser `load_anno` & `CvatExtractor._parse` của CVAT 2.75 với `0` lỗi, không chứa PII, và giải nén đồng nhất 100% với bản XML đã xóa `<meta>`.
- **Tệp bàn giao & mục báo cáo liên kết**:
  - Hồ sơ bàn giao cục bộ gửi Người E ghép nhóm: `work/nguoi_a_handoff/oms_job1_wa01_wa05.xml`, `work/nguoi_a_handoff/pose_job1_wa01_wa03_wa04_wa05.xml`, `work/nguoi_a_handoff/cvat_upload/job1_oms_cvat11.zip`, `work/nguoi_a_handoff/cvat_upload/job1_pose_cvat11.zip`, `work/nguoi_a_handoff/CP3_notes_for_Khoa.md`, `work/nguoi_a_handoff/CP1_calibration_notes.md` (chỉ dùng cục bộ).
  - Các tệp mức nhóm có dữ liệu đối chiếu của Job 1 sau khi Reviewer gộp: `exports/before/oms.xml`, `exports/before/pose.xml`, `exports/after/oms.xml`, `exports/after/pose.xml`, `qc/qc_form.csv`, `qc/review_log.csv`, `reports/before/`, `reports/after/`, `report/team/group_report.md`.
- **Lệnh kiểm tra lại (chạy từ gốc repo trong `.venv`)**:

```bash
python -m oms_lab strip-metadata
python -m oms_lab normalize --input exports/after --manifest work/images.jsonl --out work/after
python -m oms_lab check --input work/after --out reports/after --config config/lab.yaml --fail-on-confirmed-errors
python -m oms_lab verify-submission
```
