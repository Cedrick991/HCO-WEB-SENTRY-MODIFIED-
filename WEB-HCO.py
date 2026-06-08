import os
import sys
import time
import subprocess
import shutil

# --- COLORS ---
RED = "\033[91m"
GREEN = "\033[92m"
YELLOW = "\033[93m"
BLUE = "\033[94m"
RESET = "\033[0m"
BOLD = "\033[1m"
BG_RED = "\033[41m"

HOME = os.environ.get("HOME")
REPORT_DIR = os.path.join(HOME, "HCO_Reports")
NIKTO_PATH = os.path.join(HOME, "nikto/program/nikto.pl")


# -------------------- BANNER --------------------
def print_banner():
    os.system("clear")
    print(f"{GREEN}{BOLD}")
    print("===================================")
    print("     HCO WEB SCANNER (TERMUX)     ")
    print("===================================")
    print(RESET)


# -------------------- SETUP --------------------
def setup_environment():
    os.makedirs(REPORT_DIR, exist_ok=True)

    if not shutil.which("perl"):
        print("[*] Installing Perl...")
        os.system("pkg install perl -y")

    if not os.path.exists(NIKTO_PATH):
        print("[*] Installing Nikto...")
        os.system("pkg install git -y")
        os.system(f"git clone https://github.com/sullo/nikto {HOME}/nikto")


# -------------------- SCAN ENGINE --------------------
def run_scan(target, mode):
    # Normalize URL
    if not target.startswith("http"):
        target = "http://" + target

    safe_name = target.replace("http://", "").replace("https://", "")
    safe_name = safe_name.replace("/", "_").replace(".", "_")

    report_file = os.path.join(REPORT_DIR, f"{safe_name}_scan.txt")

    print(f"{GREEN}[*] Scanning target: {target}{RESET}")
    print(f"{YELLOW}[*] Report: {report_file}{RESET}")

    base_cmd = f"perl {NIKTO_PATH} -h {target}"

    if mode == "1":
        cmd = base_cmd
    elif mode == "2":
        cmd = base_cmd + " -Tuning b"
    elif mode == "3":
        cmd = base_cmd + " -mutate 1 -Cgidirs all"
    else:
        print(f"{RED}[!] Invalid scan mode{RESET}")
        return

    cmd += f" -o {report_file}"

    try:
        result = subprocess.run(
            cmd,
            shell=True,
            text=True,
            capture_output=True,
            timeout=600
        )

        print(result.stdout)
        if result.stderr:
            print(f"{RED}{result.stderr}{RESET}")

        print(f"\n{GREEN}[+] Scan complete!{RESET}")
        print(f"{BLUE}[+] Saved to: {report_file}{RESET}")

    except subprocess.TimeoutExpired:
        print(f"{RED}[!] Scan timed out (10 min limit){RESET}")

    input("\nPress Enter to return...")


# -------------------- MENU --------------------
def menu():
    while True:
        print_banner()

        print(f"{BLUE}[1]{RESET} Full Site Scan")
        print(f"{BLUE}[2]{RESET} Server Info Scan (light tuning)")
        print(f"{BLUE}[3]{RESET} Directory Scan (mutate mode)")
        print(f"{BLUE}[4]{RESET} Exit")

        choice = input("\nSelect option: ").strip()

        if choice == "4":
            print("Exiting...")
            sys.exit()

        if choice in ["1", "2", "3"]:
            target = input("Enter target (your own site only): ").strip()

            if not target:
                print(f"{RED}[!] Invalid target{RESET}")
                time.sleep(2)
                continue

            run_scan(target, choice)
        else:
            print(f"{RED}[!] Invalid choice{RESET}")
            time.sleep(2)


# -------------------- MAIN --------------------
if __name__ == "__main__":
    setup_environment()
    menu()
