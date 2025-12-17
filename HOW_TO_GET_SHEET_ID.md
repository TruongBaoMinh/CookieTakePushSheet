# 📊 Hướng dẫn lấy Spreadsheet ID và Worksheet Name

## 🔍 Cách lấy Spreadsheet ID

### Bước 1: Mở Google Sheet của bạn

Truy cập Google Sheet bạn muốn sử dụng

### Bước 2: Xem URL

URL sẽ có dạng:
```
https://docs.google.com/spreadsheets/d/SPREADSHEET_ID_O_DAY/edit#gid=0
```

### Bước 3: Copy Spreadsheet ID

**Ví dụ URL:**
```
https://docs.google.com/spreadsheets/d/1BxiMVs0XRA5nFMdKvBdBZjgmUUqptlbs74OgvE2upms/edit#gid=0
                                      ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
                                      ĐÂY LÀ SPREADSHEET ID
```

**Spreadsheet ID:** `1BxiMVs0XRA5nFMdKvBdBZjgmUUqptlbs74OgvE2upms`

Copy phần này và dán vào app!

---

## 📝 Cách lấy Worksheet Name (Tab Name)

### Bước 1: Xem tab ở dưới cùng Sheet

![Worksheet tabs](https://i.imgur.com/example.png)

Mặc định thường là:
- `Sheet1`
- `Sheet2`
- `Trang tính 1`
- Hoặc tên custom bạn đặt

### Bước 2: Nhập đúng tên tab

**Lưu ý:** 
- ✅ Phải ghi **ĐÚNG** tên tab (case-sensitive)
- ✅ Có dấu cách thì ghi đầy đủ
- ❌ `Sheet1` ≠ `sheet1`

---

## 📋 Ví dụ cấu hình trong App

### Ví dụ 1: Sheet mặc định
```
📄 Spreadsheet ID: 1BxiMVs0XRA5nFMdKvBdBZjgmUUqptlbs74OgvE2upms
📝 Worksheet: Sheet1
```

### Ví dụ 2: Sheet tiếng Việt
```
📄 Spreadsheet ID: 1BxiMVs0XRA5nFMdKvBdBZjgmUUqptlbs74OgvE2upms
📝 Worksheet: Danh sách Cookies
```

### Ví dụ 3: Multiple tabs
```
📄 Spreadsheet ID: 1BxiMVs0XRA5nFMdKvBdBZjgmUUqptlbs74OgvE2upms
📝 Worksheet: Production Cookies
```

---

## ⚙️ Cấu hình trong App

### Bước 1: Mở Settings trong App

1. Chạy app: `python src/app_gui.py`
2. Nhìn vào panel bên phải

### Bước 2: Bật Google Sheets

✅ Tick vào: **"📊 Đồng bộ Google Sheets"**

### Bước 3: Nhập thông tin

1. **🔑 Credentials:** Chọn file `google_credentials.json`

2. **📄 Spreadsheet ID:** Paste ID đã copy
   ```
   1BxiMVs0XRA5nFMdKvBdBZjgmUUqptlbs74OgvE2upms
   ```

3. **📝 Worksheet:** Nhập tên tab
   ```
   Sheet1
   ```

### Bước 4: Test kết nối

Click nút **"Test"** để kiểm tra:
- ✅ Credentials có đúng không?
- ✅ Spreadsheet ID có tồn tại không?
- ✅ Worksheet có tồn tại không?
- ✅ Service Account có quyền truy cập không?

---

## 🔐 Phân quyền Sheet

**QUAN TRỌNG:** Sheet phải được chia sẻ với Service Account!

### Cách share Sheet:

1. Mở file `google_credentials.json`
2. Tìm field `client_email`:
   ```json
   {
     "client_email": "cookie-extractor@project-id.iam.gserviceaccount.com"
   }
   ```

3. Copy email đó

4. Vào Google Sheet → Click **Share**

5. Paste email vào, chọn quyền **Editor**

6. **Bỏ tick** "Notify people"

7. Click **Share**

✅ Xong! Giờ app có thể ghi data vào Sheet này!

---

## 🎯 Flow hoàn chỉnh

```
1. Tạo/Mở Google Sheet của bạn
   ↓
2. Lấy Spreadsheet ID từ URL
   ↓
3. Ghi nhớ tên Worksheet (tab) bạn muốn dùng
   ↓
4. Share Sheet với email Service Account
   ↓
5. Vào App → Settings
   ↓
6. Bật Sheets Sync
   ↓
7. Nhập Spreadsheet ID
   ↓
8. Nhập Worksheet Name
   ↓
9. Click Test
   ↓
10. ✅ Nếu pass → Lấy cookies → Tự động fill vào Sheet!
```

---

## 🐛 Xử lý lỗi thường gặp

### "Spreadsheet not found"
**Nguyên nhân:** ID sai hoặc chưa share với Service Account

**Giải pháp:**
1. Kiểm tra lại ID
2. Share Sheet với Service Account email

### "Worksheet not found"
**Nguyên nhân:** Tên tab không đúng

**Giải pháp:**
1. Kiểm tra lại tên tab (case-sensitive)
2. Hoặc tạo tab mới với tên đó

### "Permission denied"
**Nguyên nhân:** Service Account không có quyền

**Giải pháp:**
1. Share Sheet với email Service Account
2. Chọn quyền **Editor** (không phải Viewer)

---

## 💡 Tips

### Tip 1: Dùng Sheet riêng cho mỗi môi trường

```
Production:
- Sheet ID: xxx
- Worksheet: Production

Testing:
- Sheet ID: xxx  
- Worksheet: Testing

Dev:
- Sheet ID: yyy
- Worksheet: Sheet1
```

### Tip 2: Multiple worksheets cho nhiều mục đích

Trong cùng 1 Sheet:
- **Worksheet "Cookies"**: Lưu cookies
- **Worksheet "Stats"**: Thống kê
- **Worksheet "Logs"**: Logs

Chỉ cần đổi Worksheet Name trong app!

### Tip 3: Template Sheet

Tạo 1 template sheet với header sẵn:
```
| ProfileID | LastUpdated | CookiesCount | URL | Status | FilePath | Cookies_JSON |
```

Copy template này khi cần sheet mới!

---

## 📚 Tài liệu tham khảo

- [Google Sheets API Documentation](https://developers.google.com/sheets/api)
- [gspread Documentation](https://docs.gspread.org/)

---

**Chúc bạn success! 🎉**
