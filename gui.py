import tkinter as tk
from tkinter import ttk
import subprocess
import platform
import getpass
import os


# ==============================
# AUDIT FUNCTIONS
# ==============================

def get_system_info():
    return {
        "username": getpass.getuser(),
        "hostname": platform.node(),
        "os": platform.system(),
        "kernel": platform.release(),
        "architecture": platform.machine()
    }


def check_users():
    try:
        with open("/etc/passwd", "r") as file:
            users = file.readlines()

        root_users = []

        for user in users:
            fields = user.strip().split(":")

            if len(fields) >= 3 and fields[2] == "0":
                root_users.append(fields[0])

        return len(users), root_users

    except Exception:
        return 0, []


def check_processes():
    try:
        result = subprocess.run(
            ["ps", "-eo", "pid,comm"],
            capture_output=True,
            text=True
        )

        lines = result.stdout.strip().split("\n")
        return max(len(lines) - 1, 0)

    except Exception:
        return 0


def check_ssh():
    try:
        result = subprocess.run(
            ["systemctl", "is-active", "ssh"],
            capture_output=True,
            text=True
        )

        return result.stdout.strip()

    except Exception:
        return "unknown"


def check_network():
    try:
        result = subprocess.run(
            ["ip", "-br", "addr"],
            capture_output=True,
            text=True
        )

        return result.stdout.strip()

    except Exception:
        return "Unable to read network information"


def check_ports():
    try:
        result = subprocess.run(
            ["ss", "-tuln"],
            capture_output=True,
            text=True
        )

        lines = result.stdout.strip().split("\n")

        return max(len(lines) - 1, 0)

    except Exception:
        return 0


def check_firewall():
    try:
        result = subprocess.run(
            ["sudo", "-n", "ufw", "status"],
            capture_output=True,
            text=True
        )

        output = result.stdout

        if "Status: active" in output:
            return "ACTIVE"

        return "INACTIVE"

    except Exception:
        return "UNKNOWN"


def check_permissions():
    try:
        result = subprocess.run(
            [
                "find",
                ".",
                "-maxdepth",
                "1",
                "-type",
                "f",
                "-printf",
                "%M %p\n"
            ],
            capture_output=True,
            text=True
        )

        if "rwxrwxrwx" in result.stdout:
            return "WARNING"

        return "OK"

    except Exception:
        return "UNKNOWN"


# ==============================
# RUN AUDIT
# ==============================

def run_audit():

    system = get_system_info()

    user_count, root_users = check_users()

    processes = check_processes()

    ssh = check_ssh()

    network = check_network()

    ports = check_ports()

    firewall = check_firewall()

    permissions = check_permissions()

    # --------------------------
    # SECURITY SCORE
    # --------------------------

    score = 100

    if firewall == "INACTIVE":
        score -= 15

    if permissions == "WARNING":
        score -= 15

    if ssh == "active":
        score -= 5

    score = max(score, 0)

    # --------------------------
    # UPDATE UI
    # --------------------------

    username_value.config(text=system["username"])
    hostname_value.config(text=system["hostname"])
    os_value.config(text=system["os"])
    kernel_value.config(text=system["kernel"])
    arch_value.config(text=system["architecture"])

    score_value.config(text=f"{score}/100")

    users_value.config(text=str(user_count))
    root_value.config(text=", ".join(root_users))

    processes_value.config(text=str(processes))
    ports_value.config(text=str(ports))

    ssh_value.config(
        text=ssh.upper(),
        foreground="green" if ssh != "active" else "orange"
    )

    firewall_value.config(
        text=firewall,
        foreground="green" if firewall == "ACTIVE" else "orange"
    )

    permissions_value.config(
        text=permissions,
        foreground="green" if permissions == "OK" else "orange"
    )

    network_box.delete("1.0", tk.END)
    network_box.insert(tk.END, network)

    status_value.config(
        text="AUDIT COMPLETED",
        foreground="green"
    )


# ==============================
# MAIN WINDOW
# ==============================

root = tk.Tk()

root.title("Linux Security Auditor")
root.geometry("900x700")
root.minsize(800, 600)

root.configure(bg="#10141c")


# ==============================
# STYLES
# ==============================

style = ttk.Style()

style.theme_use("clam")

style.configure(
    "TFrame",
    background="#10141c"
)

style.configure(
    "TLabel",
    background="#10141c",
    foreground="#e6edf3",
    font=("Arial", 11)
)

style.configure(
    "Title.TLabel",
    font=("Arial", 24, "bold"),
    foreground="#ffffff"
)

style.configure(
    "Subtitle.TLabel",
    font=("Arial", 11),
    foreground="#8b949e"
)

style.configure(
    "Section.TLabel",
    font=("Arial", 14, "bold"),
    foreground="#ffffff"
)

style.configure(
    "Run.TButton",
    font=("Arial", 12, "bold"),
    padding=12
)


# ==============================
# HEADER
# ==============================

header = ttk.Frame(root)
header.pack(fill="x", padx=30, pady=(25, 10))

