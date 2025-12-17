"""
🔍 Script kiểm tra dependencies và hệ thống
"""

import sys
import os

def check_python_version():
    """Kiểm tra Python version"""
    version = sys.version_info
    print(f"✅ Python version: {version.major}.{version.minor}.{version.micro}")
    if version.major < 3 or (version.major == 3 and version.minor < 7):
        print("⚠️ Cảnh báo: Nên dùng Python 3.7 trở lên")
        return False
    return True

def check_tkinter():
    """Kiểm tra Tkinter"""
    try:
        import tkinter as tk
        root = tk.Tk()
        root.withdraw()
        root.destroy()
        print("✅ Tkinter: Đã cài đặt")
        return True
    except ImportError:
        print("❌ Tkinter: CHƯA cài đặt!")
        print("\n💡 Cách khắc phục:")
        print("   - Windows: Cài lại Python và tick chọn 'tcl/tk and IDLE'")
        print("   - Hoặc download Python từ python.org (đã bao gồm Tkinter)")
        return False
    except Exception as e:
        print(f"⚠️ Tkinter: Lỗi - {e}")
        return False

def check_selenium():
    """Kiểm tra Selenium"""
    try:
        import selenium
        print(f"✅ Selenium: v{selenium.__version__}")
        return True
    except ImportError:
        print("❌ Selenium: CHƯA cài đặt!")
        print("   Chạy: pip install selenium")
        return False

def check_webdriver_manager():
    """Kiểm tra webdriver-manager"""
    try:
        import webdriver_manager
        print("✅ webdriver-manager: Đã cài đặt")
        return True
    except ImportError:
        print("❌ webdriver-manager: CHƯA cài đặt!")
        print("   Chạy: pip install webdriver-manager")
        return False

def check_chrome():
    """Kiểm tra Chrome browser"""
    import subprocess
    try:
        # Kiểm tra Chrome có tồn tại không
        chrome_paths = [
            r"C:\Program Files\Google\Chrome\Application\chrome.exe",
            r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
            os.path.join(os.getenv('LOCALAPPDATA'), 'Google', 'Chrome', 'Application', 'chrome.exe')
        ]
        
        for path in chrome_paths:
            if os.path.exists(path):
                print(f"✅ Chrome: Đã cài đặt ({path})")
                return True
        
        print("⚠️ Chrome: Không tìm thấy")
        print("   Tải Chrome tại: https://www.google.com/chrome/")
        return False
    except Exception as e:
        print(f"⚠️ Chrome: Không thể kiểm tra - {e}")
        return False

def main():
    print("="*60)
    print("  🔍 KIỂM TRA HỆ THỐNG - COOKIE EXTRACTOR")
    print("="*60)
    print()
    
    checks = [
        ("Python Version", check_python_version),
        ("Tkinter (GUI)", check_tkinter),
        ("Selenium", check_selenium),
        ("Webdriver Manager", check_webdriver_manager),
        ("Chrome Browser", check_chrome),
    ]
    
    results = []
    for name, check_func in checks:
        print(f"\n🔍 Đang kiểm tra {name}...")
        results.append(check_func())
    
    print("\n" + "="*60)
    print("  📊 KẾT QUẢ TỔNG HỢP")
    print("="*60)
    
    passed = sum(results)
    total = len(results)
    
    if passed == total:
        print(f"✅ Hoàn hảo! Tất cả {total}/{total} kiểm tra đều PASS!")
        print("\n🚀 Bạn có thể chạy ứng dụng:")
        print("   python src/app_gui.py")
    else:
        print(f"⚠️ Đã pass {passed}/{total} kiểm tra")
        print("\n💡 Vui lòng khắc phục các lỗi ở trên trước khi chạy app!")
    
    print("="*60)

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"\n❌ Lỗi: {e}")
        import traceback
        traceback.print_exc()
    finally:
        input("\nNhấn Enter để thoát...")
