# Báo cáo cá nhân Day 22 OMS

- **Họ và tên**: Đinh Quốc Tiến
- **MSSV**: 2A202603028
- **Vai trò**: Người C — Sửa Prelabel OMS (Job 3 & Job 4: `d22_wa11.jpg`–`d22_wa20.jpg`, ca sáng `class-a`)

## Phần việc phụ trách

- **Calibration CP1 (`d22_c01.jpg`–`d22_c04.jpg`, cục bộ — không nộp)**: rà soát 4 ảnh calibration cùng nhóm để thống nhất quy ước seat map `zoe_rear.json` (`S3/S4/S5`, tuyệt đối không gán `S1/S2`), quy ước `child_seat` trống vẫn phải vẽ, cách bật `age=child` + `can_review=true`, và quy tắc phân biệt `belt` (`fastened` / `not_fastened` / `unknown`).
- **OMS (Task OMS — Job 3 & Job 4, `prelabel=work_noisy.xml`)**: đối chiếu từng ảnh gốc `960x640` và sửa toàn bộ box, lớp nhãn, thuộc tính cho 10 ảnh `d22_wa11.jpg`–`d22_wa20.jpg` (từ 19 box nhiễu thành 24 box chuẩn).
- **Phối hợp Pose 17**: ưu tiên xử lý xong `d22_wa13.jpg` và `d22_wa20.jpg` đầu tiên, xác nhận mã `seat` khớp với bản Pose 17 của Vinh (`d22_wa13.jpg` → `person` tại `S3`; `d22_wa20.jpg` → `person` tại `S5`).

## Đóng góp và kiểm chéo

- **Phân loại các lỗi hệ thống phát hiện trong `prelabel/work_noisy.xml`**:
  1. **Lỗi cấu trúc & layout bắt được qua `oms_lab check` (3 `ERROR`, 1 `REVIEW`)**:
     - `E_SEAT_LAYOUT` (1 lỗi): `d22_wa11.jpg` gán `seat=S1` không tồn tại trên camera hàng sau `zoe_rear` → sửa về `S3`.
     - `E_SCHEMA` (2 lỗi): thiếu thuộc tính `belt` trên `person` ở `d22_wa12.jpg` (`S3`) và `d22_wa19.jpg` (`S5`) → bổ sung `unknown` / `not_fastened` theo bằng chứng ảnh.
     - `R_DUP_SEAT` (1 cảnh báo): 2 box `person` trùng nhau trên cùng ghế `S3` ở `d22_wa14.jpg` → xóa box trùng bên trong.
  2. **Lỗi trực quan nguy hiểm (checker không tự bắt được, phải soi trực tiếp trên ảnh gốc và tăng sáng vùng tối)**:
     - **Bỏ sót `person` (5 ca — trong đó có 4 trẻ em nguy cơ Rework)**: thiếu `person` người lớn ở `S5` (`d22_wa11.jpg`), thiếu `person` trẻ em ở `S3` (`d22_wa13.jpg`, `d22_wa17.jpg`, `d22_wa18.jpg`) và ở `S5` (`d22_wa20.jpg`).
     - **Nhầm `age=child` thành `adult` và thiếu `child_seat`**: `d22_wa15.jpg` (`S5`) gán nhầm trẻ em thành `adult` (`can_review=false`) và bỏ sót box `child_seat`.
     - **Nhầm `item` thành `person` kèm `belt=fastened` giả (3 ca)**: thùng carton ở `d22_wa12.jpg` (`S5`), túi xách đen trong vùng tối ở `d22_wa16.jpg` (`S3`), ba lô đỏ ở `d22_wa19.jpg` (`S3`) → đổi toàn bộ sang lớp `item` đúng ghế.
- **Phối hợp kiểm chéo với Vinh, Phong & Khoa**:
  - Đã xác nhận khớp `seat` cho 2 ảnh Pose 17 với Vinh (`d22_wa13.jpg` → `S3`, `d22_wa20.jpg` → `S5`).
  - Đã hoàn thiện bảng tổng hợp lỗi prelabel [tien-prelabel-w11-20.md](contributions/tien-prelabel-w11-20.md) để Khoa ghép vào `report/team/group_report.md`.
  - Sẵn sàng đối chiếu 4 ảnh kiểm chéo độc lập (`d22_wa11.jpg`, `d22_wa13.jpg`, `d22_wa15.jpg`, `d22_wa17.jpg`) với bản độc lập của Phong để chốt `exports/after/oms.xml` và `qc/review_log.csv`.
- **Một ca đã giải quyết (`d22_wa15.jpg` — ghế `S5`)**: Trong `work_noisy.xml`, trẻ em mặc áo thun xanh ngồi trên ghế trẻ em ở `S5` bị gán sai thành `person` với `age=adult`, `can_review=false`, đồng thời toàn bộ ghế `child_seat` ở `S5` bị bỏ sót. Nếu không sửa, lỗi gán nhầm trẻ thành người lớn sẽ làm bài rơi thẳng vào quyết định **Rework** theo rubric và thiếu box `child_seat` làm tăng tỷ lệ lỗi `n_bad/n`. Em đã đối chiếu ảnh gốc, chuyển nhãn tuổi sang `age=child`, bật `can_review=true`, cập nhật `belt=not_fastened` theo bằng chứng vùng ngực rõ ràng, và vẽ bổ sung box `child_seat` (`[551, 210, 824, 633]`, `occluded=0`, `seat=S5`). Sau khi chạy lại `oms_lab check`, ca này không còn lỗi `R_CHILD_REVIEW_FLAG` mà ghi nhận `R_PENDING` đúng quy trình để reviewer/Coach xác nhận.

## Bằng chứng

- **Ảnh phụ trách**: `d22_wa11.jpg`–`d22_wa20.jpg` (10 ảnh `960x640`, ca sáng `class-a`; ảnh gốc và `work_noisy.xml` chỉ lưu cục bộ, không commit lên GitHub).
- **Tệp bàn giao trên nhánh `Tien`**:
  - Nhãn OMS Job 3 & Job 4 đã sửa chuẩn (CVAT 1.1, đã bỏ `<meta>`): [handoff/tien/oms_w11_20_fixed.xml](../../handoff/tien/oms_w11_20_fixed.xml)
  - Ghi chú lỗi prelabel `w11`–`w20` đóng góp cho `group_report.md`: [report/team/contributions/tien-prelabel-w11-20.md](contributions/tien-prelabel-w11-20.md)
- **Kết quả tự kiểm trên phạm vi `w11`–`w20` bằng `oms_lab`**:
  - Trước sửa (`work_noisy.xml`): `10` ảnh, `19` box, **`3 ERROR`**, **`1 REVIEW`** (`E_SEAT_LAYOUT` ×1, `E_SCHEMA` ×2, `R_DUP_SEAT` ×1).
  - Sau sửa (`handoff/tien/oms_w11_20_fixed.xml`): `10` ảnh, `24` box (`11 person` gồm 6 `adult` + 5 `child`, `9 child_seat`, `4 item`), **`0 ERROR`**, **`5 REVIEW`** (cả 5 đều là `R_PENDING` do bật `can_review=true` trên 5 box trẻ em ở `d22_wa13`, `d22_wa15`, `d22_wa17`, `d22_wa18`, `d22_wa20`).
- **Tệp liên quan ở mức nhóm**: `reports/noisy/`, `qc/review_log.csv`, `exports/before/oms.xml`, `exports/after/oms.xml`, `report/team/group_report.md`.
