
import os
import sys
import time
import random
import json
from datetime import datetime
import requests
import pyfiglet
from colorama import init, Fore, Style

# Inisialisasi colorama
init(autoreset=True)

# Konstanta warna
RESET = Style.RESET_ALL
BOLD = Style.BRIGHT
GREEN = Fore.GREEN
YELLOW = Fore.YELLOW
RED = Fore.RED
CYAN = Fore.CYAN
MAGENTA = Fore.MAGENTA
WHITE = Fore.WHITE


def LG(message):
    print(f"{GREEN}{BOLD}[INFO] {message}{RESET}")


def LE(message):
    print(f"{RED}{BOLD}[ERROR] {message}{RESET}")


# ==================== KONFIGURASI ====================
BASE_URL = "https://earn.eventxu.com"
GIGAPUB_AD_URL = "https://ad.gigapub.tech/v1/ad"
GIGAPUB_RTB_URL = "https://bid-net.gigapub.tech/v1/get-rtb"
GIGAPUB_BEARER = "Bearer CEEUHXgZVL184wyaDp6laEchjHQ7RNN3"
PROJECT_ID = "7779"
PLACEMENT_ID = "34355"

# Ads cooldown 15 detik, limit 30 per hari
ADS_COOLDOWN = 15
ADS_LIMIT = 30


