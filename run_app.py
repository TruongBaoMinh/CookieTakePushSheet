"""
🚀 Launcher - Cookie Extractor Desktop App
Double-click file này để chạy ứng dụng
"""

import sys
import os

# Add src to path
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(current_dir, 'src'))

try:
    import app_gui
    app_gui.main()
except ImportError as e:
    print(f"❌ Lỗi import: {e}")
    print("\n💡 Đảm bảo bạn đã cài đặt dependencies:")
    print("   pip install selenium webdriver-manager")
    print("\nHoặc chạy trực tiếp:")
    print("   python src/app_gui.py")
    input("\nNhấn Enter để thoát...")
except Exception as e:
    print(f"❌ Lỗi: {e}")
    import traceback
    traceback.print_exc()
    input("\nNhấn Enter để thoát...")
