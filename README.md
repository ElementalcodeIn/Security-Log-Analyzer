# USB System Scanner - Simple Python Version

A simple, portable cybersecurity monitoring tool built with Python and Tkinter for basic system scanning and monitoring on Windows systems.

## Features

### Core Monitoring Capabilities
- **Process Monitoring**: List all running processes with PID, name, memory usage, and CPU usage
- **File System Monitoring**: Scan for recent file changes in key directories (Downloads, Desktop, Documents)
- **Network Monitoring**: Display active network connections with local/remote addresses and PIDs
- **System Information**: Show CPU, memory, disk usage, and boot time

### User Interface
- **Simple GUI**: Clean Tkinter interface with start/stop controls
- **Real-time Results**: Live display of scan results in scrollable text area
- **Progress Indication**: Visual feedback during scanning operations
- **Status Updates**: Clear status messages and color-coded indicators

### Data Export
- **CSV Export**: Save scan results to CSV format for analysis
- **Structured Data**: Organized output with separate sections for each scan type
- **Timestamp**: All exports include scan date and time

### Portable Design
- **Single Directory**: All files contained in one folder
- **Minimal Dependencies**: Only requires Python 3.8+ and psutil
- **No Installation**: Can be run directly from USB drive

## Requirements

- **Python**: 3.8 or higher
- **Operating System**: Windows (primary target)
- **Dependencies**: psutil (automatically installed)

## Installation

1. **Clone or Download** the project files to your desired location (USB drive, local folder, etc.)

2. **Install Dependencies**:
   ```powershell
   pip install -r requirements.txt
   ```

3. **Run the Application**:
   ```powershell
   python main.py
   ```

## Project Structure

```
usb_scanner/
├── main.py           # Main GUI application entry point
├── scanner.py        # Core scanning functions and system monitoring
├── requirements.txt  # Python dependencies (psutil)
└── README.md        # This documentation file
```

## Usage Instructions

### Starting the Application
1. Navigate to the `usb_scanner` directory
2. Run `python main.py`
3. The GUI window will open with the title "USB System Scanner"

### Performing a Scan
1. Click the **"Start Scan"** button to begin system monitoring
2. The application will collect data about:
   - Currently running processes
   - Recent files (modified in last 24 hours)
   - Active network connections
   - Basic system information
3. Results will be displayed in the main text area
4. Use **"Stop Scan"** to halt the process if needed

### Viewing Results
The scan results are organized into sections:

- **System Information**: CPU count, usage, memory, disk space, boot time
- **Top Processes**: Processes sorted by memory usage (top 10)
- **Recent Files**: Recently modified files with timestamps (last 10)
- **Network Connections**: Active TCP connections (first 10)

### Exporting Data
1. After completing a scan, click **"Export to CSV"**
2. Choose a location and filename for the export
3. The CSV file will contain all scan data in structured format
4. Open with Excel, Google Sheets, or any CSV viewer

### Additional Controls
- **Clear Results**: Clear the display area for a fresh start
- **Status Bar**: Shows current operation status and progress

## Technical Details

### Core Components

#### SystemScanner Class (`scanner.py`)
- `get_running_processes()`: Retrieves process information using psutil
- `scan_recent_files()`: Walks through key directories looking for recent files
- `get_network_connections()`: Lists active network connections
- `get_system_info()`: Collects CPU, memory, and disk statistics
- `perform_full_scan()`: Orchestrates complete system scan
- `format_results_for_display()`: Formats data for GUI display

#### USBScannerGUI Class (`main.py`)
- Tkinter-based user interface with modern styling
- Threaded scanning to prevent GUI freezing
- Real-time status updates and progress indication
- CSV export functionality with error handling

### Security Considerations
- **Read-Only Operations**: Scanner only reads system information, no modifications
- **Local Processing**: All data stays on local machine, no network transmission
- **Error Handling**: Graceful handling of access denied and permission errors
- **Resource Monitoring**: Tracks system resource usage during scanning

### Performance Notes
- **Single-Threaded**: Simple architecture for reliability
- **Memory Efficient**: Processes data in chunks, doesn't store large datasets
- **Quick Scans**: Typical scan completes in 5-15 seconds
- **Minimal Impact**: Low CPU and memory footprint during operation

## Troubleshooting

### Common Issues

**"Module not found" error**:
- Ensure psutil is installed: `pip install psutil`
- Check Python version: `python --version` (requires 3.8+)

**"Access denied" messages**:
- Some processes may be protected by Windows
- Scanner will skip inaccessible items and continue
- Run as administrator for more complete results (optional)

**GUI doesn't respond**:
- Scanning runs in background thread, please wait
- Use "Stop Scan" button if needed
- Close and restart application if unresponsive

**Export fails**:
- Ensure you have write permissions to selected folder
- Check available disk space
- Try exporting to a different location

### Getting Help
- Check Windows Event Viewer for system-level errors
- Ensure antivirus software isn't blocking the scanner
- Try running from command prompt to see error messages

## Development Notes

### Extending Functionality
The scanner is designed to be easily extensible:

- Add new scan types by implementing methods in `SystemScanner`
- Modify GUI layout in `USBScannerGUI.create_widgets()`
- Add new export formats in the export methods
- Implement additional filters or data processing

### Code Structure
- **Separation of Concerns**: GUI and scanning logic are separate
- **Error Handling**: Try/catch blocks prevent crashes
- **Threading**: GUI remains responsive during scans
- **Modular Design**: Easy to add new features or modify existing ones

## License

This project is provided as-is for educational and cybersecurity monitoring purposes. Use responsibly and in accordance with your organization's policies.

## Version History

- **v1.0**: Initial release with basic scanning and GUI functionality
  - Process monitoring
  - File system scanning
  - Network connection monitoring  
  - CSV export
  - Simple Tkinter GUI

---

**Note**: This tool is designed for legitimate cybersecurity monitoring and system administration purposes. Always ensure you have proper authorization before monitoring systems.