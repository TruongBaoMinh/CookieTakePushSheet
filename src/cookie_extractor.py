"""
🍪 Cookie Extractor - Core Logic
Module chứa logic lấy cookies, tách biệt khỏi GUI
"""

import json
import os
import time
from datetime import datetime
from driver_factory import create_driver
from config import PROFILES_DIR, COOKIES_PATH

# Google Sheets integration (optional)
try:
    from sheets_sync import SheetsSyncManager
    SHEETS_AVAILABLE = True
except ImportError:
    SHEETS_AVAILABLE = False


class CookieExtractor:
    def __init__(self, progress_callback=None, log_callback=None, sheets_sync=False, 
                 credentials_file=None, spreadsheet_id=None, worksheet_name=None):
        """
        Args:
            progress_callback: Hàm callback để cập nhật progress (percent)
            log_callback: Hàm callback để log messages
            sheets_sync: Bật/tắt đồng bộ với Google Sheets
            credentials_file: Đường dẫn file credentials Google Sheets
            spreadsheet_id: ID của Google Spreadsheet (optional)
            worksheet_name: Tên worksheet/tab (optional)
        """
        self.progress_callback = progress_callback
        self.log_callback = log_callback
        self.sheets_sync = sheets_sync
        self.sheets_manager = None
        
        os.makedirs(COOKIES_PATH, exist_ok=True)
        
        # Khởi tạo Sheets Manager nếu bật
        if self.sheets_sync and SHEETS_AVAILABLE:
            try:
                self.sheets_manager = SheetsSyncManager(
                    credentials_file=credentials_file,
                    spreadsheet_id=spreadsheet_id,
                    worksheet_name=worksheet_name
                )
                self.sheets_manager.connect()
                self.log("✅ Đã kết nối Google Sheets!", "success")
                self.log(f"📊 Sheet: {self.sheets_manager.spreadsheet.title}", "info")
                self.log(f"📝 Worksheet: {self.sheets_manager.worksheet.title}", "info")
            except Exception as e:
                self.log(f"⚠️ Không thể kết nối Google Sheets: {e}", "warning")
                self.sheets_sync = False
    
    def log(self, message, level="info"):
        """Log message"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        formatted_msg = f"[{timestamp}] {message}"
        print(formatted_msg)
        
        if self.log_callback:
            self.log_callback(formatted_msg, level)
    
    def update_progress(self, percent):
        """Update progress"""
        if self.progress_callback:
            self.progress_callback(percent)
    
    def get_all_profiles(self):
        """Lấy danh sách tất cả profiles"""
        if not os.path.exists(PROFILES_DIR):
            os.makedirs(PROFILES_DIR, exist_ok=True)
            return []
        
        return sorted([
            p for p in os.listdir(PROFILES_DIR)
            if os.path.isdir(os.path.join(PROFILES_DIR, p))
        ])
    
    def extract_cookies(self, profile_name, url="https://www.google.com", wait_time=20, manual_login=False):
        """
        Lấy cookies từ một profile
        
        Args:
            profile_name: Tên profile
            url: URL cần truy cập
            wait_time: Thời gian đợi (giây)
            manual_login: Nếu True, đợi user login thủ công trước khi lấy cookie
        
        Returns:
            dict: {"success": bool, "cookies_count": int, "file_path": str, "error": str}
        """
        self.log(f"🔄 Bắt đầu xử lý profile: {profile_name}", "info")
        self.log(f"🌐 URL: {url}", "info")
        self.update_progress(10)
        
        profile_path = os.path.join(PROFILES_DIR, profile_name)
        
        if not os.path.exists(profile_path):
            error_msg = f"❌ Profile không tồn tại: {profile_name}"
            self.log(error_msg, "error")
            return {"success": False, "error": error_msg}
        
        # Tạo tên file với timestamp
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        cookie_file = os.path.join(COOKIES_PATH, f"cookies_{profile_name}_{timestamp}.json")
        
        driver = None
        
        try:
            self.log("⏳ Đang khởi động Chrome...", "info")
            self.update_progress(20)
            
            driver = create_driver(profile_path)
            
            self.log(f"🌐 Đang truy cập {url}...", "info")
            self.update_progress(30)
            
            driver.get(url)
            
            # Chế độ Manual Login
            if manual_login:
                self.log("🔐 CHẾ ĐỘ LOGIN THỦ CÔNG", "warning")
                self.log("👉 Hãy login vào tài khoản của bạn trong browser", "info")
                self.log("👉 Sau khi login xong, ĐÓNG popup này để tiếp tục", "info")
                self.update_progress(40)
                
                # Hiện popup để đợi user login
                try:
                    import tkinter as tk
                    from tkinter import messagebox
                    root = tk.Tk()
                    root.withdraw()
                    root.attributes('-topmost', True)
                    messagebox.showinfo(
                        "Đợi Login Thủ Công",
                        f"🔐 Profile: {profile_name}\n\n"
                        "👉 Vui lòng login vào tài khoản trong browser\n"
                        "👉 Sau khi login XONG, nhấn OK để lấy cookies",
                        parent=root
                    )
                    root.destroy()
                except:
                    input("⏸️ Nhấn Enter sau khi login xong...")
                
                self.log("✅ Bắt đầu lấy cookies...", "success")
                self.update_progress(50)
            else:
                # Chế độ tự động - đợi session restore
                self.log("⏳ Đang load trang và restore session...", "info")
                time.sleep(5)  # Đợi lâu hơn để session restore
                self.update_progress(35)
                
                # Kiểm tra xem đã có session token chưa
                initial_cookies = driver.get_cookies()
                has_session = any('session' in c.get('name', '').lower() or 'auth' in c.get('name', '').lower() 
                                for c in initial_cookies)
                
                if not has_session:
                    self.log("⚠️ Chưa phát hiện session token, đang refresh để restore...", "warning")
                    driver.refresh()
                    time.sleep(5)  # Đợi sau refresh
                    self.update_progress(40)
                    
                    # Kiểm tra lại
                    cookies_after_refresh = driver.get_cookies()
                    has_session = any('session' in c.get('name', '').lower() or 'auth' in c.get('name', '').lower() 
                                    for c in cookies_after_refresh)
                    
                    if has_session:
                        self.log("✅ Đã restore session thành công!", "success")
                    else:
                        self.log("⚠️ Profile có thể chưa login. Bật 'Đợi login thủ công' để login lần đầu", "warning")
                else:
                    self.log("✅ Phát hiện session token, profile đã login", "success")
                
                self.update_progress(45)
            
            # Đợi thêm để load hết data (JavaScript, AJAX, cookies)
            self.log(f"⏳ Đợi {wait_time}s để load hết cookies và data...", "info")
            
            # Đợi và cập nhật progress
            for i in range(wait_time):
                time.sleep(1)
                progress = 45 + (i / wait_time) * 25  # 45% -> 70%
                self.update_progress(progress)
            
            self.log("🍪 Đang lấy cookies...", "info")
            self.update_progress(75)
            
            cookies = driver.get_cookies()
            
            if cookies:
                # Lưu cookies
                with open(cookie_file, "w", encoding="utf-8") as f:
                    json.dump(cookies, f, indent=4, ensure_ascii=False)
                
                self.update_progress(90)
                self.log(f"✅ Đã lưu {len(cookies)} cookies", "success")
                self.log(f"📁 File: {os.path.basename(cookie_file)}", "info")
                
                # Đồng bộ lên Google Sheets nếu bật
                if self.sheets_sync and self.sheets_manager:
                    try:
                        self.log("📊 Đang đồng bộ lên Google Sheets...", "info")
                        result = self.sheets_manager.sync_cookies(
                            profile_id=profile_name,
                            cookies_data=cookies,
                            url=url,
                            file_path=cookie_file
                        )
                        action = "Cập nhật" if result["action"] == "update" else "Thêm mới"
                        self.log(f"✅ {action} row {result['row']} trên Sheets", "success")
                        
                        # Tạo worksheet chi tiết (optional)
                        # self.sheets_manager.sync_cookies_detailed(profile_name, cookies, url, cookie_file)
                    except Exception as e:
                        self.log(f"⚠️ Lỗi sync Sheets: {e}", "warning")
                
                self.update_progress(100)
                
                return {
                    "success": True,
                    "cookies_count": len(cookies),
                    "file_path": cookie_file,
                    "cookies": cookies[:5]  # Preview 5 cookies đầu
                }
            else:
                error_msg = "⚠️ Không tìm thấy cookies!"
                self.log(error_msg, "warning")
                self.update_progress(100)
                return {"success": False, "error": error_msg}
        
        except Exception as e:
            error_msg = f"❌ LỖI: {str(e)}"
            self.log(error_msg, "error")
            self.update_progress(100)
            return {"success": False, "error": str(e)}
        
        finally:
            if driver:
                self.log("🔒 Đang đóng browser...", "info")
                try:
                    driver.quit()
                except:
                    pass
    
    def extract_multiple_profiles(self, profile_names, url="https://www.google.com", wait_time=20, manual_login=False):
        """
        Lấy cookies từ nhiều profiles
        
        Args:
            manual_login: Nếu True, đợi user login thủ công cho mỗi profile
        
        Returns:
            list: Danh sách kết quả cho mỗi profile
        """
        results = []
        total = len(profile_names)
        
        self.log(f"🚀 Bắt đầu xử lý {total} profiles", "info")
        
        for i, profile_name in enumerate(profile_names, 1):
            self.log(f"\n📌 [{i}/{total}] {profile_name}", "info")
            
            result = self.extract_cookies(profile_name, url, wait_time, manual_login=manual_login)
            result["profile_name"] = profile_name
            results.append(result)
            
            # Đợi giữa các profile
            if i < total:
                self.log("⏸️ Đợi 3s trước profile tiếp theo...", "info")
                time.sleep(3)
        
        # Tổng kết
        success_count = sum(1 for r in results if r.get("success"))
        self.log(f"\n📊 Hoàn thành: {success_count}/{total} thành công", "success")
        
        return results
