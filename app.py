import tkinter as tk
import subprocess
import platform
import getpass
import os


# =========================================================
# LINUX SECURITY AUDITOR
# =========================================================


# ---------------------------------------------------------
# SYSTEM INFORMATION
# ---------------------------------------------------------

def get_system_info():
    return {
        "username": getpass.getuser(),
        "hostname": platform.node(),
        "os": platform.system(),
        "kernel": platform.release(),
        "architecture": platform.machine()
    }


# ---------------------------------------------------------
# USER CHECK
# ---------------------------------------------------------

def get_user_count():
    try:
        with open("/etc/passwd", "r") as file:
            users = file.readlines()

        return len(users)

    except Exception:
        return 0


# ---------------------------------------------------------
# ROOT ACCOUNT CHECK
# ---------------------------------------------------------

def get_root_accounts():
    try:
        root_accounts = []

        with open("/etc/passwd", "r") as file:
            for line in file:
                parts = line.strip().split(":")

                if len(parts) >= 3 and parts[2] == "0":
                    root_accounts.append(parts[0])

        return ", ".join(root_accounts)

    except Exception:
        return "Unknown"


# ---------------------------------------------------------
# PROCESS CHECK
# ---------------------------------------------------------

def get_process_count():
    try:
        result = subprocess.run(
            ["ps", "-e"],
            capture_output=True,
            text=True
        )

        lines = result.stdout.strip().splitlines()

        if len(lines) > 1:
            return len(lines) - 1

        return 0

    except Exception:
        return 0


# ---------------------------------------------------------
# SSH CHECK
# ---------------------------------------------------------

def check_ssh():
    try:
        result = subprocess.run(
            ["systemctl", "is-active", "ssh"],
            capture_output=True,
            text=True
        )

        status = result.stdout.strip().lower()

        if status == "active":
            return "ACTIVE"

        return "INACTIVE"

    except Exception:
        return "INACTIVE"


# ---------------------------------------------------------
# FIREWALL CHECK
#
# We read UFW configuration directly.
# This avoids asking for sudo password every time.
# ---------------------------------------------------------

def check_firewall():
    try:
        config_file = "/etc/ufw/ufw.conf"

        if not os.path.exists(config_file):
            return "INACTIVE"

        with open(config_file, "r") as file:
            content = file.read()

        for line in content.splitlines():

            line = line.strip()

            if line.startswith("ENABLED="):

                value = line.split("=", 1)[1].strip().lower()

                if value == "yes":
                    return "ACTIVE"

                return "INACTIVE"

        return "INACTIVE"

    except Exception:
        return "INACTIVE"


# ---------------------------------------------------------
# FILE PERMISSION CHECK
# ---------------------------------------------------------

def check_file_permissions():
    try:

        result = subprocess.run(
            [
                "find",
                "/tmp",
                "-maxdepth",
                "1",
                "-type",
                "f",
                "-perm",
                "-0002"
            ],
            capture_output=True,
            text=True
        )

        if result.stdout.strip():
            return "WARNING"

        return "OK"

    except Exception:
        return "UNKNOWN"


# ---------------------------------------------------------
# LISTENING PORT CHECK
# ---------------------------------------------------------

def get_listening_ports():
    try:

        result = subprocess.run(
            ["ss", "-tuln"],
            capture_output=True,
            text=True
        )

        lines = result.stdout.strip().splitlines()

        if len(lines) <= 1:
            return 0

        return len(lines) - 1

    except Exception:
        return 0


# ---------------------------------------------------------
# NETWORK INFORMATION
#
# Only active non-loopback interfaces are displayed.
# Therefore 127.0.0.1 will not appear.
# ---------------------------------------------------------

def get_network_info():

    try:

        result = subprocess.run(
            ["ip", "-4", "-br", "addr", "show", "up"],
            capture_output=True,
            text=True
        )

        lines = result.stdout.strip().splitlines()

        network_lines = []

        for line in lines:

            parts = line.split()

            if not parts:
                continue

            interface = parts[0]

            # Ignore loopback
            if interface == "lo":
                continue

            network_lines.append(line)

        if network_lines:
            return "\n".join(network_lines)

        return "No active network interface found"

    except Exception:
        return "Unable to read network information"


# ---------------------------------------------------------
# INTERNET CHECK
# ---------------------------------------------------------

def check_internet():

    try:

        result = subprocess.run(
            [
                "ping",
                "-c",
                "1",
                "-W",
                "2",
                "1.1.1.1"
            ],
            capture_output=True,
            text=True
        )

        if result.returncode == 0:
            return "CONNECTED"

        return "DISCONNECTED"

    except Exception:
        return "UNKNOWN"


# =========================================================
# SECURITY SCORE
# =========================================================

