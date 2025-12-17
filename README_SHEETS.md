# 📊 Cookie Extractor với Google Sheets Integration

Hệ thống lấy cookies tự động và đồng bộ lên Google Sheets với ProfileID làm key.

## 🎯 Tính năng mới - Google Sheets Sync

### ✨ Tự động đẩy cookies lên Sheets
- Mỗi profile = 1 row trong Sheet
- ProfileID là key (tự động update nếu đã tồn tại)
- Lưu đầy đủ metadata: timestamp, URL, số cookies, file path
- Cookies được lưu dạng JSON trong sheet

### 📊 Cấu trúc Google Sheet

| ProfileID | LastUpdated | CookiesCount | URL | Status | FilePath | Cookies_JSON |
|-----------|-------------|--------------|-----|--------|----------|--------------|
| profile_01 | 2024-12-17 10:30:00 | 25 | https://google.com | Success | /path/to/cookies.json | {...} |

## 🚀 Cài đặt

### 1. Cài dependencies

```bash
pip install -r requirements.txt
```

Hoặc:

```bash
pip install selenium webdriver-manager
pip install gspread google-auth google-auth-oauthlib google-auth-httplib2
```

### 2. Cấu hình Google Sheets (Tùy chọn)

Nếu muốn dùng tính năng đồng bộ Google Sheets:

1. **Tạo Service Account trên Google Cloud Console**
   - Xem hướng dẫn chi tiết: [GOOGLE_SHEETS_SETUP.md](GOOGLE_SHEETS_SETUP.md)

2. **Download credentials JSON**
   - Đổi tên thành: `google_credentials.json`
   - Đặt vào thư mục gốc của project

3. **Test kết nối**
   ```bash
   python test_sheets.py
   ```
   Hoặc double-click: `TEST_SHEETS.bat`

## 📱 Sử dụng

### Khởi động App

**Cách 1: Double-click (Dễ nhất)**
```
Double-click: START_APP.bat
```

**Cách 2: Command line**
```bash
python src/app_gui.py
```

### Bật Google Sheets Sync

1. Mở app
2. Trong Settings:
   - ✅ Tick "📊 Đồng bộ Google Sheets"
   - Chọn file credentials
   - Click "Test" để kiểm tra kết nối
3. Lấy cookies → **Tự động đẩy lên Sheets!**

## 🔄 Quy trình hoạt động

```
1. Thêm Profile mới
   ↓
2. App tự động hỏi có muốn lấy cookie không
   ↓
3. Click "Yes"
   ↓
4. Browser mở → Lấy cookies → Lưu file JSON
   ↓
5. [Nếu bật Sheets Sync]
   ↓
6. Tự động đẩy lên Google Sheets
   ↓
7. Check ProfileID đã tồn tại?
   ├─ Có → UPDATE row
   └─ Không → INSERT row mới
```

## 📊 Google Sheets Features

### Chế độ Compact (Mặc định)
- Tất cả profiles trong 1 sheet
- 1 profile = 1 row
- Dễ xem tổng quan
- ProfileID làm key

### Chế độ Detailed (Optional)
- Mỗi profile có 1 worksheet riêng
- Mỗi cookie = 1 row
- Chi tiết: Name, Value, Domain, Path, Expiry, etc.

## 📁 Cấu trúc Project

```
Cookie_tools/
├── START_APP.bat                 # Launcher
├── TEST_SHEETS.bat               # Test Sheets connection
├── CHECK_SYSTEM.bat              # Kiểm tra hệ thống
├── google_credentials.json       # 🔐 Credentials (không commit!)
├── requirements.txt              # Dependencies
├── GOOGLE_SHEETS_SETUP.md        # Hướng dẫn setup Sheets
├── README_SHEETS.md              # File này
├── src/
│   ├── app_gui.py                # Desktop App
│   ├── cookie_extractor.py       # Core logic + Sheets sync
│   ├── sheets_sync.py            # 🆕 Google Sheets integration
│   ├── config.py
│   ├── driver_factory.py
│   ├── profiles/
│   └── cookies/
├── test_sheets.py                # Test Sheets connection
└── check_system.py               # System checker
```

## ⚙️ Cấu hình nâng cao

### Tắt Sheets Sync cho profile cụ thể

Trong code [cookie_extractor.py](src/cookie_extractor.py):

```python
# Tắt sync cho extraction này
extractor = CookieExtractor(
    sheets_sync=False  # Không đồng bộ Sheets
)
```

### Dùng Detailed Mode

Uncomment dòng này trong [cookie_extractor.py](src/cookie_extractor.py):

```python
# Tạo worksheet chi tiết (optional)
self.sheets_manager.sync_cookies_detailed(
    profile_name, cookies, url, cookie_file
)
```

## 🔐 Bảo mật

### ⚠️ QUAN TRỌNG

- **KHÔNG** commit file `google_credentials.json` lên Git!
- File này đã được thêm vào `.gitignore`
- Giữ credentials an toàn
- Không chia sẻ với người khác

### Google Sheets Permissions

- Service Account cần quyền **Editor** trên Sheet
- Hoặc chia sẻ Sheet với email Service Account
- Email format: `xxx@xxx.iam.gserviceaccount.com`

## 📊 Xem data trên Google Sheets

1. Truy cập Google Sheets
2. Mở spreadsheet "Cookie Extractor Data"
3. Xem data realtime:
   - ProfileID: Tên profile
   - LastUpdated: Lần cập nhật gần nhất
   - CookiesCount: Số lượng cookies
   - Status: Success/Failed
   - Cookies_JSON: Full cookies data

## 🔄 Update cookies

Khi lấy cookies lại cho profile đã tồn tại:
- ProfileID tìm thấy → **UPDATE** row cũ
- Timestamp, cookies_count, status tự động cập nhật
- Lịch sử được ghi đè

## 💡 Tips & Tricks

### Bulk update nhiều profiles

```bash
# CLI mode
python src/get_cookies.py profile_01 profile_02 profile_03
```

Tất cả sẽ tự động sync lên Sheets (nếu bật).

### Export từ Sheets về JSON

```python
from sheets_sync import SheetsSyncManager

manager = SheetsSyncManager()
manager.connect()

# Lấy data của profile
data = manager.get_profile_data("profile_01")
print(data["cookies_json"])
```

### Xóa profile khỏi Sheets

```python
manager.delete_profile("profile_01")
```

## 🐛 Xử lý lỗi

### "gspread.exceptions.SpreadsheetNotFound"
**Nguyên nhân:** Sheet chưa được chia sẻ với Service Account

**Giải pháp:**
1. Mở Google Sheet
2. Click Share
3. Thêm email Service Account
4. Chọn quyền Editor

### "Quota exceeded"
**Nguyên nhân:** Vượt quá 300 requests/minute

**Giải pháp:**
- Đợi 1 phút
- Hoặc giảm tần suất sync
- App tự động retry

### "Authentication failed"
**Nguyên nhân:** Credentials không hợp lệ

**Giải pháp:**
1. Kiểm tra file credentials JSON
2. Tạo lại Service Account
3. Download credentials mới

## 📈 Roadmap

- [ ] Dashboard web để xem cookies
- [ ] Scheduled auto-update
- [ ] Export cookies format khác (Netscape)
- [ ] Import cookies từ Sheets vào browser
- [ ] Notification khi cookies hết hạn

## 🤝 Contribution

Mọi đóng góp đều được chào đón!

---

**Developed with ❤️ for Cookie Management + Google Sheets Integration**

🍪 + 📊 = 🚀
