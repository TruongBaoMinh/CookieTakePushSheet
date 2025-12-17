"""
📊 Google Sheets Sync Module
Đẩy cookies lên Google Sheets với profileID làm key
"""

import json
import os
from datetime import datetime

try:
    import gspread
    from google.oauth2.service_account import Credentials
    SHEETS_AVAILABLE = True
except ImportError:
    SHEETS_AVAILABLE = False


class SheetsSyncManager:
    def __init__(self, credentials_file=None, spreadsheet_name="Cookie Extractor Data", 
                 spreadsheet_id=None, worksheet_name=None):
        """
        Args:
            credentials_file: Đường dẫn đến file credentials JSON
            spreadsheet_name: Tên Google Spreadsheet (nếu không dùng ID)
            spreadsheet_id: ID của Spreadsheet (ưu tiên hơn name)
            worksheet_name: Tên worksheet/tab cụ thể (mặc định: Sheet1)
        """
        self.credentials_file = credentials_file or "google_credentials.json"
        self.spreadsheet_name = spreadsheet_name
        self.spreadsheet_id = spreadsheet_id
        self.worksheet_name = worksheet_name or "Sheet1"
        self.client = None
        self.spreadsheet = None
        self.worksheet = None
        
    def connect(self):
        """Kết nối tới Google Sheets"""
        if not SHEETS_AVAILABLE:
            raise ImportError("Chưa cài đặt gspread! Chạy: pip install gspread google-auth")
        
        if not os.path.exists(self.credentials_file):
            raise FileNotFoundError(
                f"Không tìm thấy file credentials: {self.credentials_file}\n"
                "Vui lòng tạo Service Account và download credentials JSON"
            )
        
        # Define the scope
        scope = [
            'https://spreadsheets.google.com/feeds',
            'https://www.googleapis.com/auth/drive'
        ]
        
        # Authorize the client
        credentials = Credentials.from_service_account_file(
            self.credentials_file,
            scopes=scope
        )
        
        self.client = gspread.authorize(credentials)
        
        # Mở spreadsheet theo ID hoặc Name
        if self.spreadsheet_id:
            # Ưu tiên dùng ID (chính xác hơn)
            try:
                self.spreadsheet = self.client.open_by_key(self.spreadsheet_id)
            except gspread.SpreadsheetNotFound:
                raise Exception(f"Không tìm thấy Spreadsheet với ID: {self.spreadsheet_id}")
        else:
            # Dùng tên (có thể tạo mới)
            try:
                self.spreadsheet = self.client.open(self.spreadsheet_name)
            except gspread.SpreadsheetNotFound:
                # Tạo mới nếu chưa có
                self.spreadsheet = self.client.create(self.spreadsheet_name)
        
        # Lấy worksheet theo tên cụ thể
        try:
            self.worksheet = self.spreadsheet.worksheet(self.worksheet_name)
        except gspread.WorksheetNotFound:
            # Tạo worksheet mới nếu chưa có
            self.worksheet = self.spreadsheet.add_worksheet(
                title=self.worksheet_name, 
                rows=1000, 
                cols=50
            )
        
        # Tạo header nếu chưa có
        self._ensure_headers()
        
        return True
    
    def _ensure_headers(self):
        """Đảm bảo sheet có header đúng với ProfileID ở cột đầu tiên"""
        try:
            headers = self.worksheet.row_values(1)
            
            # Kiểm tra nếu không có ProfileID ở cột A hoặc sheet rỗng
            if not headers or headers[0] != "ProfileID":
                # Lưu lại các cookie columns cũ (nếu có)
                old_cookie_columns = []
                if headers:
                    # Lọc bỏ các cột cố định cũ, giữ lại cookie names
                    fixed = ["ProfileID", "LastUpdated", "URL", "Status", "CookiesCount"]
                    old_cookie_columns = [h for h in headers if h and h not in fixed]
                
                # Tạo header mới với cấu trúc đúng
                new_headers = ["ProfileID", "LastUpdated", "URL", "Status", "CookiesCount"]
                new_headers.extend(old_cookie_columns)  # Thêm lại cookie columns cũ
                
                # Update header row
                header_range = f'A1:{self._get_column_letter(len(new_headers))}1'
                self.worksheet.update(header_range, [new_headers])
        except Exception as e:
            # Sheet rỗng hoặc lỗi, tạo header mới
            default_headers = ["ProfileID", "LastUpdated", "URL", "Status", "CookiesCount"]
            self.worksheet.update('A1:E1', [default_headers])
    
    def _get_column_letter(self, col_num):
        """Chuyển số cột thành chữ cái (1 -> A, 27 -> AA, etc.)"""
        string = ""
        while col_num > 0:
            col_num, remainder = divmod(col_num - 1, 26)
            string = chr(65 + remainder) + string
        return string
    
    def find_profile_row(self, profile_id):
        """
        Tìm row của profile trong sheet
        
        Returns:
            int: Row number (1-based), hoặc None nếu không tìm thấy
        """
        try:
            cell = self.worksheet.find(profile_id, in_column=1)
            return cell.row if cell else None
        except:
            return None
    
    def sync_cookies(self, profile_id, cookies_data, url, file_path):
        """
        Đẩy cookies lên Google Sheets - Mỗi cookie name là 1 cột
        
        Args:
            profile_id: ID của profile
            cookies_data: List các cookies
            url: URL đã lấy cookies
            file_path: Đường dẫn file JSON
        
        Returns:
            dict: {"success": bool, "row": int, "action": "update"/"insert"}
        """
        if not self.worksheet:
            raise Exception("Chưa kết nối tới Google Sheets! Gọi connect() trước.")
        
        # Lấy tất cả headers hiện có
        all_headers = self.worksheet.row_values(1)
        
        # Các cột cố định (LUÔN phải có)
        fixed_columns = ["ProfileID", "LastUpdated", "URL", "Status", "CookiesCount"]
        
        # Đảm bảo all_headers bắt đầu với fixed_columns
        if not all_headers or all_headers[:5] != fixed_columns:
            # Reset headers về đúng cấu trúc
            existing_cookie_cols = [h for h in all_headers if h not in fixed_columns] if all_headers else []
            all_headers = fixed_columns + existing_cookie_cols
        
        # Lấy danh sách cookie names từ data
        cookie_names = [cookie.get('name') for cookie in cookies_data if cookie.get('name')]
        
        # Tạo dict cookie_name -> value để dễ tra cứu
        cookie_dict = {cookie.get('name'): cookie.get('value', '') for cookie in cookies_data}
        
        # Cập nhật headers nếu có cookie name mới
        new_headers_needed = False
        for cookie_name in cookie_names:
            if cookie_name not in all_headers:
                all_headers.append(cookie_name)
                new_headers_needed = True
        
        # Update header row nếu cần hoặc nếu cấu trúc sai
        if new_headers_needed or self.worksheet.row_values(1)[:5] != fixed_columns:
            header_range = f'A1:{self._get_column_letter(len(all_headers))}1'
            self.worksheet.update(header_range, [all_headers])
        # Update header row nếu cần hoặc nếu cấu trúc sai
        if new_headers_needed or self.worksheet.row_values(1)[:5] != fixed_columns:
            header_range = f'A1:{self._get_column_letter(len(all_headers))}1'
            self.worksheet.update(header_range, [all_headers])
        
        # Chuẩn bị data cho row
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        cookies_count = len(cookies_data)
        status = "✅ Success" if cookies_count > 0 else "❌ Failed"
        
        # Tạo row data theo thứ tự headers
        row_data = []
        for header in all_headers:
            if header == "ProfileID":
                row_data.append(profile_id)
            elif header == "LastUpdated":
                row_data.append(timestamp)
            elif header == "URL":
                row_data.append(url)
            elif header == "Status":
                row_data.append(status)
            elif header == "CookiesCount":
                row_data.append(cookies_count)
            else:
                # Cookie columns - lấy value nếu có, không thì để trống
                row_data.append(cookie_dict.get(header, ''))
        
        # Tìm xem profile đã tồn tại chưa
        existing_row = self.find_profile_row(profile_id)
        
        if existing_row:
            # Update existing row
            update_range = f'A{existing_row}:{self._get_column_letter(len(row_data))}{existing_row}'
            self.worksheet.update(update_range, [row_data])
            return {"success": True, "row": existing_row, "action": "update"}
        else:
            # Insert new row
            self.worksheet.append_row(row_data)
            new_row = len(self.worksheet.get_all_values())
            return {"success": True, "row": new_row, "action": "insert"}
    
    def sync_cookies_detailed(self, profile_id, cookies_data, url, file_path):
        """
        Đẩy cookies lên Sheets với mỗi cookie là một cột riêng
        (Chế độ chi tiết - có thể tốn nhiều cột)
        
        Returns:
            dict: {"success": bool, "row": int, "action": str}
        """
        if not self.worksheet:
            raise Exception("Chưa kết nối tới Google Sheets!")
        
        # Tạo worksheet riêng cho profile này
        worksheet_name = f"Profile_{profile_id}"
        
        try:
            ws = self.spreadsheet.worksheet(worksheet_name)
        except gspread.WorksheetNotFound:
            # Tạo mới
            ws = self.spreadsheet.add_worksheet(title=worksheet_name, rows=100, cols=20)
            # Tạo headers
            headers = ["Name", "Value", "Domain", "Path", "Expiry", "Secure", "HttpOnly", "SameSite"]
            ws.update('A1:H1', [headers])
        
        # Clear old data (giữ header)
        ws.clear()
        headers = ["Name", "Value", "Domain", "Path", "Expiry", "Secure", "HttpOnly", "SameSite"]
        ws.update('A1:H1', [headers])
        
        # Thêm metadata
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        ws.update('A2', f"Last Updated: {timestamp}")
        ws.update('A3', f"URL: {url}")
        ws.update('A4', f"Total Cookies: {len(cookies_data)}")
        
        # Thêm cookies data
        start_row = 6
        for i, cookie in enumerate(cookies_data, start=start_row):
            row = [
                cookie.get('name', ''),
                cookie.get('value', ''),
                cookie.get('domain', ''),
                cookie.get('path', ''),
                str(cookie.get('expiry', '')),
                str(cookie.get('secure', '')),
                str(cookie.get('httpOnly', '')),
                cookie.get('sameSite', '')
            ]
            ws.update(f'A{i}:H{i}', [row])
        
        return {"success": True, "worksheet": worksheet_name, "cookies_count": len(cookies_data)}
    
    def get_profile_data(self, profile_id):
        """
        Lấy data của profile từ Sheets
        
        Returns:
            dict hoặc None
        """
        row_num = self.find_profile_row(profile_id)
        if row_num:
            row_data = self.worksheet.row_values(row_num)
            return {
                "profile_id": row_data[0],
                "last_updated": row_data[1] if len(row_data) > 1 else None,
                "cookies_count": row_data[2] if len(row_data) > 2 else 0,
                "url": row_data[3] if len(row_data) > 3 else None,
                "status": row_data[4] if len(row_data) > 4 else None,
                "file_path": row_data[5] if len(row_data) > 5 else None,
                "cookies_json": row_data[6] if len(row_data) > 6 else None
            }
        return None
    
    def get_all_profiles(self):
        """Lấy danh sách tất cả profiles trong Sheets"""
        all_records = self.worksheet.get_all_records()
        return all_records
    
    def delete_profile(self, profile_id):
        """Xóa profile khỏi Sheets"""
        row_num = self.find_profile_row(profile_id)
        if row_num and row_num > 1:  # Không xóa header
            self.worksheet.delete_rows(row_num)
            return True
        return False


def test_sheets_connection(credentials_file):
    """Test kết nối tới Google Sheets"""
    try:
        manager = SheetsSyncManager(credentials_file=credentials_file)
        manager.connect()
        print("✅ Kết nối Google Sheets thành công!")
        print(f"📊 Spreadsheet: {manager.spreadsheet.title}")
        print(f"🔗 URL: {manager.spreadsheet.url}")
        return True
    except Exception as e:
        print(f"❌ Lỗi kết nối: {e}")
        return False
