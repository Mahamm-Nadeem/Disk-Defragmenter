Visual Disk Defragmenter & Space Analyzer Simulation
Introduction

The Visual Disk Defragmenter & Space Analyzer Simulation is a graphical Operating System project that demonstrates how disk storage works internally. It shows how files are allocated in disk blocks, how fragmentation occurs when files are stored non-contiguously, and how defragmentation reorganizes storage to improve performance.

The system provides a real-time visual representation of disk blocks along with performance analysis such as fragmentation percentage, disk usage, free space distribution, and seek time simulation.

Features
Disk block visualization with used and free memory blocks
Random file allocation simulation
Automatic fragmentation detection
File deletion and dynamic space update
Defragmentation simulation with animation
Disk usage analysis (percentage-based)
Largest file identification
Free space cluster analysis
Before and after comparison of disk state
Real-time performance dashboard
Software Dependencies
Python 3.x
Tkinter (GUI library, pre-installed with Python)
Random module (standard library)
Copy module (standard library)

No external frameworks or third-party libraries are required.

How to Compile and Run
Option 1: Direct Execution
Save the project file as main.py
Open terminal or command prompt
Run the following command:
python main.py
The GUI window will open and the simulation will start.
Option 2: Using IDE
Open the project in VS Code or PyCharm
Load the Python file
Click Run
The graphical interface will launch automatically
Usage Instructions
1. Initialize Disk
Enter disk capacity (number of blocks)
Click “Initialize Disk”
The system resets the storage
2. Add Files
Enter file name
Enter file size (in blocks)
Click “Allocate File”
File is stored randomly in disk blocks
3. Delete Files
Select file from dropdown
Click “Purge File”
File blocks are freed
4. Analyze Disk

The dashboard shows:

Fragmentation percentage
Disk usage
Largest file
Seek time
Free space clusters
5. Defragmentation
Click “Start Defragmentation”
System rearranges fragmented files into contiguous blocks
Animation shows movement step-by-step
6. Before and After Comparison
Displays disk state before defragmentation
Shows optimized disk after defragmentation
Compares performance improvement
Computer Simulation

The system simulates a virtual disk environment where:

Disk is represented as an array of blocks
Files occupy multiple blocks depending on size
Random allocation creates fragmentation
Metrics are calculated in real time
Defragmentation reorganizes memory into continuous blocks
Seek time is simulated based on block distance

This provides a realistic representation of how operating systems manage disk storage.

Project Structure

The project is divided into the following components:

1. DiskSimulatorEngine

Handles all backend logic including:

Disk creation and initialization
File allocation and deletion
Fragmentation detection
Disk usage calculation
Seek time simulation
Free space analysis
2. DiskSimulatorUI

Handles the graphical interface including:

Disk block visualization
User input controls
Dashboard statistics
File management system
Fragmentation display
Defragmentation animation
3. Visualization System

Responsible for:

Drawing disk blocks on canvas
Color coding files
Updating real-time changes
Displaying free and used space
4. Defragmentation Module

Handles:

Reorganization of disk blocks
Step-by-step animation
Conversion of fragmented storage into contiguous memory
Updating system state after completion
5. Reporting System

Generates:

Before and after comparison of disk state
Performance improvement metrics
Fragmentation and seek time analysis