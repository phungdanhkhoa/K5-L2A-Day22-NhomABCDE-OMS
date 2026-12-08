## Seat map và bộ dữ liệu

- **Ca và lớp** · K5 L2A, ca sáng (`class-a`). Gói phát có tên `class-a-student.zip`. Manifest xác nhận 20 ảnh tiền tố `d22_wa`. Mã `pack_id` riêng cần đối chiếu thông tin từ Coach nếu lớp có cấp.
- **Seat map** · `config/seat_maps/zoe_rear.json`, ID `zoe_rear_v1`, camera hàng ghế sau Renault Zoe `sviro_zoe_rear`. Ghế lái `S1` và ghế phụ `S2` nằm ngoài tầm quan sát (`not_present`). Gán `S3`, `S4`, `S5` lần lượt cho chỗ bên trái, giữa và bên phải ảnh, dựa vào vị trí hông đặt trên bệ ghế.
- **Phạm vi** · 20 ảnh bài làm `d22_wa01.jpg`–`d22_wa20.jpg`. Mười ảnh `w01`–`w10` bắt đầu từ trang nhãn trống, còn `w11`–`w20` dùng prelabel để sửa theo ảnh. Manifest đánh dấu 8 ảnh yêu cầu Pose 17 gồm `w01`, `w03`, `w04`, `w05`, `w08`, `w09`, `w13`, `w20`. Bốn ảnh calibration phục vụ bước thống nhất nhãn của nhóm.
- **Nguồn và giấy phép** · SVIRO / DFKI, ảnh RGB tổng hợp của cabin xe (`capture_kind=synthetic`), giấy phép CC BY-NC-SA 4.0. Ghi công SVIRO / DFKI, sử dụng phi thương mại và giữ cùng giấy phép khi chia sẻ bản chỉnh sửa. JPEG của gói lớp và prelabel được giữ trên máy lab. Xem `docs/DATA_USAGE.md` và `data/licenses/SVIRO.md`.
