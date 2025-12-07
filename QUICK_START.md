# USB System Scanner - Quick Start Guide

## How to Run the Scanner

### Method 1: Python Command (Recommended)
```powershell
# Navigate to the scanner directory
cd "p:\playground\projects\project_second_try\usb_scanner"

# Run the scanner
python main.py
```

### Method 2: Using the Batch File
Double-click `run_scanner.bat` or run from command prompt:
```cmd
run_scanner.bat
```

### Method 3: Using PowerShell Script
```powershell
.\run_scanner.ps1
```

## What You'll See

1. **Main Window**: The GUI opens with the title "USB System Scanner"
2. **Welcome Message**: Instructions and feature overview
3. **Control Buttons**: Start Scan, Stop Scan, Export to CSV, Clear Results
4. **Status Bar**: Shows current operation status

## How to Use

### Step 1: Start a Scan
- Click the **"Start Scan"** button
- Watch the progress bar animate
- Wait for scan completion (usually 5-15 seconds)

### Step 2: Review Results
The scan will show:
- **System Information**: CPU, memory, disk usage
- **Top Processes**: Running programs sorted by memory usage
- **Recent Files**: Files modified in last 24 hours
- **Network Connections**: Active TCP connections

### Step 3: Export Data (Optional)
- Click **"Export to CSV"** after a scan
- Choose where to save the file
- Open in Excel or any spreadsheet program

## Sample Output

```
=== SYSTEM INFORMATION ===
CPU Count: 8
CPU Usage: 15.2%
Memory: 45.3% used (7.2 GB / 16.0 GB)
Disk Usage: 67.8%
Boot Time: 2025-09-25 08:30:15

=== TOP PROCESSES (by memory) ===
PID: 1234 | chrome.exe | Memory: 245.6 MB
PID: 5678 | firefox.exe | Memory: 189.3 MB
PID: 9012 | code.exe | Memory: 156.7 MB
...

=== RECENT FILES (last 10) ===
document.pdf | 2025-09-25 14:30:22 | 1024.5 KB
image.jpg | 2025-09-25 13:45:10 | 2048.0 KB
...

=== ACTIVE NETWORK CONNECTIONS (first 10) ===
192.168.1.100:54321 -> 142.250.185.142:443 | PID: 1234
10.0.0.5:49152 -> 52.96.91.50:443 | PID: 5678
...
```

## Troubleshooting

### Common Issues:
- **"psutil not found"**: Run `pip install psutil`
- **GUI doesn't open**: Check Python version (need 3.8+)
- **Access denied errors**: Some processes are protected, this is normal
- **Empty results**: Try running as administrator for more complete scan

### Performance Tips:
- Scanner uses minimal resources
- Typical scan takes 5-15 seconds
- Can run from USB drive
- No internet connection required

## Security Notes

- **Read-only operations**: Scanner doesn't modify anything
- **Local processing**: No data sent over network
- **Safe to use**: Only reads publicly available system information
- **Portable**: Can run from removable media

## Next Steps

1. **Regular Monitoring**: Run scans periodically to monitor system health
2. **Baseline Creation**: Export initial scan as baseline for comparison
3. **Anomaly Detection**: Look for unusual processes or connections
4. **Documentation**: Keep scan logs for security audit trails

---

*For technical details and full documentation, see README.md*