import os
import platform
import getpass
import time

print("=" * 45)
print("		LINUX SECURITY AUDITOR")
print("=" * 45)

print("\nSYSTEM INFORMATION")
print("-" * 45)

print("Username		:", getpass.getuser())
print("Hostname		:", platform.node())
print("Operating System :", platform.system())
print("Kernel Version	:", platform.release())
print("Architechture	:", platform.machine())

uptime_seconds = time.time() - os.stat("/proc/1").st_ctime
uptime_hours = uptime_seconds / 3600

print("Uptime (approx) :", round(uptime_hours, 2), "hours")

print("-" * 45)
print("[✓] System information collected")

print("\n")
print("=" * 45)
print("          USER SECURITY AUDIT")
print("=" * 45)

current_user = getpass.getuser()

print("\nCurrent User       :", current_user)

# Read Linux user database
with open("/etc/passwd", "r") as file:
    users = file.readlines()

user_count = len(users)

print("Total Users        :", user_count)

print("\nUSER ACCOUNTS")
print("-" * 45)

for user in users:
    username = user.split(":")[0]
    uid = user.split(":")[2]

    if uid == "0":
        print("[ROOT] ", username)
    else:
        print("[USER] ", username)

print("\nROOT ACCOUNT CHECK")
print("-" * 45)


root_found = False

for user in users:
    fields = user.strip().split(":")

    username = fields[0]
    uid = fields[2]

    if uid == "0":
        root_found = True
        print("[!] Root-level account:", username)

if root_found:
    print("[!] Root account detected")
else:
    print("[✓] No root account found")

print("-" * 45)
print("[✓] User security audit completed")

import subprocess


print("\n")
print("=" * 45)
print("        PROCESS & SERVICE AUDIT")
print("=" * 45)

print("\nRUNNING PROCESSES")
print("-" * 45)

process_result = subprocess.run(
    ["ps", "-eo", "pid,comm"],
    capture_output=True,
    text=True
)

process_lines = process_result.stdout.strip().split("\n")

print("PID      PROCESS")

for process in process_lines[1:16]:
    print(process)

total_processes = len(process_lines) - 1

print("\nTotal Running Processes :", total_processes)


print("\nSERVICES")
print("-" * 45)

ssh_result = subprocess.run(
    ["systemctl", "is-active", "ssh"],
    capture_output=True,
    text=True
)

ssh_status = ssh_result.stdout.strip()

print("SSH Service :", ssh_status.upper())

print("-" * 45)
print("[✓] Process audit completed")
print("[✓] Service audit completed")

print("\n")
print("=" * 45)
print("          NETWORK SECURITY AUDIT")
print("=" * 45)

print("\nNETWORK INTERFACES")
print("-" * 45)

network_result = subprocess.run(
    ["ip", "-br", "addr"],
    capture_output=True,
    text=True
)

print(network_result.stdout)

print("DEFAULT GATEWAY")
print("-" * 45)

route_result = subprocess.run(
    ["ip", "route"],
    capture_output=True,
    text=True
)

routes = route_result.stdout.splitlines()

for route in routes:
    if route.startswith("default"):
        print(route)


print("\nLISTENING PORTS")
print("-" * 45)

ports_result = subprocess.run(
    ["ss", "-tuln"],
    capture_output=True,
    text=True
)

print(ports_result.stdout)


print("ACTIVE CONNECTIONS")
print("-" * 45)

connections_result = subprocess.run(
    ["ss", "-tun"],
    capture_output=True,
    text=True
)

print(connections_result.stdout)

print("-" * 45)
print("[✓] Network audit completed")

print("\n")
print("=" * 45)
print("        FILE PERMISSION AUDIT")
print("=" * 45)

print("\nPROJECT FILES")
print("-" * 45)

permission_result = subprocess.run(
    ["find", ".", "-maxdepth", "1", "-type", "f", "-printf", "%M %p\n"],
    capture_output=True,
    text=True
)

print(permission_result.stdout)

print("PERMISSION CHECK")
print("-" * 45)

if "rwxrwxrwx" in permission_result.stdout:
    print("[!] WARNING: World-writable/executable file detected")
else:
    print("[✓] No obvious 777 permission detected")

print("-" * 45)
print("[✓] File permission audit completed")

print("\n")
print("=" * 45)
print("     SECURITY CONFIGURATION AUDIT")
print("=" * 45)

print("\nFIREWALL")
print("-" * 45)

firewall_result = subprocess.run(
    ["sudo", "ufw", "status"],
    capture_output=True,
    text=True
)

firewall_output = firewall_result.stdout.strip()

if "Status: active" in firewall_output:
    print("UFW Status : ACTIVE")
    firewall_active = True
else:
    print("UFW Status : INACTIVE")
    firewall_active = False


print("\nSSH")
print("-" * 45)

ssh_result = subprocess.run(
    ["systemctl", "is-active", "ssh"],
    capture_output=True,
    text=True
)

ssh_status = ssh_result.stdout.strip()

print("SSH Status :", ssh_status.upper())


print("\nSECURITY SUMMARY")
print("-" * 45)

if firewall_active:
    print("[✓] Firewall is active")
else:
    print("[!] Firewall is inactive")

if ssh_status == "active":
    print("[!] SSH service is active")
else:
    print("[✓] SSH service is inactive")

print("-" * 45)
print("[✓] Security configuration audit completed")