class Watch2EarnBot:
    def __init__(self, tg_init_data, account_id):
        self.tg_init_data = tg_init_data.strip()
        self.account_id = account_id
        self.user_info = None
        self.settings = None
        self.session = requests.Session()

    def _log(self, message, level="info"):
        prefix = f"[Akun #{self.account_id}] "
        if level == "info":
            print(f"{GREEN}{BOLD}{prefix}{message}{RESET}")
        elif level == "warning":
            print(f"{YELLOW}{BOLD}{prefix}{message}{RESET}")
        elif level == "error":
            print(f"{RED}{BOLD}{prefix}{message}{RESET}")
        elif level == "success":
            print(f"{CYAN}{BOLD}{prefix}{message}{RESET}")

    def _base_headers(self):
        return {
            "Accept": "*/*",
            "Accept-Encoding": "gzip, deflate, br, zstd",
            "Accept-Language": "en-US,en;q=0.9",
            "Content-Type": "application/json",
            "Origin": "https://earn.eventxu.com",
            "Referer": "https://earn.eventxu.com/",
            "Priority": "u=1, i",
            "Sec-Ch-Ua": '"Chromium";v="151", "Not=A?Brand";v="99", "Microsoft Edge WebView2";v="151", "Microsoft Edge";v="151"',
            "Sec-Ch-Ua-Mobile": "?0",
            "Sec-Ch-Ua-Platform": '"Windows"',
            "Sec-Fetch-Dest": "empty",
            "Sec-Fetch-Mode": "cors",
            "Sec-Fetch-Site": "same-origin",
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/151.0.0.0 Safari/537.36 Edg/151.0.0.0",
            "Authorization": self.tg_init_data,
            "X-Tg-Init-Data": self.tg_init_data,
        }

    def _gigapub_headers(self):
        return {
            "Accept": "*/*",
            "Accept-Encoding": "gzip, deflate, br, zstd",
            "Accept-Language": "en-US,en;q=0.9",
            "Content-Type": "application/json",
            "Origin": "https://earn.eventxu.com",
            "Referer": "https://earn.eventxu.com/",
            "Priority": "u=1, i",
            "Sec-Ch-Ua": '"Chromium";v="151", "Not=A?Brand";v="99", "Microsoft Edge WebView2";v="151", "Microsoft Edge";v="151"',
            "Sec-Ch-Ua-Mobile": "?0",
            "Sec-Ch-Ua-Platform": '"Windows"',
            "Sec-Fetch-Dest": "empty",
            "Sec-Fetch-Mode": "cors",
            "Sec-Fetch-Site": "cross-site",
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/151.0.0.0 Safari/537.36 Edg/151.0.0.0",
            "Authorization": GIGAPUB_BEARER,
            "Project-Id": PROJECT_ID,
        }

    def _rtb_headers(self):
        return {
            "Accept": "*/*",
            "Accept-Encoding": "gzip, deflate, br, zstd",
            "Accept-Language": "en-US,en;q=0.9",
            "Content-Type": "application/json",
            "Origin": "https://earn.eventxu.com",
            "Referer": "https://earn.eventxu.com/",
            "Priority": "u=1, i",
            "Sec-Ch-Ua": '"Chromium";v="151", "Not=A?Brand";v="99", "Microsoft Edge WebView2";v="151", "Microsoft Edge";v="151"',
            "Sec-Ch-Ua-Mobile": "?0",
            "Sec-Ch-Ua-Platform": '"Windows"',
            "Sec-Fetch-Dest": "empty",
            "Sec-Fetch-Mode": "cors",
            "Sec-Fetch-Site": "cross-site",
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/151.0.0.0 Safari/537.36 Edg/151.0.0.0",
            "Project-Id": PROJECT_ID,
            "Placement-Id": PLACEMENT_ID,
            "X-Version": "v31",
        }

    def _get_user_data(self):
        """Parse user data dari tgInitData."""
        try:
            from urllib.parse import parse_qs, unquote
            params = parse_qs(self.tg_init_data)
            user_str = params.get("user", [""])[0]
            if user_str:
                user_data = json.loads(unquote(user_str))
                return user_data
        except:
            pass
        return {}

    def get_profile(self):
        """GET /api/get_profile.php?tgInitData=..."""
        self._log("Mengambil profile...")
        try:
            # tgInitData dikirim sebagai query parameter (double-encoded di URL)
            # Tapi juga dikirim di header Authorization dan X-Tg-Init-Data
            url = f"{BASE_URL}/api/get_profile.php?tgInitData={self.tg_init_data}"
            response = self.session.get(url, headers=self._base_headers())

            if response.status_code == 200:
                data = response.json()
                self.user_info = data.get("user", {})
                self.settings = data.get("settings", {})

                username = self.user_info.get("username", "Unknown")
                balance = self.user_info.get("balance", 0)
                ads_watched = self.user_info.get("ads_watched_today", 0)
                ads_limit = self.settings.get("ads_limit", 30)

                self._log(f"Username: {username}", level="success")
                self._log(f"Balance: {balance}")
                self._log(f"Ads hari ini: {ads_watched}/{ads_limit}")
                self._log(f"Ad reward: {self.settings.get('ad_reward_amount', 0)}")
                self._log(f"Ads cooldown: {self.settings.get('ads_cooldown', 15)}s")

                return True
            else:
                self._log(f"Gagal get profile. Status: {response.status_code}", level="error")
                return False
        except Exception as e:
            self._log(f"Error get profile: {e}", level="error")
            return False

    def _build_user_payload(self):
        """Build user object untuk payload gigapub."""
        user_data = self._get_user_data()
        return {
            "user": {
                "id": user_data.get("id", 0),
                "first_name": user_data.get("first_name", ""),
                "last_name": user_data.get("last_name", ""),
                "username": user_data.get("username", ""),
                "language_code": user_data.get("language_code", "id"),
                "allows_write_to_pm": user_data.get("allows_write_to_pm", True),
                "photo_url": user_data.get("photo_url", ""),
            },
            "platform": "tdesktop",
            "version": "7.2",
            "start_param": None,
        }

    def request_ad(self, show_counter):
        """POST ke gigapub /v1/ad - method adShowTryStart (request iklan baru)."""
        self._log(f"    Requesting iklan (showCounter: {show_counter})...")
        try:
            user_payload = self._build_user_payload()

            payload = {
                "method": "adShowTryStart",
                "args": {
                    "user": user_payload,
                    "placementId": "main",
                    "network": "b",
                    "rotationType": "queue",
                    "showCounter": show_counter,
                },
                "anyData": {
                    "fallPriorityList": ["d", "t", "rich", "m1", "m2", "rB", "rD", "rR", "mc", "m3", "y", "monetag", "onclicka", "o1"],
                    "fallRotationType": "queue",
                    "readyNetsCount": 2,
                    "showCounter": 0,
                    "showTag": None,
                    "showTryCounter": 0,
                    "uniqShowId": f"{int(time.time() * 1000)}.{random.randint(100000, 999999)}",
                },
                "network": "b",
                "placementId": "main",
                "rotationType": "queue",
                "showCounter": show_counter,
                "transactionId": None,
                "user": user_payload,
                "version": "v85",
                "method": "adShowTryStart",
            }

            response = self.session.post(
                GIGAPUB_AD_URL,
                headers=self._gigapub_headers(),
                json=payload,
                timeout=30,
            )

            if response.status_code == 200:
                self._log("    Iklan berhasil di-request", level="success")
                return True
            else:
                self._log(f"    Gagal request iklan. Status: {response.status_code}", level="warning")
                return False
        except Exception as e:
            self._log(f"    Error request iklan: {e}", level="warning")
            return False

    def report_ad_showed(self, show_counter):
        """POST ke gigapub /v1/ad - method adShowed (report iklan selesai ditonton)."""
        self._log("    Reporting iklan selesai...")
        try:
            user_payload = self._build_user_payload()

            payload = {
                "method": "adShowed",
                "args": {
                    "user": user_payload,
                    "placementId": "main",
                    "network": "monetag",
                    "rotationType": "queue",
                    "showCounter": show_counter,
                },
                "anyData": {
                    "fallPriorityList": ["d", "t", "rich", "m1", "m2", "rB", "rD", "rR", "mc", "m3", "y", "monetag", "onclicka", "o1"],
                    "fallRotationType": "queue",
                    "readyNetsCount": 2,
                    "showCounter": 0,
                    "showDone": False,
                    "showTag": None,
                    "showTryCounter": 2,
                    "uniqShowId": f"{int(time.time() * 1000)}.{random.randint(100000, 999999)}",
                },
                "network": "monetag",
                "placementId": "main",
                "rotationType": "queue",
                "seconds": random.uniform(20, 25),
                "showCounter": show_counter,
                "transactionId": None,
                "user": user_payload,
                "version": "v85",
                "method": "adShowed",
            }

            response = self.session.post(
                GIGAPUB_AD_URL,
                headers=self._gigapub_headers(),
                json=payload,
                timeout=30,
            )

            if response.status_code == 200:
                self._log("    Report iklan berhasil", level="success")
                return True
            else:
                self._log(f"    Gagal report iklan. Status: {response.status_code}", level="warning")
                return False
        except Exception as e:
            self._log(f"    Error report iklan: {e}", level="warning")
            return False

    def claim_ad_reward(self):
        """POST /api/watch_ad.php?tgInitData=... → claim reward."""
        self._log("  Claiming reward...")
        try:
            url = f"{BASE_URL}/api/watch_ad.php?tgInitData={self.tg_init_data}"
            headers = self._base_headers()
            headers["Content-Length"] = "0"
            response = self.session.post(
                url,
                headers=headers,
                timeout=30,
            )

            if response.status_code == 200:
                try:
                    data = response.json()
                    if data.get("success") or data.get("ok"):
                        reward = data.get("reward", data.get("ad_reward_amount", 0.004))
                        new_balance = data.get("balance", data.get("new_balance", "?"))
                        self._log(f"  Reward berhasil! +{reward} | Balance: {new_balance}", level="success")
                        return True
                    else:
                        msg = data.get("message", data.get("error", "Unknown"))
                        self._log(f"  Gagal claim: {msg}", level="warning")
                        return False
                except:
                    # Response mungkin bukan JSON, tapi tetap 200 OK
                    self._log(f"  Response: {response.text[:100]}", level="info")
                    return True
            else:
                self._log(f"  Gagal claim. Status: {response.status_code}", level="error")
                return False
        except Exception as e:
            self._log(f"  Error claim: {e}", level="error")
            return False

    def watch_single_ad(self, ad_number, show_counter):
        """Nonton 1 iklan lengkap: request → tunggu → report → claim."""
        self._log(f"\n--- Iklan #{ad_number} ---")

        # Step 1: Request iklan ke gigapub
        if not self.request_ad(show_counter):
            return False

        time.sleep(random.uniform(1, 2))

        # Step 2: Tunggu simulasi nonton (23-25 detik sesuai data asli)
        watch_time = random.uniform(22, 25)
        self._log(f"    Menunggu {watch_time:.1f}s (simulasi nonton)...")
        time.sleep(watch_time)

        # Step 3: Report iklan selesai ke gigapub
        self.report_ad_showed(show_counter)

        time.sleep(random.uniform(1, 2))

        # Step 4: Claim reward di server earn.eventbu.com
        return self.claim_ad_reward()

    def auto_watch_ads(self):
        """Otomatis nonton iklan sampai batas harian."""
        ads_limit = ADS_LIMIT
        ads_watched = 0

        if self.settings:
            ads_limit = self.settings.get("ads_limit", ADS_LIMIT)
        if self.user_info:
            ads_watched = self.user_info.get("ads_watched_today", 0)

        remaining = ads_limit - ads_watched
        if remaining <= 0:
            self._log("Sudah mencapai batas iklan harian!", level="warning")
            return

        self._log(f"Memulai auto watch ads ({remaining} iklan tersisa dari {ads_limit})...")
        success_count = 0

        for i in range(remaining):
            show_counter = ads_watched + i
            if self.watch_single_ad(i + 1, show_counter):
                success_count += 1
            else:
                self._log("Gagal atau sudah mencapai batas. Berhenti.", level="warning")
                break

            # Cooldown antar iklan (15 detik sesuai settings)
            if i < remaining - 1:
                cooldown = ADS_COOLDOWN
                if self.settings:
                    cooldown = self.settings.get("ads_cooldown", ADS_COOLDOWN)
                self._log(f"Cooldown {cooldown}s sebelum iklan berikutnya...")
                time.sleep(cooldown)

        self._log(f"Selesai! {success_count} iklan berhasil ditonton.", level="success")

    def run(self):
        """Jalankan bot untuk satu akun."""
        print(f"\n{CYAN}{'=' * 55}{RESET}")
        self._log("Memulai bot...")

        # Step 1: Get profile
        if not self.get_profile():
            self._log("Gagal get profile. Berhenti.", level="error")
            return

        time.sleep(random.uniform(1, 2))

        # Step 2: Auto watch ads
        self.auto_watch_ads()

        self._log("\nSelesai untuk akun ini!", level="success")
        print(f"{CYAN}{'=' * 55}{RESET}\n")


