# 🍪 Cookie Extractor - Desktop App

Ứng dụng desktop để quản lý và lấy cookies từ nhiều Chrome profiles.

## ✨ Tính năng chính

### 🎯 Giao diện Desktop hiện đại
- ✅ GUI thân thiện, dễ sử dụng
- ✅ Real-time progress bar
- ✅ Live logs với màu sắc
- ✅ Responsive design

### 📋 Quản lý Profiles
- ✅ **Tự động quét profiles mới** (auto-detect)
- ✅ Thêm profile từ Chrome User Data
- ✅ Tạo profile mới
- ✅ Xóa profiles
- ✅ Chọn nhiều profiles cùng lúc

### 🍪 Lấy Cookies
- ✅ **Tự động lấy cookies khi thêm profile mới**
- ✅ Lấy từ 1 hoặc nhiều profiles
- ✅ Lấy từ tất cả profiles
- ✅ Tùy chỉnh URL và thời gian đợi
- ✅ Progress tracking real-time

### 📊 Giám sát & Logs
- ✅ Hiển thị tiến trình chi tiết
- ✅ Live logs với timestamp
- ✅ Lịch sử extraction
- ✅ Thông báo kết quả

## 🚀 Cài đặt

### 1. Cài dependencies

```bash
pip install selenium webdriver-manager
```

### 2. Chạy ứng dụng

**Cách 1: Double-click (Windows)**
```
Double-click vào file: run_app.py
```

**Cách 2: Command line**
```bash
python src/app_gui.py
```

**Cách 3: Từ root folder**
```bash
python run_app.py
```

## 📖 Hướng dẫn sử dụng

### 🆕 Thêm Profile Mới (TỰ ĐỘNG QUÉT COOKIE)

1. Click nút **"➕ Thêm Profile"**
2. Chọn một trong hai cách:
   - **Copy từ Chrome User Data**: Copy profile Chrome có sẵn
   - **Tạo mới**: Tạo profile rỗng

3. **App sẽ TỰ ĐỘNG HỎI** có muốn quét cookie ngay không
4. Click **"Yes"** → Cookie được lấy tự động! 🎉

### 🍪 Lấy Cookies

#### Từ 1 hoặc nhiều profiles:
1. Chọn profile(s) trong danh sách (giữ Ctrl để chọn nhiều)
2. Cấu hình URL và thời gian đợi (nếu cần)
3. Click **"🚀 Lấy Cookie (Profiles đã chọn)"**

#### Từ tất cả profiles:
1. Click **"🔥 Lấy Cookie (TẤT CẢ Profiles)"**
2. Xác nhận
3. Chờ app xử lý tuần tự

### 🔄 Auto-Detection

App tự động theo dõi thư mục `profiles/`:
- Khi bạn copy profile mới vào folder
- App tự động phát hiện và refresh danh sách
- Không cần restart!

### 📁 Xem Cookies đã lưu

Click **"📁 Mở thư mục Cookies"** → Mở folder chứa tất cả file cookies

## 🖼️ Giao diện

```
╔════════════════════════════════════════════════════════╗
║          🍪 Cookie Extractor Pro                       ║
╠════════════════════════════════════════════════════════╣
║                                                        ║
║  📋 DANH SÁCH PROFILES    │    ⚙️ CÀI ĐẶT             ║
║  ┌──────────────────────┐ │    🌐 URL: ____________    ║
║  │ 📁 profile_01        │ │    ⏱️ Thời gian: [20]s    ║
║  │ 📁 profile_99        │ │                            ║
║  │                      │ │    🚀 Lấy Cookie (Chọn)    ║
║  └──────────────────────┘ │    🔥 Lấy Cookie (Tất cả)  ║
║                           │    📁 Mở thư mục Cookies   ║
║  [➕][🔄][🗑️]            │                            ║
║                           │    📊 TIẾN TRÌNH           ║
║                           │    [████████░░] 80%        ║
║                           │                            ║
║                           │    📝 LOGS                 ║
║                           │    [Log messages here...]  ║
╚════════════════════════════════════════════════════════╝
```

