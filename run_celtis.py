import os
import sys
import datetime
import tkinter as tk
from tkinter import messagebox

def check_trial():
    appdata = os.getenv('APPDATA')
    trial_file = os.path.join(appdata, "CELTIS_trial.txt")
    
    if not os.path.exists(trial_file):
        with open(trial_file, 'w') as f:
            f.write(str(datetime.date.today()))
    else:
        with open(trial_file, 'r') as f:
            start_date_str = f.read().strip()
            start_date = datetime.datetime.strptime(start_date_str, "%Y-%m-%d").date()
            days_passed = (datetime.date.today() - start_date).days
            
            if days_passed > 30:
                root = tk.Tk()
                root.withdraw() 
                messagebox.showerror("Trial Expired", "Your 30-day trial of CELTIS has expired.\nPlease contact the developer to purchase a license.")
                sys.exit()

check_trial()

from celtis.main import main

if __name__ == "__main__":
    main()
