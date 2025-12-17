"""
🧪 Test Google Sheets Connection
Script để test kết nối với Google Sheets
"""

import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from sheets_sync import test_sheets_connection

def main():
    print("="*60)
    print("  🧪 TEST GOOGLE SHEETS CONNECTION")
    print("="*60)
    print()
    
    # Tìm file credentials
    credentials_file = "google_credentials.json"
    
    if not os.path.exists(credentials_file):
        print("❌ Không tìm thấy file credentials!")
        print(f"📁 Đang tìm: {os.path.abspath(credentials_file)}")
        print()
        print("💡 Hướng dẫn:")
        print("   1. Tạo Service Account trên Google Cloud")
        print("   2. Download credentials JSON")
        print("   3. Đổi tên thành 'google_credentials.json'")
        print("   4. Đặt file vào thư mục gốc của project")
        print()
        print("📖 Chi tiết: Xem file GOOGLE_SHEETS_SETUP.md")
        return
    
    print(f"✅ Tìm thấy file credentials: {credentials_file}")
    print()
    print("🔄 Đang test kết nối...")
    print()
    
    if test_sheets_connection(credentials_file):
        print()
        print("="*60)
        print("  ✅ SUCCESS! Kết nối thành công!")
        print("="*60)
        print()
        print("🎉 Bạn có thể sử dụng Google Sheets sync trong app!")
        print()
        print("📝 Cách dùng:")
        print("   1. Mở app: python src/app_gui.py")
        print("   2. Vào Settings → Google Sheets")
        print("   3. Bật 'Enable Sheets Sync'")
        print("   4. Lấy cookies → Tự động sync lên Sheets!")
    else:
        print()
        print("="*60)
        print("  ❌ FAILED! Kết nối thất bại!")
        print("="*60)
        print()
        print("💡 Kiểm tra lại:")
        print("   1. File credentials có đúng format không?")
        print("   2. Đã enable Google Sheets API chưa?")
        print("   3. Đã enable Google Drive API chưa?")
        print("   4. Service Account có quyền truy cập Sheet không?")
        print()
        print("📖 Xem hướng dẫn: GOOGLE_SHEETS_SETUP.md")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️ Đã dừng!")
    except Exception as e:
        print(f"\n❌ Lỗi: {e}")
        import traceback
        traceback.print_exc()
    finally:
        input("\nNhấn Enter để thoát...")