def calculate_score(firewall, ssh, permissions, internet):

    score = 100

    # Firewall
    if firewall == "INACTIVE":
        score -= 20

    # SSH
    if ssh == "ACTIVE":
        score -= 10

    # File permissions
    if permissions == "WARNING":
        score -= 20

    # Internet
    if internet == "DISCONNECTED":
        score -= 10

    if score < 0:
        score = 0

    return score


# =========================================================
# RUN AUDIT
# =========================================================

def run_audit():

    # System
    system = get_system_info()

    # Checks
    total_users = get_user_count()
    root_accounts = get_root_accounts()
    processes = get_process_count()
    ssh = check_ssh()
    firewall = check_firewall()
    permissions = check_file_permissions()
    ports = get_listening_ports()
    network = get_network_info()
    internet = check_internet()

    # Score
    score = calculate_score(
        firewall,
        ssh,
        permissions,
        internet
    )

    # -----------------------------------------------------
    # SYSTEM INFORMATION
    # -----------------------------------------------------

    username_value.config(
        text=system["username"]
    )

    hostname_value.config(
        text=system["hostname"]
    )

    os_value.config(
        text=system["os"]
    )

    kernel_value.config(
        text=system["kernel"]
    )

    architecture_value.config(
        text=system["architecture"]
    )

    # -----------------------------------------------------
    # SCORE
    # -----------------------------------------------------

    score_value.config(
        text=f"{score}/100"
    )

    if score >= 80:
        score_value.config(
            fg="#39d353"
        )

    elif score >= 60:
        score_value.config(
            fg="#f2cc60"
        )

    else:
        score_value.config(
            fg="#ff6b6b"
        )

    # -----------------------------------------------------
    # SECURITY CHECKS
    # -----------------------------------------------------

    users_value.config(
        text=str(total_users)
    )

    root_value.config(
        text=root_accounts
    )

    processes_value.config(
        text=str(processes)
    )

    ports_value.config(
        text=str(ports)
    )

    # SSH
    ssh_value.config(
        text=ssh,
        fg="#39d353" if ssh == "INACTIVE" else "#f2cc60"
    )

    # Firewall
    firewall_value.config(
        text=firewall,
        fg="#39d353" if firewall == "ACTIVE" else "#ffcc00"
    )

    # Permissions
    permissions_value.config(
        text=permissions,
        fg="#39d353" if permissions == "OK" else "#ffcc00"
    )

    # -----------------------------------------------------
    # NETWORK INFORMATION
    # -----------------------------------------------------

    network_box.config(
        state="normal"
    )

    network_box.delete(
        "1.0",
        tk.END
    )

    network_box.insert(
        tk.END,
        network
    )

    network_box.config(
        state="disabled"
    )

    # -----------------------------------------------------
    # INTERNET STATUS
    # -----------------------------------------------------

    internet_value.config(
        text=internet,
        fg="#39d353" if internet == "CONNECTED" else "#ff6b6b"
    )

    # -----------------------------------------------------
    # STATUS
    # -----------------------------------------------------

    status_value.config(
        text="● AUDIT COMPLETED",
        fg="#39d353"
    )


# =========================================================
# MAIN WINDOW
# =========================================================


root = tk.Tk()
root.tk.call("tk", "scaling", 1.25)
root.title(
    "Linux Security Auditor"
)

# Fixed window size


WINDOW_WIDTH = 950
WINDOW_HEIGHT = 750

root.geometry(
    f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}"
)
# Prevent manual resizing
root.resizable(
    False,
    False
)

root.configure(
    bg="#0d1117"
)


# =========================================================
# HEADER
# =========================================================

header = tk.Frame(
    root,
    bg="#0d1117"
)

header.pack(
    fill="x",
    padx=30,
    pady=(15, 5)
)

tk.Label(
    header,
    text="🛡  LINUX SECURITY AUDITOR",
    bg="#0d1117",
    fg="#ffffff",
    font=("Arial", 23, "bold")
).pack(
    anchor="w"
)

tk.Label(
    header,
    text="Local Linux Security Assessment Tool",
    bg="#0d1117",
    fg="#8b949e",
    font=("Arial", 10)
).pack(
    anchor="w",
    pady=(2, 0)
)


# =========================================================
# SCORE CARD
# =========================================================

score_frame = tk.Frame(
    root,
    bg="#161b22",
    highlightbackground="#30363d",
    highlightthickness=1
)

score_frame.pack(
    fill="x",
    padx=30,
    pady=6
)

tk.Label(
    score_frame,
    text="SECURITY SCORE",
    bg="#161b22",
    fg="#8b949e",
    font=("Arial", 9, "bold")
).pack(
    pady=(7, 0)
)

score_value = tk.Label(
    score_frame,
    text="--/100",
    bg="#161b22",
    fg="#ffffff",
    font=("Arial", 27, "bold")
)

score_value.pack(
    pady=(0, 2)
)

tk.Label(
    score_frame,
    text="Based on implemented security checks",
    bg="#161b22",
    fg="#6e7681",
    font=("Arial", 8)
).pack(
    pady=(0, 7)
)


