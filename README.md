# Visual Disk Defragmenter & Space Analyzer Simulation

An interactive, graphical operating systems simulation built with Python and Tkinter. This application provides a real-time visual representation of disk block allocation, demonstrates how storage fragmentation occurs over time, and animates the compaction process used by operating systems to optimize storage performance.

Developed as a course project by **Group P**.

# Features

Real-Time Block Mapping: A dynamic canvas visualization that reflects the disk state, mapping each block to its assigned file or marking it as free space.

Randomized Allocation: Simulates real-world file distribution by randomly assigning block indexes, naturally inducing disk fragmentation over time.

Live Performance Dashboard: Instantly tracks and updates critical storage metrics

Fragmentation Ratio: Percentage of files broken into non-contiguous blocks.

Contiguity Score: Overall optimization health index of the disk array.

Simulated Seek Time: Calculated head-movement overhead based on block distance.

Free Space Clusters: Statistical count and average size of contiguous free blocks.

Disk Usage & File Analysis: Live tracking of disk capacity and largest file discovery.

Animated Compaction Engine: Visually tracks individual block movements step-by-step during defragmentation, shifting all files into contiguous order at the front of the disk.

Analytical Post-Defrag Reporting: Spawns a side-by-side modal displaying the "Before vs. After" disk states alongside delta metrics for fragmentation and head seek times.


# System Architecture

The project follows a decoupled, modular design separating backend simulation logic from the presentation layer:

DiskSimulatorEngine: Manages the underlying disk array state, file index registries, allocation routines, and geometric analysis calculations.
DiskSimulatorUI: Implements a modern dark-themed graphical presentation utilizing Tkinter layout management, customized widgets, and live configuration sidebars.
Visualization System: Orchestrates the grid rendering on the Tkinter canvas, managing procedural object drawing, string truncation labeling, and color pallet allocation.
Defragmentation Module: Computes the translation steps required to consolidate space, records state snapshots, and exposes an asynchronous clock loop for visual execution.


# Tech Stack & Dependencies

Language: Python 3.x 
GUI Framework: Tkinter (Standard Library) 
State & Data Utilities: `random`, `copy` 

*No external third-party frameworks or pip packages are required to run this repository.* 


#  Getting Started

## Prerequisites

Ensure Python 3 is installed on your local system.

# Running the Application

1. Clone this repository or copy the code file locally as `disk_simulator.py`.
2. Open your terminal or preferred IDE inside the project directory.


3. Execute the script directly using Python:



```bash
python disk_simulator.py

```

---

##  How To Use

1. 
Initialize Storage: Enter your target block count in the **Disk Setup** layout and initialize.


2. 
Allocate Files: Provide a string descriptor name and block size requirements under the **File Manager** to seed files onto the disk map.


3. 
Induce Fragmentation: Select various files from the dropdown menu and utilize the **Purge File** action to simulate real-world deletion routines that leave gaps in storage memory.


4. 
Optimize: Click **Start Defragmentation** to initiate the live-animated rearrangement routine and view the final comparative evaluation report.
