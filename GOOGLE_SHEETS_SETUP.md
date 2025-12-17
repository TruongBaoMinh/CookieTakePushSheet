# 📊 Hướng dẫn cấu hình Google Sheets API

## Bước 1: Tạo Google Cloud Project

1. Truy cập [Google Cloud Console](https://console.cloud.google.com/)
2. Tạo project mới hoặc chọn project có sẵn
3. Đặt tên project: "Cookie Extractor"

## Bước 2: Bật Google Sheets API

1. Vào **APIs & Services** → **Library**
2. Tìm kiếm "Google Sheets API"
3. Click **Enable**
4. Tìm kiếm "Google Drive API"  
5. Click **Enable**

## Bước 3: Tạo Service Account

1. Vào **APIs & Services** → **Credentials**
2. Click **Create Credentials** → **Service Account**
3. Điền thông tin:
   - Service account name: `cookie-extractor`
   - Service account ID: Tự động tạo
   - Click **Create and Continue**
4. Role: Chọn **Editor** (hoặc để trống)
5. Click **Done**

## Bước 4: Tạo JSON Key

1. Click vào Service Account vừa tạo
2. Tab **Keys** → **Add Key** → **Create new key**
3. Chọn **JSON**
4. Click **Create** → File JSON sẽ được tải về

## Bước 5: Cấu hình trong Project

1. Đổi tên file JSON thành: `google_credentials.json`
2. Copy file vào thư mục gốc của project:
   ```
   Cookie_tools/
   ├── google_credentials.json  ← Đặt file vào đây
   ├── src/
   └── ...
   ```

## Bước 6: Chia sẻ Google Sheets

1. Mở file `google_credentials.json`
2. Copy địa chỉ email trong field `client_email`:
   ```json
   {
     "client_email": "cookie-extractor@project-id.iam.gserviceaccount.com"
   }
   ```
3. Tạo Google Sheet mới hoặc mở Sheet có sẵn
4. Click **Share**
5. Paste email service account vào
6. Chọn quyền **Editor**
7. Bỏ tick "Notify people"
8. Click **Share**

## Bước 7: Cài đặt thư viện

```bash
pip install gspread google-auth google-auth-oauthlib google-auth-httplib2
```

Hoặc:

```bash
pip install -r requirements.txt
```

## Bước 8: Test kết nối

```bash
python test_sheets.py
```

## ⚙️ Cấu hình trong App

1. Mở app GUI
2. Vào **Settings** → **Google Sheets**
3. Tick ✅ **Enable Google Sheets Sync**
4. Chọn file credentials: `google_credentials.json`
5. Click **Test Connection**

## 📊 Cấu trúc Sheet

App sẽ tự động tạo sheet với cấu trúc:

| ProfileID | LastUpdated | CookiesCount | URL | Status | FilePath | Cookies_JSON |
|-----------|-------------|--------------|-----|--------|----------|--------------|
| profile_01 | 2024-12-17 10:30:00 | 25 | https://google.com | Success | /path/to/cookies.json | {...} |

### Giải thích các cột:

- **ProfileID**: Tên profile (KEY - dùng để update)
- **LastUpdated**: Thời gian cập nhật cuối
- **CookiesCount**: Số lượng cookies
- **URL**: URL đã lấy cookies
- **Status**: Success/Failed
- **FilePath**: Đường dẫn file JSON
- **Cookies_JSON**: Toàn bộ cookies dạng JSON

## 🔄 Chế độ hoạt động

### Chế độ 1: Compact (Mặc định)
- Tất cả profiles trong 1 sheet
- Mỗi profile = 1 row
- ProfileID là key để update

### Chế độ 2: Detailed
- Mỗi profile có 1 worksheet riêng
- Mỗi cookie là 1 row riêng
- Các trường: Name, Value, Domain, Path, Expiry, Secure, HttpOnly

## ⚠️ Lưu ý

### Bảo mật
- ⚠️ **KHÔNG** commit file `google_credentials.json` lên Git!
- Đã thêm vào `.gitignore`
- Giữ file credentials an toàn

### Giới hạn API
- Google Sheets API có giới hạn: 300 requests/minute
- App tự động retry nếu vượt limit

### Quyền truy cập
- Service Account cần quyền Editor trên Sheet
- Hoặc chia sẻ Sheet với email của Service Account

## 🐛 Xử lý lỗi thường gặp

### "gspread.exceptions.SpreadsheetNotFound"
**Giải pháp:**
- Chia sẻ Sheet với email Service Account
- Kiểm tra tên Sheet có đúng không

### "google.auth.exceptions.DefaultCredentialsError"
**Giải pháp:**
- Kiểm tra file credentials có đúng vị trí không
- Kiểm tra format JSON có hợp lệ không

### "insufficient authentication scopes"
**Giải pháp:**
- Tạo lại credentials với đủ quyền
- Enable cả Google Sheets API và Drive API

## 📝 File credentials.json mẫu

```json
{
  "type": "service_account",
  "project_id": "your-project-id",
  "private_key_id": "...",
  "private_key": "-----BEGIN PRIVATE KEY-----\n...\n-----END PRIVATE KEY-----\n",
  "client_email": "cookie-extractor@your-project.iam.gserviceaccount.com",
  "client_id": "...",
  "auth_uri": "https://accounts.google.com/o/oauth2/auth",
  "token_uri": "https://oauth2.googleapis.com/token",
  "auth_provider_x509_cert_url": "https://www.googleapis.com/oauth2/v1/certs",
  "client_x509_cert_url": "..."
}
```

## ✅ Hoàn thành!

Sau khi cấu hình xong, mỗi lần lấy cookies:
1. Cookies được lưu vào file JSON (như cũ)
2. **TỰ ĐỘNG** đẩy lên Google Sheets
3. Nếu ProfileID đã tồn tại → **UPDATE**
4. Nếu ProfileID mới → **INSERT**

---

🎉 **Chúc mừng! Bạn đã cấu hình xong Google Sheets integration!**
