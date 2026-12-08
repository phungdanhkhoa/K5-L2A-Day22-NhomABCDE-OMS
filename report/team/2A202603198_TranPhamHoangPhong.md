# Báo cáo cá nhân Day 22 OMS

- **Họ và tên**: Trần Phạm Hoàng Phong
- **MSSV**: 2A202603198
- **Vai trò**: Người D — Gán độc lập lần 2 (Double-blind OMS & Pose 17) và hỗ trợ đối chiếu review
- **Ca học & gói dữ liệu**: `K5-L2A`, ca sáng (`class-a`), mã gói `class-a-student`, `960×640`, seat map `zoe_rear_v1`

> *Ghi chú tổng hợp hồ sơ*: Báo cáo này được Trưởng nhóm (Phùng Danh Khoa) tổng hợp trực tiếp từ hai tệp export CVAT 1.1 độc lập do Trần Phạm Hoàng Phong bàn giao (`04_Phong_oms_independent.zip` và `04_Phong_pose_independent.zip`) cùng kết quả đối chiếu trong `work/phong_diff/` và `qc/review_log.csv` để Phong và Trưởng nhóm xác nhận trước khi nộp.

## Phần việc phụ trách

- **Gán độc lập lần 2 OMS (5 ảnh: `d22_wa08.jpg`, `d22_wa11.jpg`, `d22_wa13.jpg`, `d22_wa15.jpg`, `d22_wa17.jpg`)**: Vẽ mới độc lập hoàn toàn trên ảnh gốc `960×640` không mở XML của lượt 1, tổng cộng **14 box** (`7 person` gồm `3 adult` + `4 child`, `6 child_seat`, `1 item`) với đầy đủ thuộc tính `seat`, `age`, `belt`, `can_review`.
  - `d22_wa08.jpg` (3 box): `person` `S3` (`child`, `not_fastened`, `can_review=true`, `[94.26, 247.95, 366.50, 558.32]`), `person` `S5` (`adult`, `not_fastened`, `can_review=false`, `[531.10, 89.86, 960.00, 640.00]`), `child_seat` `S3` (`[86.31, 213.97, 407.66, 631.38]`).
  - `d22_wa11.jpg` (2 box): `person` `S3` (`adult`, `not_fastened`, `can_review=false`, `[4.06, 85.52, 410.50, 636.62]`), `person` `S5` (`adult`, `not_fastened`, `can_review=false`, `[551.70, 200.90, 960.00, 640.00]`).
  - `d22_wa13.jpg` (3 box): `person` `S3` (`child`, `not_fastened`, `can_review=true`, `[118.40, 383.80, 321.87, 640.00]`), `child_seat` `S3` (`[66.60, 337.31, 371.45, 640.00]`), `item` `S5` (`[575.50, 306.10, 822.73, 572.95]`).
  - `d22_wa15.jpg` (3 box): `person` `S3` (`adult`, `not_fastened`, `can_review=false`, `[1.88, 99.56, 427.07, 638.13]`), `person` `S5` (`child`, `not_fastened`, `can_review=true`, `[599.70, 227.55, 814.17, 567.52]`), `child_seat` `S5` (`[543.20, 208.20, 833.54, 631.52]`).
  - `d22_wa17.jpg` (3 box): `person` `S3` (`child`, `not_fastened`, `can_review=true`, `[128.31, 234.40, 372.75, 580.01]`), `child_seat` `S3` (`[133.00, 211.00, 412.09, 640.00]`), `child_seat` `S5` (`[555.06, 173.23, 918.44, 638.70]`).
- **Gán độc lập lần 2 Pose 17 (3 ảnh: `d22_wa08.jpg`, `d22_wa13.jpg`, `d22_wa20.jpg`)**: Gán độc lập **4 skeleton** 17 điểm theo quy ước phía ảnh 1-based:
  - `d22_wa08.jpg` `S3`: `12 visible` (`1,2,4,6,8,10,11,13,14,15,16,17`), `4 occluded` (`3,7,9,12`), `1 outside` (`5`) → `IN_SCOPE`.
  - `d22_wa08.jpg` `S5`: `12 visible` (`1–3,5–13`), `2 occluded` (`14,15`), `3 outside` (`4,16,17`) → `IN_SCOPE`.
  - `d22_wa13.jpg` `S3`: `14 visible` (`1,2,4,6–11,13–17`), `2 occluded` (`3,12`), `1 outside` (`5`) → `IN_SCOPE`.
  - `d22_wa20.jpg` `S5`: `15 visible` (`1–3,5–12,14–17`), `1 occluded` (`13`), `1 outside` (`4`) → `IN_SCOPE`.