def banner():
    os.system("cls" if os.name == "nt" else "clear")
    ascii_art = pyfiglet.figlet_format("W2E BOT", font="slant")
    print(CYAN + BOLD + ascii_art + RESET)
    print(MAGENTA + BOLD + "Watch2Earn Bot - @Watch2EarnNo1_bot" + RESET)
    print(YELLOW + "Auto Watch Ads | Gigapub Network | earn.eventxu.com" + RESET)
    print(CYAN + "=" * 55 + RESET)
    time_str = datetime.now().strftime("%d-%m-%Y %H:%M:%S")
    print(f"{WHITE}Waktu: {time_str}{RESET}\n")


def load_data(path):
    """Baca tgInitData dari file."""
    if not os.path.exists(path):
        LE(f"File {path} tidak ditemukan!")
        print(f"{YELLOW}Buat file data_w2e.txt dan isi dengan tgInitData (satu per baris).{RESET}")
        print(f"{YELLOW}Format: query_id=AAHrd41AwAAAOtyXjW-PcqH&user=...{RESET}")
        return []
    with open(path, "r") as f:
        return [line.strip() for line in f if line.strip() and not line.strip().startswith("#")]


def main():
    banner()

    data_file = "data_w2e.txt"
    accounts = load_data(data_file)

    if not accounts:
        return

    LG(f"Ditemukan {len(accounts)} akun.\n")

    for i, tg_init_data in enumerate(accounts, 1):
        bot = Watch2EarnBot(tg_init_data, i)
        bot.run()

        # Delay antar akun
        if i < len(accounts):
            delay = random.uniform(3, 5)
            LG(f"Menunggu {delay:.1f} detik sebelum akun berikutnya...")
            time.sleep(delay)

    LG("Semua akun telah diproses!")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(f"\n{RED}{BOLD}Bot dihentikan oleh pengguna.{RESET}")
        sys.exit()
