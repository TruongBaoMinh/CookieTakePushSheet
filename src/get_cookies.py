import json
import os
import sys
import time

from driver_factory import create_driver
from config import PROFILES_DIR, COOKIES_PATH

URL = "https://labs.google/flow"


def get_all_profiles():
    if not os.path.exists(PROFILES_DIR):
        return []
    return [
        p for p in os.listdir(PROFILES_DIR)
        if os.path.isdir(os.path.join(PROFILES_DIR, p))
    ]


def resolve_profiles(args):
    # python get_cookies.py all
    if not args or "all" in args:
        return get_all_profiles()

    valid_profiles = []
    for p in args:
        full_path = os.path.join(PROFILES_DIR, p)
        if os.path.isdir(full_path):
            valid_profiles.append(p)
        else:
            print(f"⚠️ Profile không tồn tại: {p}")
    return valid_profiles


def main():
    os.makedirs(COOKIES_PATH, exist_ok=True)

    args = sys.argv[1:]
    profiles = resolve_profiles(args)

    if not profiles:
        print("❌ Không có profile hợp lệ để xử lý")
        return

    print(f"🚀 Sẽ xử lý {len(profiles)} profile:", profiles)

    for profile_name in profiles:
        print(f"\n🔹 Đang xử lý profile: {profile_name}")

        profile_path = os.path.join(PROFILES_DIR, profile_name)
        cookie_file = os.path.join(COOKIES_PATH, f"{profile_name}.json")

        driver = create_driver(profile_path)

        try:
            driver.get(URL)

            print("⏳ Đợi login thủ công (20s)...")
            time.sleep(20)

            cookies = driver.get_cookies()

            with open(cookie_file, "w", encoding="utf-8") as f:
                json.dump(cookies, f, indent=4)

            print(f"✅ Đã lưu {len(cookies)} cookie → {cookie_file}")

        finally:
            driver.quit()


if __name__ == "__main__":
    main()