## Đóng góp và kiểm chéo

- **Phát hiện giúp nâng chất lượng bản OMS (`before → after`)**:
  - **Sửa `belt` trẻ `S3` trên `d22_wa08.jpg` (`2e0451039b057f52-b1`)**: Bản độc lập gán `belt=not_fastened` trong khi bản nhóm ban đầu để `unknown`; khi reviewer kiểm tra lại thấy rõ áo sọc vùng ngực/bụng không có dây an toàn và đã cập nhật theo bản Phong vào `exports/after/oms.xml`.
  - **Kiểm tra độ ôm khít box trẻ `S3` trên `d22_wa17.jpg` (`1de5b86e08166adf-b3`)**: Nhờ đối chiếu song song hai bản, reviewer phát hiện bản chính bị cắt 9 px mũi ủng bên trái (`xtl=123 → 114`), đưa IoU giữa hai bản lên `0.9007`.
- **Phát hiện giúp chuẩn hóa bản Pose 17 (`before → after`)**:
  - Qua đối chiếu với bản Pose độc lập của Phong trên `wa08, wa13, wa20`, reviewer đã phát hiện và sửa hàng loạt điểm lệch nặng trong bản nháp Job 2 (`wa08` `S3` `#17` lệch `22.2 px`, `wa08` `S5` `#9` lệch `21.8 px`, `wa13` `S3` `#17` lệch `19.1 px`, `wa20` `S5` `#14` gối lệch `32.8 px` xuống ống chân), nâng độ đồng thuận trạng thái toàn tập Pose đối chiếu từ **`0.8382 → 0.9559`** và hạ sai lệch trung bình từ **`10.24 px → 2.27 px`**.
- **Một ca bất đồng đã đối chiếu với Reviewer (`d22_wa08.jpg` và `d22_wa13.jpg`)**:
  - Trên `d22_wa08.jpg` `S5` (`2e0451039b057f52-p2`), bản độc lập đánh dấu 2 khớp gối `#14` `(824.21, 633.26)` và `#15` `(663.25, 631.37)` là `occluded` sát mép dưới khung; reviewer đối chiếu và kết luận khớp gối thật nằm ngoài khung `y > 640` nên thống nhất giữ `outside` theo `GUIDELINE.md`.
  - Trên `d22_wa13.jpg` `S5` `item` (`a227a59d85cedf62-b1`, IoU `0.7841`) và `S3` `person` (`a227a59d85cedf62-b3`, `belt: unknown vs not_fastened`), reviewer đã kiểm tra tăng sáng `3.5×/8×`, chốt đáy túi ở `y=524` (không lấy phần bóng đổ tới `y=572.95`), giữ `belt=unknown` trên ảnh gốc tối và giữ `occluded=1` trên 9 box chạm biên khung (vì bản độc lập để mặc định `occluded=0`).

## Bằng chứng

- **Gói bàn giao gốc của thành viên**: `04_Phong_oms_independent.zip` (5 ảnh, 14 box) và `04_Phong_pose_independent.zip` (3 ảnh, 4 skeleton), giải nén cục bộ tại `work/phong_independent/oms.xml` và `work/phong_independent/pose.xml` (giữ trong `work/`, không commit lên GitHub).
- **Kết quả đối chiếu định lượng với `exports/after/` (`work/phong_diff/diff_report.md` & `diff_report.json`)**:
  - **OMS (5 ảnh)**: `14/14` box khớp (`0` thiếu, `0` thừa), `mean IoU = 0.9347`, `min IoU = 0.7841`, `12/14` đạt ngưỡng IoU rubric, `100%` đồng thuận `label`, `seat`, `age`, `can_review`; còn `1` bất đồng `belt` (`wa13` `S3`) và `9` khác biệt cờ `occluded` đã giải trình trong [qc/review_log.csv](../../qc/review_log.csv).
  - **Pose 17 (3 ảnh)**: `4/4` skeleton khớp (`wa08` `S3/S5`, `wa13` `S3`, `wa20` `S5`), đồng thuận trạng thái **`65/68` (`0.9559`)**, khoảng cách Euclid trung bình **`2.27 px`** (cùng `visible`: trung bình **`2.13 px`**, tối đa **`6.34 px`**). Riêng `d22_wa20.jpg` `S5` đạt `17/17` trạng thái, trung bình `1.44 px`.
- **Tệp liên quan**: [qc/review_log.csv](../../qc/review_log.csv), [report/team/group_report.md](group_report.md), [src/double_annotation_audit.py](../../src/double_annotation_audit.py).
