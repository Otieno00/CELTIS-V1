import os
import sys
import datetime
import tkinter as tk
from tkinter import messagebox

# --- 30-DAY TRIAL CHECKER ---
def check_trial():
    # This saves a file in the user's hidden AppData folder so they don't see it
    appdata = os.getenv('APPDATA')
    trial_file = os.path.join(appdata, "CELTIS_trial.txt")
    
    if not os.path.exists(trial_file):
        # First time opening: save today's date
        with open(trial_file, 'w') as f:
            f.write(str(datetime.date.today()))
    else:
        # It's not the first time. Let's check the date.
        with open(trial_file, 'r') as f:
            start_date_str = f.read().strip()
            start_date = datetime.datetime.strptime(start_date_str, "%Y-%m-%d").date()
            days_passed = (datetime.date.today() - start_date).days
            
            if days_passed > 30:
                # If more than 30 days, show error and close app
                root = tk.Tk()
                root.withdraw() # Hide the main window
                messagebox.showerror("Trial Expired", "Your 30-day trial of CELTIS has expired.\nPlease contact the developer to purchase a license.")
                sys.exit()

# Run the check before opening the app
check_trial()
# ----------------------------

from celtis.main import main

if __name__ == "__main__":
    main()