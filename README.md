# TEID · Nhật ký ăn và tập

App web cài được lên điện thoại (PWA) để ghi bữa ăn, buổi tập, cân nặng và theo dõi mục tiêu calo.
Chạy được khi không có mạng. **Nhật ký chỉ lưu trên điện thoại** (localStorage), không gửi đi đâu.

## Dữ liệu
| Tệp | Nội dung | Nguồn |
|---|---|---|
| `data/vdd-thuc-pham.json` | 853 thực phẩm, tính cho 100 g phần ăn được | Viện Dinh dưỡng Quốc gia, trang tra cứu giá trị dinh dưỡng thực phẩm |
| `data/vdd-mon-an.json` | 1.092 món ăn, tính cho 1 suất (nguồn không công bố khối lượng suất) | Viện Dinh dưỡng Quốc gia, trang tra cứu giá trị dinh dưỡng món ăn |
| `data/thuc-pham-bo-sung.json` | Một số món đã nấu chín | USDA FoodData Central; món ước tính từ ảnh |
| `data/thu-vien-nhom.json` | Nhóm thể loại của từng mục trong thư viện Thêm món; `an` = thực phẩm sống cần nấu, ẩn khỏi thư viện | `python tools/build_thu_vien.py` |
| `data/bai-tap.json` | 40 mức bài tập với hệ số MET | 2024 Adult Compendium of Physical Activities; pickleball: Smith, Buchanan & Dalleck (IJREP) |

Trường viết tắt: `c` mã, `n` tên, `g` nhóm, `r` vùng, `k` kcal, `p` đạm, `f` béo, `cb` bột đường, `x` xơ, `na` natri (mg), `ch` cholesterol (mg), `w` = 1 khi năng lượng nguồn lệch nhiều so với 4×đạm + 9×béo + 4×bột đường.

Cập nhật dữ liệu Viện: `python tools/update_vdd.py`, rồi `python tools/build_mon_chin.py`, `python tools/build_quy_doi_chin.py`, `python tools/build_thu_vien.py`, sau đó tăng `VERSION` trong `sw.js`.

Thư viện Thêm món gộp các mục cùng tên thành một dòng (gram chín hoặc suất, chọn nguồn trong bảng nhập) và ẩn mục chỉ có định lượng sống.

## Đưa lên GitHub Pages
1. Settings → Pages → Build and deployment → Source: **Deploy from a branch**, Branch: `main`, thư mục `/ (root)`.
2. Sau 1–2 phút, app ở `https://<tài-khoản>.github.io/teid/`.
3. Trên điện thoại: mở địa chỉ trên → *Thêm vào màn hình chính* (iPhone: nút Chia sẻ; Android/Chrome: menu ⋮ → Cài đặt ứng dụng).

## Sao lưu
Dữ liệu nằm trong trình duyệt của điện thoại. Xoá dữ liệu trình duyệt hoặc gỡ app sẽ mất nhật ký.
Vào **Tiến độ → Sao lưu ra tệp** mỗi tuần; **Khôi phục từ tệp** để chuyển sang máy khác.

## Mã nhập từ Claude
Claude tính bữa ăn từ ảnh rồi gửi một đoạn JSON; dán vào **Tiến độ → Nhập mã từ Claude**:
```json
{"teid":1,"days":[{"date":"2026-12-10","meals":[{"id":"m-...","slot":"Trưa","time":"12:00","title":"...","kcal":531,"protein":40.4,"fat":21.1,"carb":45.7,"items":[{"name":"Cơm trắng","amount":"150 g","kcal":195}]}],"workouts":[],"weight":79.6}],"foods":[]}
```
`slot`: Sáng, Trưa, Tối, Phụ. Mục trùng `id` sẽ không nhập lại.

## Lưu ý
Số liệu calo là ước tính (sai số có thể ±20–30%). Thước đo cuối cùng là cân nặng trung bình theo tuần.
Dữ liệu Viện Dinh dưỡng lấy từ API của trang tra cứu công khai; dùng cho mục đích cá nhân.
