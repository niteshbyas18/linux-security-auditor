# Linux Security Auditor

A Python-based Linux security auditing tool with a graphical user interface (GUI). It performs basic security and system checks and presents the results in a simple and readable format.

## Features

- SSH service status check
- Firewall status check
- Network information
- Internet connectivity check
- Basic Linux security checks
- Security score
- Graphical interface using Tkinter
- Audit results displayed in an easy-to-understand format

## Technologies Used

- Python 3
- Tkinter
- Linux
- Linux system commands

## Project Structure

```text
linux-security-auditor/
├── app.py
├── auditor.py
├── gui.py
├── screenshots/
├── reports/
├── README.md
└── .gitignore


How to Run

Open the project directory:

cd linux-security-auditor

Run the application:

python3 app.py

How It Works

The application collects security-related information from the Linux system and performs predefined security checks.

The results are presented through the graphical interface along with an overall security score.

Screenshots

![Main Interface](screenshots/main-interface.png)

![Audit Results](screenshots/audit-result.png)

Purpose

This project was developed as a cybersecurity learning project to gain practical experience with Linux security auditing, system information gathering, security checks, and Python GUI development.

Disclaimer

This tool is intended for educational and security-auditing purposes on systems that you own or are authorized to test.


