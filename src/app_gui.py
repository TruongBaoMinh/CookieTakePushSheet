"""
🍪 Cookie Extractor - Desktop App
Ứng dụng desktop để quản lý và lấy cookies từ nhiều Chrome profiles
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog, scrolledtext
import threading
import os
import json
import shutil
from datetime import datetime
from config import PROFILES_DIR, COOKIES_PATH
from cookie_extractor import CookieExtractor


class CookieExtractorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("🍪 Cookie Extractor - Desktop App")
        self.root.geometry("1000x700")
        self.root.minsize(900, 600)
        
        # Variables
        self.profiles = []
        self.extractor = None
        self.is_extracting = False
        
        # Default settings
        self.url_var = tk.StringVar(value="https://www.google.com")
        self.wait_time_var = tk.IntVar(value=10)  # Tăng lên 10s để đủ thời gian restore session
        self.manual_login_mode = tk.BooleanVar(value=False)  # Đợi user login xong
        
        # Google Sheets settings
        self.sheets_enabled = tk.BooleanVar(value=False)
        self.credentials_path = tk.StringVar(value="google_credentials.json")
        self.spreadsheet_id = tk.StringVar(value="")
        self.worksheet_name = tk.StringVar(value="Sheet1")
        
        # Setup UI
        self.setup_ui()
        
        # Load profiles
        self.refresh_profiles()
        
        # Auto-scan profiles directory
        self.start_profile_watcher()
    
    def setup_ui(self):
        """Tạo giao diện"""
        
        # ===== HEADER =====
        header_frame = tk.Frame(self.root, bg="#2C3E50", height=80)
        header_frame.pack(fill=tk.X)
        header_frame.pack_propagate(False)
        
        title_label = tk.Label(
            header_frame,
            text="🍪 Cookie Extractor Pro",
            font=("Segoe UI", 24, "bold"),
            bg="#2C3E50",
            fg="white"
        )
        title_label.pack(pady=20)
        
        # ===== MAIN CONTAINER =====
        main_container = tk.PanedWindow(self.root, orient=tk.HORIZONTAL, sashrelief=tk.RAISED)
        main_container.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # LEFT PANEL - Profiles List
        left_panel = tk.Frame(main_container, width=300)
        main_container.add(left_panel)
        
        # Profile List Header
        list_header = tk.Frame(left_panel, bg="#34495E", height=40)
        list_header.pack(fill=tk.X)
        list_header.pack_propagate(False)
        
        tk.Label(
            list_header,
            text="📋 DANH SÁCH PROFILES",
            font=("Segoe UI", 11, "bold"),
            bg="#34495E",
            fg="white"
        ).pack(pady=10)
        
        # Profile Listbox với Scrollbar
        list_frame = tk.Frame(left_panel)
        list_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        
        scrollbar = tk.Scrollbar(list_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.profile_listbox = tk.Listbox(
            list_frame,
            font=("Consolas", 10),
            selectmode=tk.MULTIPLE,
            yscrollcommand=scrollbar.set,
            bg="#ECF0F1",
            selectbackground="#3498DB",
            selectforeground="white"
        )
        self.profile_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.profile_listbox.yview)
        
        # Profile Actions
        action_frame = tk.Frame(left_panel)
        action_frame.pack(fill=tk.X, pady=5)
        
        btn_style = {"font": ("Segoe UI", 9), "width": 12}
        
        tk.Button(
            action_frame,
            text="➕ Thêm Profile",
            command=self.add_profile,
            bg="#27AE60",
            fg="white",
            **btn_style
        ).pack(side=tk.LEFT, padx=2)
        
        tk.Button(
            action_frame,
            text="🔄 Refresh",
            command=self.refresh_profiles,
            bg="#3498DB",
            fg="white",
            **btn_style
        ).pack(side=tk.LEFT, padx=2)
        
        tk.Button(
            action_frame,
            text="🗑️ Xóa",
            command=self.delete_profile,
            bg="#E74C3C",
            fg="white",
            **btn_style
        ).pack(side=tk.LEFT, padx=2)
        
        # RIGHT PANEL - Controls & Logs
        right_panel = tk.Frame(main_container)
        main_container.add(right_panel)
        
        # Settings Frame
        settings_frame = tk.LabelFrame(
            right_panel,
            text="⚙️ CÀI ĐẶT",
            font=("Segoe UI", 10, "bold"),
            bg="#ECF0F1",
            padx=10,
            pady=10
        )
        settings_frame.pack(fill=tk.X, padx=5, pady=5)
        
        # URL Setting
        tk.Label(settings_frame, text="🌐 URL:", bg="#ECF0F1", font=("Segoe UI", 9)).grid(row=0, column=0, sticky=tk.W, pady=5)
        url_entry = tk.Entry(settings_frame, textvariable=self.url_var, font=("Segoe UI", 9), width=40)
        url_entry.grid(row=0, column=1, pady=5, padx=5)
        
        # Wait Time Setting
        tk.Label(settings_frame, text="⏱️ Thời gian đợi (s):", bg="#ECF0F1", font=("Segoe UI", 9)).grid(row=1, column=0, sticky=tk.W, pady=5)
        wait_spinbox = tk.Spinbox(settings_frame, from_=5, to=120, textvariable=self.wait_time_var, font=("Segoe UI", 9), width=10)
        wait_spinbox.grid(row=1, column=1, sticky=tk.W, pady=5, padx=5)
        
        # Manual Login Mode
        manual_check = tk.Checkbutton(
            settings_frame,
            text="🔐 Đợi login thủ công (Browser sẽ dừng để bạn login trước khi lấy cookie)",
            variable=self.manual_login_mode,
            bg="#ECF0F1",
            font=("Segoe UI", 9),
            fg="#E67E22"
        )
        manual_check.grid(row=2, column=0, columnspan=2, sticky=tk.W, pady=5)
        
        # Google Sheets Setting
        sheets_check = tk.Checkbutton(
            settings_frame,
            text="📊 Đồng bộ Google Sheets",
            variable=self.sheets_enabled,
            bg="#ECF0F1",
            font=("Segoe UI", 9, "bold"),
            fg="#27AE60"
        )
        sheets_check.grid(row=3, column=0, columnspan=2, sticky=tk.W, pady=10)
        
        # Credentials file
        tk.Label(settings_frame, text="🔑 Credentials:", bg="#ECF0F1", font=("Segoe UI", 9)).grid(row=4, column=0, sticky=tk.W, pady=5)
        cred_frame = tk.Frame(settings_frame, bg="#ECF0F1")
        cred_frame.grid(row=4, column=1, sticky=tk.W, pady=5, padx=5)
        
        tk.Entry(cred_frame, textvariable=self.credentials_path, font=("Segoe UI", 8), width=20, state='readonly').pack(side=tk.LEFT)
        tk.Button(
            cred_frame,
            text="...",
            command=self.browse_credentials,
            font=("Segoe UI", 8),
            width=3
        ).pack(side=tk.LEFT, padx=2)
        
        # Spreadsheet ID
        tk.Label(settings_frame, text="📄 Spreadsheet ID:", bg="#ECF0F1", font=("Segoe UI", 9)).grid(row=5, column=0, sticky=tk.W, pady=5)
        tk.Entry(settings_frame, textvariable=self.spreadsheet_id, font=("Segoe UI", 8), width=35).grid(row=5, column=1, sticky=tk.W, pady=5, padx=5)
        
        # Worksheet Name
        tk.Label(settings_frame, text="📝 Worksheet:", bg="#ECF0F1", font=("Segoe UI", 9)).grid(row=6, column=0, sticky=tk.W, pady=5)
        worksheet_frame = tk.Frame(settings_frame, bg="#ECF0F1")
        worksheet_frame.grid(row=6, column=1, sticky=tk.W, pady=5, padx=5)
        
        tk.Entry(worksheet_frame, textvariable=self.worksheet_name, font=("Segoe UI", 9), width=20).pack(side=tk.LEFT)
        tk.Button(
            worksheet_frame,
            text="Test",
            command=self.test_sheets_connection,
            font=("Segoe UI", 8),
            bg="#3498DB",
            fg="white",
            width=5
        ).pack(side=tk.LEFT, padx=5)
        
        # Extract Buttons Frame
        extract_frame = tk.Frame(right_panel, bg="#ECF0F1", padx=10, pady=10)
        extract_frame.pack(fill=tk.X, padx=5, pady=5)
        
        tk.Button(
            extract_frame,
            text="🚀 Lấy Cookie (Profiles đã chọn)",
            command=self.extract_selected,
            bg="#2980B9",
            fg="white",
            font=("Segoe UI", 10, "bold"),
            height=2
        ).pack(fill=tk.X, pady=2)
        
        tk.Button(
            extract_frame,
            text="🔥 Lấy Cookie (TẤT CẢ Profiles)",
            command=self.extract_all,
            bg="#E67E22",
            fg="white",
            font=("Segoe UI", 10, "bold"),
            height=2
        ).pack(fill=tk.X, pady=2)
        
        tk.Button(
            extract_frame,
            text="📁 Mở thư mục Cookies",
            command=self.open_cookies_folder,
            bg="#16A085",
            fg="white",
            font=("Segoe UI", 9)
        ).pack(fill=tk.X, pady=2)
        
        # Progress Frame
        progress_frame = tk.LabelFrame(
            right_panel,
            text="📊 TIẾN TRÌNH",
            font=("Segoe UI", 10, "bold"),
            bg="#ECF0F1",
            padx=10,
            pady=10
        )
        progress_frame.pack(fill=tk.X, padx=5, pady=5)
        
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(
            progress_frame,
            variable=self.progress_var,
            maximum=100,
            mode='determinate',
            length=400
        )
        self.progress_bar.pack(fill=tk.X, pady=5)
        
        self.progress_label = tk.Label(
            progress_frame,
            text="Sẵn sàng...",
            font=("Segoe UI", 9),
            bg="#ECF0F1"
        )
        self.progress_label.pack()
        
        # Log Frame
        log_frame = tk.LabelFrame(
            right_panel,
            text="📝 LOGS",
            font=("Segoe UI", 10, "bold"),
            bg="#ECF0F1",
            padx=10,
            pady=10
        )
        log_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        self.log_text = scrolledtext.ScrolledText(
            log_frame,
            font=("Consolas", 9),
            bg="#1E1E1E",
            fg="#00FF00",
            height=15,
            wrap=tk.WORD
        )
        self.log_text.pack(fill=tk.BOTH, expand=True)
        
        # Status Bar
        self.status_bar = tk.Label(
            self.root,
            text="✅ Sẵn sàng",
            font=("Segoe UI", 9),
            bg="#34495E",
            fg="white",
            anchor=tk.W,
            padx=10
        )
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X)
    
    def log(self, message, level="info"):
        """Thêm log message"""
        self.log_text.insert(tk.END, message + "\n")
        self.log_text.see(tk.END)
        
        # Color coding
        if "✅" in message or "thành công" in message.lower():
            # Màu xanh lá cho success
            pass
        elif "❌" in message or "lỗi" in message.lower():
            # Màu đỏ cho error
            pass
    
    def update_progress(self, percent):
        """Cập nhật progress bar"""
        self.progress_var.set(percent)
        self.progress_label.config(text=f"{int(percent)}%")
        self.root.update_idletasks()
    
    def update_status(self, message):
        """Cập nhật status bar"""
        self.status_bar.config(text=message)
    
    def refresh_profiles(self):
        """Làm mới danh sách profiles"""
        self.profiles = []
        self.profile_listbox.delete(0, tk.END)
        
        if os.path.exists(PROFILES_DIR):
            for item in os.listdir(PROFILES_DIR):
                path = os.path.join(PROFILES_DIR, item)
                if os.path.isdir(path):
                    self.profiles.append(item)
                    self.profile_listbox.insert(tk.END, f"📁 {item}")
        
        count = len(self.profiles)
        self.update_status(f"✅ Tìm thấy {count} profile(s)")
        self.log(f"🔄 Đã load {count} profile(s)")
    
    def add_profile(self):
        """Thêm profile mới"""
        dialog = tk.Toplevel(self.root)
        dialog.title("➕ Thêm Profile Mới")
        dialog.geometry("500x200")
        dialog.resizable(False, False)
        
        tk.Label(
            dialog,
            text="Chọn cách thêm profile:",
            font=("Segoe UI", 11, "bold")
        ).pack(pady=15)
        
        def copy_from_chrome():
            """Copy từ Chrome User Data"""
            chrome_data = os.path.join(os.getenv('LOCALAPPDATA'), 'Google', 'Chrome', 'User Data')
            source = filedialog.askdirectory(
                title="Chọn Chrome Profile",
                initialdir=chrome_data
            )
            
            if source:
                profile_name = os.path.basename(source)
                destination = os.path.join(PROFILES_DIR, profile_name)
                
                try:
                    if os.path.exists(destination):
                        messagebox.showerror("Lỗi", f"Profile '{profile_name}' đã tồn tại!")
                        return
                    
                    self.log(f"📋 Đang copy profile '{profile_name}'...")
                    shutil.copytree(source, destination)
                    self.log(f"✅ Đã thêm profile '{profile_name}'")
                    
                    dialog.destroy()
                    self.refresh_profiles()
                    
                    # TỰ ĐỘNG QUÉT COOKIE SAU KHI THÊM PROFILE
                    if messagebox.askyesno("Quét Cookie?", f"Bạn có muốn lấy cookie từ profile '{profile_name}' ngay không?"):
                        self.auto_extract_new_profile(profile_name)
                    
                except Exception as e:
                    messagebox.showerror("Lỗi", f"Không thể copy profile:\n{str(e)}")
        
        def create_new():
            """Tạo profile mới (empty)"""
            name = tk.simpledialog.askstring("Tên Profile", "Nhập tên profile mới:")
            if name:
                destination = os.path.join(PROFILES_DIR, name)
                try:
                    os.makedirs(destination, exist_ok=True)
                    self.log(f"✅ Đã tạo profile mới '{name}'")
                    dialog.destroy()
                    self.refresh_profiles()
                except Exception as e:
                    messagebox.showerror("Lỗi", f"Không thể tạo profile:\n{str(e)}")
        
        tk.Button(
            dialog,
            text="📋 Copy từ Chrome User Data",
            command=copy_from_chrome,
            bg="#3498DB",
            fg="white",
            font=("Segoe UI", 10),
            width=30,
            height=2
        ).pack(pady=5)
        
        tk.Button(
            dialog,
            text="➕ Tạo Profile mới (rỗng)",
            command=create_new,
            bg="#27AE60",
            fg="white",
            font=("Segoe UI", 10),
            width=30,
            height=2
        ).pack(pady=5)
    
    def delete_profile(self):
        """Xóa profile đã chọn"""
        selected = self.profile_listbox.curselection()
        if not selected:
            messagebox.showwarning("Cảnh báo", "Vui lòng chọn profile để xóa!")
            return
        
        profiles_to_delete = [self.profiles[i] for i in selected]
        
        if messagebox.askyesno("Xác nhận", f"Bạn có chắc muốn xóa {len(profiles_to_delete)} profile(s)?"):
            for profile in profiles_to_delete:
                try:
                    path = os.path.join(PROFILES_DIR, profile)
                    shutil.rmtree(path)
                    self.log(f"🗑️ Đã xóa profile '{profile}'")
                except Exception as e:
                    self.log(f"❌ Lỗi xóa '{profile}': {str(e)}", "error")
            
            self.refresh_profiles()
    
    def auto_extract_new_profile(self, profile_name):
        """Tự động quét cookie sau khi thêm profile mới"""
        def run_extraction():
            url = self.url_var.get()
            wait_time = self.wait_time_var.get()
            sheets_sync = self.sheets_enabled.get()
            credentials = self.credentials_path.get()
            manual_mode = self.manual_login_mode.get()
            
            extractor = CookieExtractor(
                progress_callback=self.update_progress,
                log_callback=self.log,
                sheets_sync=sheets_sync,
                credentials_file=credentials
            )
            
            self.log(f"\n🚀 TỰ ĐỘNG QUÉT COOKIE CHO PROFILE MỚI: {profile_name}")
            result = extractor.extract_cookies(profile_name, url, wait_time, manual_login=manual_mode)
            
            if result.get("success"):
                messagebox.showinfo("Thành công", f"✅ Đã lấy {result['cookies_count']} cookies từ '{profile_name}'!")
            else:
                messagebox.showwarning("Cảnh báo", f"⚠️ Không thể lấy cookies:\n{result.get('error', 'Unknown')}")
            
            self.is_extracting = False
            self.update_status("✅ Hoàn thành")
        
        if not self.is_extracting:
            self.is_extracting = True
            thread = threading.Thread(target=run_extraction, daemon=True)
            thread.start()
    
    def extract_selected(self):
        """Lấy cookie từ profiles đã chọn"""
        selected = self.profile_listbox.curselection()
        if not selected:
            messagebox.showwarning("Cảnh báo", "Vui lòng chọn ít nhất 1 profile!")
            return
        
        selected_profiles = [self.profiles[i] for i in selected]
        self.run_extraction(selected_profiles)
    
    def extract_all(self):
        """Lấy cookie từ tất cả profiles"""
        if not self.profiles:
            messagebox.showwarning("Cảnh báo", "Không có profile nào!")
            return
        
        if messagebox.askyesno("Xác nhận", f"Bạn có chắc muốn lấy cookies từ TẤT CẢ {len(self.profiles)} profile(s)?"):
            self.run_extraction(self.profiles)
    
    def run_extraction(self, profile_list):
        """Chạy extraction trong thread riêng"""
        if self.is_extracting:
            messagebox.showwarning("Cảnh báo", "Đang trong quá trình lấy cookies!")
            return
        
        url = self.url_var.get()
        wait_time = self.wait_time_var.get()
        sheets_sync = self.sheets_enabled.get()
        credentials = self.credentials_path.get()
        sheet_id = self.spreadsheet_id.get() or None
        worksheet = self.worksheet_name.get() or "Sheet1"
        manual_mode = self.manual_login_mode.get()
        
        def extraction_thread():
            self.is_extracting = True
            try:
                extractor = CookieExtractor(
                    progress_callback=self.update_progress,
                    log_callback=self.log,
                    sheets_sync=sheets_sync,
                    credentials_file=credentials,
                    spreadsheet_id=sheet_id,
                    worksheet_name=worksheet
                )
                
                results = extractor.extract_multiple_profiles(profile_list, url, wait_time, manual_login=manual_mode)
                
                success_count = sum(1 for r in results if r.get("success"))
                
                messagebox.showinfo(
                    "Hoàn thành",
                    f"✅ Đã xử lý xong!\n\nThành công: {success_count}/{len(results)} profile(s)"
                )
            except Exception as e:
                messagebox.showerror("Lỗi", f"Có lỗi xảy ra: {str(e)}")
            finally:
                self.is_extracting = False
                self.update_status("✅ Hoàn thành")
                self.update_progress(0)
        
        thread = threading.Thread(target=extraction_thread, daemon=True)
        thread.start()
    
    def open_cookies_folder(self):
        """Mở thư mục chứa cookies"""
        if os.path.exists(COOKIES_PATH):
            os.startfile(COOKIES_PATH)
        else:
            messagebox.showwarning("Cảnh báo", "Thư mục cookies chưa tồn tại!")
    
    def browse_credentials(self):
        """Chọn file credentials"""
        filename = filedialog.askopenfilename(
            title="Chọn file Google Credentials",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        if filename:
            self.credentials_path.set(filename)
            self.log(f"📁 Đã chọn credentials: {os.path.basename(filename)}")
    
    def test_sheets_connection(self):
        """Test kết nối Google Sheets"""
        credentials = self.credentials_path.get()
        
        if not os.path.exists(credentials):
            messagebox.showerror("Lỗi", f"Không tìm thấy file credentials:\n{credentials}")
            return
        
        self.log("🔄 Đang test kết nối Google Sheets...")
        
        def test_task():
            try:
                from sheets_sync import test_sheets_connection
                success = test_sheets_connection(credentials)
                
                if success:
                    self.root.after(0, lambda: messagebox.showinfo(
                        "Thành công",
                        "✅ Kết nối Google Sheets thành công!\n\nBạn có thể bật 'Đồng bộ Google Sheets' để tự động đẩy cookies lên Sheets."
                    ))
                else:
                    self.root.after(0, lambda: messagebox.showerror(
                        "Thất bại",
                        "❌ Không thể kết nối Google Sheets!\n\nKiểm tra:\n1. File credentials đúng format?\n2. Đã enable APIs?\n3. Service Account có quyền?"
                    ))
            except Exception as e:
                self.root.after(0, lambda: messagebox.showerror(
                    "Lỗi",
                    f"❌ Lỗi: {str(e)}\n\nCài đặt dependencies:\npip install gspread google-auth"
                ))
        
        thread = threading.Thread(target=test_task, daemon=True)
        thread.start()
    
    def start_profile_watcher(self):
        """Theo dõi thư mục profiles và tự động refresh"""
        def watch():
            last_profiles = set(self.profiles)
            while True:
                time.sleep(5)  # Kiểm tra mỗi 5 giây
                current_profiles = set(self.get_current_profiles())
                
                if current_profiles != last_profiles:
                    # Có thay đổi
                    new_profiles = current_profiles - last_profiles
                    if new_profiles:
                        self.log(f"🔔 Phát hiện profile mới: {', '.join(new_profiles)}")
                        self.root.after(0, self.refresh_profiles)
                    
                    last_profiles = current_profiles
        
        import time
        watcher_thread = threading.Thread(target=watch, daemon=True)
        watcher_thread.start()
    
    def get_current_profiles(self):
        """Lấy danh sách profiles hiện tại"""
        if not os.path.exists(PROFILES_DIR):
            return []
        return [
            p for p in os.listdir(PROFILES_DIR)
            if os.path.isdir(os.path.join(PROFILES_DIR, p))
        ]


def main():
    root = tk.Tk()
    app = CookieExtractorApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