# =========================================================
# SYSTEM INFORMATION
# =========================================================

system_frame = tk.Frame(
    root,
    bg="#161b22"
)

system_frame.pack(
    fill="x",
    padx=30,
    pady=5
)

tk.Label(
    system_frame,
    text="SYSTEM INFORMATION",
    bg="#161b22",
    fg="#ffffff",
    font=("Arial", 13, "bold")
).grid(
    row=0,
    column=0,
    columnspan=3,
    sticky="w",
    padx=18,
    pady=(8, 4)
)


def create_system_item(row, column, title):

    tk.Label(
        system_frame,
        text=title,
        bg="#161b22",
        fg="#8b949e",
        font=("Arial", 8)
    ).grid(
        row=row,
        column=column,
        sticky="w",
        padx=18
    )

    value = tk.Label(
        system_frame,
        text="-",
        bg="#161b22",
        fg="#ffffff",
        font=("Arial", 9, "bold")
    )

    value.grid(
        row=row + 1,
        column=column,
        sticky="w",
        padx=18,
        pady=(0, 5)
    )

    return value


username_value = create_system_item(
    1, 0, "USERNAME"
)

hostname_value = create_system_item(
    1, 1, "HOSTNAME"
)

os_value = create_system_item(
    1, 2, "OPERATING SYSTEM"
)

kernel_value = create_system_item(
    3, 0, "KERNEL"
)

architecture_value = create_system_item(
    3, 1, "ARCHITECTURE"
)


# =========================================================
# SECURITY CHECKS
# =========================================================

checks_frame = tk.Frame(
    root,
    bg="#161b22"
)

checks_frame.pack(
    fill="x",
    padx=30,
    pady=6
)

tk.Label(
    checks_frame,
    text="SECURITY CHECKS",
    bg="#161b22",
    fg="#ffffff",
    font=("Arial", 13, "bold")
).grid(
    row=0,
    column=0,
    columnspan=3,
    sticky="w",
    padx=18,
    pady=(8, 4)
)


def create_security_item(row, column, title):

    tk.Label(
        checks_frame,
        text=title,
        bg="#161b22",
        fg="#8b949e",
        font=("Arial", 8)
    ).grid(
        row=row,
        column=column,
        sticky="w",
        padx=18
    )

    value = tk.Label(
        checks_frame,
        text="-",
        bg="#161b22",
        fg="#ffffff",
        font=("Arial", 9, "bold")
    )

    value.grid(
        row=row + 1,
        column=column,
        sticky="w",
        padx=18,
        pady=(0, 5)
    )

    return value


users_value = create_security_item(
    1, 0, "TOTAL USERS"
)

root_value = create_security_item(
    1, 1, "ROOT ACCOUNT"
)

processes_value = create_security_item(
    1, 2, "PROCESSES"
)

ports_value = create_security_item(
    3, 0, "LISTENING PORTS"
)

ssh_value = create_security_item(
    3, 1, "SSH"
)

firewall_value = create_security_item(
    3, 2, "FIREWALL"
)

permissions_value = create_security_item(
    5, 0, "FILE PERMISSIONS"
)

internet_value = create_security_item(
    5, 1, "INTERNET"
)


# =========================================================
# NETWORK INFORMATION
# =========================================================

network_frame = tk.Frame(
    root,
    bg="#161b22"
)

network_frame.pack(
    fill="x",
    padx=30,
    pady=5
)

tk.Label(
    network_frame,
    text="NETWORK INFORMATION",
    bg="#161b22",
    fg="#ffffff",
    font=("Arial", 12, "bold")
).pack(
    anchor="w",
    padx=18,
    pady=(8, 3)
)

network_box = tk.Text(
    network_frame,
    height=2,
    bg="#0d1117",
    fg="#c9d1d9",
    relief="solid",
    borderwidth=1,
    font=("Courier New", 8)
)

network_box.pack(
    fill="x",
    padx=18,
    pady=(0, 8)
)

network_box.config(
    state="disabled"
)


# =========================================================
# BOTTOM
# =========================================================

bottom = tk.Frame(
    root,
    bg="#0d1117"
)

bottom.pack(
    fill="x",
    padx=30,
    pady=(5, 10)
)

run_button = tk.Button(
    bottom,
    text="▶  RUN SECURITY AUDIT",
    command=run_audit,
    bg="#238636",
    fg="#ffffff",
    activebackground="#2ea043",
    activeforeground="#ffffff",
    font=("Arial", 10, "bold"),
    relief="flat",
    bd=0,
    padx=20,
    pady=8,
    cursor="hand2"
)

run_button.pack(
    side="left"
)

status_value = tk.Label(
    bottom,
    text="● READY",
    bg="#0d1117",
    fg="#8b949e",
    font=("Arial", 9, "bold")
)

status_value.pack(
    side="right"
)


# =========================================================
# START APPLICATION
# =========================================================

root.mainloop()