## 📂 Cấu trúc Project

```
Cookie_tools/
├── run_app.py              # Launcher (double-click để chạy)
├── src/
│   ├── app_gui.py          # 🆕 Desktop App (GUI)
│   ├── cookie_extractor.py # 🆕 Core logic (tách riêng)
│   ├── config.py           # Cấu hình
│   ├── driver_factory.py   # Chrome driver factory
│   ├── get_cookies.py      # CLI version (cũ)
│   ├── profiles/           # Chrome profiles
│   │   ├── profile_01/
│   │   └── profile_99/
│   └── cookies/            # Output cookies
│       └── cookies_profile_01_20241217_123456.json
├── requirements.txt
└── README.md
```

## ⚙️ Cấu hình

### URL mặc định
Thay đổi trong GUI hoặc trong `cookie_extractor.py`:
```python
url = "https://www.google.com"
```

### Thời gian đợi
Điều chỉnh trong GUI hoặc:
```python
wait_time = 20  # giây
```

## 🔥 Tính năng nổi bật

### 1. **Tự động quét khi thêm profile**
- Thêm profile → App hỏi có muốn lấy cookie ngay không
- Click Yes → Tự động lấy cookie
- Không cần thao tác thủ công! 🎯

### 2. **Auto-detection profiles**
- Copy profile vào folder `src/profiles/`
- App tự động phát hiện (5s)
- Danh sách tự động cập nhật

### 3. **Multi-threading**
- GUI không bị đơ khi extract cookies
- Progress bar cập nhật real-time
- Logs hiển thị live

### 4. **User-friendly**
- Chọn nhiều profiles bằng Ctrl + Click
- Drag & resize panels
- Dark theme cho logs
- Status bar hiển thị trạng thái

## ⚠️ Lưu ý

### Chrome Profile đang sử dụng
Nếu Chrome đang mở với profile đó, cần đóng Chrome trước khi extract cookies.

### Permissions
App cần quyền đọc/ghi vào:
- `src/profiles/` - Đọc profiles
- `src/cookies/` - Ghi cookies
- Chrome User Data (khi copy profile)

### Thời gian đợi
- Tăng nếu trang load chậm
- Tăng nếu cần login thủ công
- Mặc định: 20s

## 🐛 Xử lý lỗi

### "Chrome is already running"
**Giải pháp:** Đóng tất cả cửa sổ Chrome

### "Profile không tồn tại"
**Giải pháp:** 
- Kiểm tra folder `src/profiles/`
- Click **"🔄 Refresh"**

### "Không tìm thấy cookies"
**Giải pháp:**
- Tăng thời gian đợi
- Kiểm tra đã login chưa
- Kiểm tra URL đúng chưa

## 🎨 Tùy chỉnh UI

Bạn có thể thay đổi màu sắc trong `app_gui.py`:

```python
# Header color
bg="#2C3E50"

# Button colors
bg="#3498DB"  # Blue
bg="#27AE60"  # Green
bg="#E74C3C"  # Red
```

## 🚀 Nâng cấp tiếp theo

- [ ] Scheduler - Lấy cookies định kỳ tự động
- [ ] Export cookies dạng Netscape format
- [ ] Import cookies vào browser
- [ ] Parallel extraction (nhiều profiles cùng lúc)
- [ ] Cloud backup
- [ ] Encryption cho cookies

## 📝 Changelog

### v2.0.0 (2024-12-17)
- ✅ Tạo Desktop App với GUI
- ✅ Tự động quét cookie khi thêm profile
- ✅ Auto-detection profiles mới
- ✅ Multi-threading support
- ✅ Real-time progress & logs
- ✅ Copy profiles từ Chrome
- ✅ Quản lý profiles (thêm/xóa)

### v1.0.0
- Console app cơ bản

## 📧 Support

Nếu gặp vấn đề, tạo Issue với thông tin:
- OS version
- Python version
- Error message
- Screenshots

---

**Developed with ❤️ for Cookie Extraction**

🍪 Happy Cookie Extracting! 🍪