ttk.Label(
    header,
    text="🛡  LINUX SECURITY AUDITOR",
    style="Title.TLabel"
).pack(anchor="w")

ttk.Label(
    header,
    text="Local Linux Security Assessment Tool",
    style="Subtitle.TLabel"
).pack(anchor="w", pady=(4, 0))


# ==============================
# SCORE
# ==============================

score_frame = tk.Frame(
    root,
    bg="#171d27",
    highlightthickness=1,
    highlightbackground="#303846"
)

score_frame.pack(
    fill="x",
    padx=30,
    pady=15
)

tk.Label(
    score_frame,
    text="SECURITY SCORE",
    bg="#171d27",
    fg="#8b949e",
    font=("Arial", 10, "bold")
).pack(pady=(15, 0))

score_value = tk.Label(
    score_frame,
    text="--/100",
    bg="#171d27",
    fg="#ffffff",
    font=("Arial", 32, "bold")
)

score_value.pack(pady=(0, 15))


# ==============================
# SYSTEM INFORMATION
# ==============================

system_frame = tk.Frame(
    root,
    bg="#171d27"
)

system_frame.pack(
    fill="x",
    padx=30,
    pady=5
)

tk.Label(
    system_frame,
    text="SYSTEM INFORMATION",
    bg="#171d27",
    fg="#ffffff",
    font=("Arial", 14, "bold")
).grid(row=0, column=0, columnspan=4, sticky="w", padx=20, pady=(15, 10))


def add_info(row, column, title):
    tk.Label(
        system_frame,
        text=title,
        bg="#171d27",
        fg="#8b949e",
        font=("Arial", 10)
    ).grid(row=row, column=column, sticky="w", padx=20)

    value = tk.Label(
        system_frame,
        text="-",
        bg="#171d27",
        fg="#ffffff",
        font=("Arial", 11, "bold")
    )

    value.grid(row=row + 1, column=column, sticky="w", padx=20, pady=(0, 15))

    return value


username_value = add_info(1, 0, "USERNAME")
hostname_value = add_info(1, 1, "HOSTNAME")
os_value = add_info(1, 2, "OPERATING SYSTEM")
kernel_value = add_info(3, 0, "KERNEL")
arch_value = add_info(3, 1, "ARCHITECTURE")


# ==============================
# SECURITY CHECKS
# ==============================

checks_frame = tk.Frame(
    root,
    bg="#171d27"
)

checks_frame.pack(
    fill="x",
    padx=30,
    pady=15
)

tk.Label(
    checks_frame,
    text="SECURITY CHECKS",
    bg="#171d27",
    fg="#ffffff",
    font=("Arial", 14, "bold")
).grid(row=0, column=0, columnspan=4, sticky="w", padx=20, pady=(15, 10))


def check_label(row, column, name):
    tk.Label(
        checks_frame,
        text=name,
        bg="#171d27",
        fg="#8b949e",
        font=("Arial", 10)
    ).grid(row=row, column=column, sticky="w", padx=20)

    value = tk.Label(
        checks_frame,
        text="-",
        bg="#171d27",
        fg="#ffffff",
        font=("Arial", 11, "bold")
    )

    value.grid(row=row + 1, column=column, sticky="w", padx=20, pady=(0, 15))

    return value


users_value = check_label(1, 0, "TOTAL USERS")
root_value = check_label(1, 1, "ROOT ACCOUNT")
processes_value = check_label(1, 2, "PROCESSES")
ports_value = check_label(3, 0, "LISTENING PORTS")
ssh_value = check_label(3, 1, "SSH")
firewall_value = check_label(3, 2, "FIREWALL")

permissions_value = check_label(5, 0, "FILE PERMISSIONS")


# ==============================
# NETWORK INFORMATION
# ==============================

network_frame = tk.Frame(
    root,
    bg="#171d27"
)

network_frame.pack(
    fill="x",
    expand=False,
    padx=30,
    pady=5
)

tk.Label(
    network_frame,
    text="NETWORK INFORMATION",
    bg="#171d27",
    fg="#ffffff",
    font=("Arial", 14, "bold")
).pack(anchor="w", padx=20, pady=(15, 5))

network_box = tk.Text(
    network_frame,
    height=3,
    bg="#0d1117",
    fg="#c9d1d9",
    insertbackground="white",
    relief="flat",
    font=("Courier New", 10)
)

network_box.pack(
    fill="both",
    expand=True,
    padx=20,
    pady=(0, 15)
)


# ==============================
# BOTTOM BUTTON
# ==============================

bottom = tk.Frame(
    root,
    bg="#10141c"
)

bottom.pack(
    fill="x",
    padx=30,
    pady=(5, 20)
)

run_button = ttk.Button(
    bottom,
    text="▶  RUN SECURITY AUDIT",
    style="Run.TButton",
    command=run_audit
)

run_button.pack(side="left")

status_value = tk.Label(
    bottom,
    text="READY",
    bg="#10141c",
    fg="#8b949e",
    font=("Arial", 10, "bold")
)

status_value.pack(side="right")


# ==============================
# START APPLICATION
# ==============================

root.mainloop()
