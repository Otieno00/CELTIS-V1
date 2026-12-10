CELTIS - Civil Engineering Laboratory Tests Information System
CELTIS is a desktop application designed to streamline and digitize civil engineering laboratory testing processes. Built with Python and Tkinter, it provides a centralized interface for recording, calculating, and visualizing test data across various disciplines including Soil Mechanics, Concrete, and Asphalt testing.

 Features
Multi-Discipline Tabs: Dedicated workspaces for Soil Tests, Concrete Tests, Asphalt Tests, and Aggregate Tests.
Automated Calculations: Built-in mathematical models for complex tests, including:
Soil tests
Aggregates tests
Asphalt tests
concrete

Dynamic Charting: Generates real-time graphs (e.g., Stabilization Test Results, PSD charts) using Matplotlib.
Local Data Logging: Saves test records securely to a local database/JSON storage so you never lose your data between sessions.
User-Friendly Interface: Clean, tabular data entry with instant recalculation and error handling.
 Prerequisites
Before running this application, ensure you have the following installed:
Python 3.8+ (Tested up to 3.11)
Pip (Python package installer)

Installation & Setup

bash
# Windows
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# macOS/Linux
python3 -m venv .venv
source .venv/bin/activate
Install required dependencies:
(Note: Update this list based on your actual imports. Based on your code, you likely need these:)
bash
pip install matplotlib numpy
(Tkinter is usually included with standard Python installations, but if you are on Linux, you may need to run sudo apt-get install python3-tk)

Usage
Run the main application script:
bash
python run_celtis.py
Use the top navigation bar to switch between different testing modules (Concrete, Soil, Asphalt, etc.).
Enter your raw laboratory data into the input fields.
Click " Calculate All" to process the data and view the results in the summary table and chart.
Click " Save to Log" to store the current test record.
Project Structure
CELTIS/
├── celtis/                 # Main application package
│   ├── app.py              # Main Tkinter application window
│   ├── main.py             # Entry point logic
│   ├── ui/                 # Base UI components and themes
│   └── tests/              # Individual test modules (soil_tabs.py, etc.)
├── run_celtis.py           # Launcher script
├── test_db.py              # Database testing script
├── .gitignore              # Git ignore file
└── README.md               # Project documentation

Contributing
Contributions, issues, and feature requests are welcome! Feel free to check the issues page.

👤 Author
Cyril (Otieno00)

GitHub: @Cyril540




📂 Project Structure
