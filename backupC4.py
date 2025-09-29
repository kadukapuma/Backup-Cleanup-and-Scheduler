import os
import sys
import time
import json
import glob
import subprocess
import tempfile
import tkinter as tk
from tkinter import messagebox, filedialog, ttk

APP_NAME = "backupCleanup"
CONFIG_FILE = os.path.join(os.environ["APPDATA"], APP_NAME, "cleanup_config.json")

# Ensure config directory exists
os.makedirs(os.path.dirname(CONFIG_FILE), exist_ok=True)

# Utility
def get_current_exe_path():
    if getattr(sys, 'frozen', False):  
        # Running as compiled .exe
        return sys.executable
    else:
        # Running as script
        return os.path.abspath(__file__)

# Cleanup Logic
def cleanup(folder, days):
    now = time.time()
    cutoff = now - (days * 86400)
    files_to_delete = []

    for pattern in ["*.rar", "*.zip"]:
        for file_path in glob.glob(os.path.join(folder, pattern)):
            if os.path.isfile(file_path) and os.path.getmtime(file_path) < cutoff:
                files_to_delete.append(file_path)

    if not files_to_delete:
        messagebox.showinfo("Cleanup Complete", "No old backups to delete.")
        return

    confirm = messagebox.askyesno(
        "Confirm Cleanup",
        f"This will delete {len(files_to_delete)} old backup(s) in:\n{folder}\n\nDo you want to continue?"
    )
    if not confirm:
        messagebox.showinfo("Cancelled", "Cleanup was cancelled.")
        return

    deleted_files = []
    for file_path in files_to_delete:
        try:
            os.remove(file_path)
            deleted_files.append(file_path)
        except Exception as e:
            print(f"Error deleting {file_path}: {e}")

    messagebox.showinfo("Cleanup Complete", f"Deleted {len(deleted_files)} old backup(s).")

# Config
def save_config(folder, days, schedule_time, frequency, exe_path):
    data = {
        "folder": folder,
        "days": days,
        "schedule_time": schedule_time,
        "frequency": frequency,
        "exe_path": exe_path
    }
    with open(CONFIG_FILE, "w") as f:
        json.dump(data, f)

def load_config():
    if os.path.exists(CONFIG_FILE):
        with open(CONFIG_FILE, "r") as f:
            return json.load(f)
    return None

# Scheduled Task Logic
def create_task(exe_path, task_name, schedule_time="09:00", frequency="DAILY"):
    schtasks_path = r"C:\Windows\System32\schtasks.exe"

    folder_path = os.path.dirname(exe_path)
    bat_file = os.path.join(tempfile.gettempdir(), f"run_task.bat")
    with open(bat_file, "w") as f:
        f.write(f'@echo off\ncd /d "{folder_path}"\nstart "" "{exe_path}"\n')

    task_name_quoted = f'"{task_name}"'
    bat_file_quoted = f'"{bat_file}"'

    freq = frequency.upper()
    if freq not in ["DAILY", "WEEKLY", "ONCE"]:
        freq = "DAILY"

    schtask_cmd = f'"{schtasks_path}" /Create /TN {task_name_quoted} /TR {bat_file_quoted} /SC {freq} /ST {schedule_time} /F /RL LIMITED'

    try:
        subprocess.run(schtask_cmd, shell=True, check=True)
        messagebox.showinfo("Success", f"Scheduled task '{task_name}' created successfully!")
    except subprocess.CalledProcessError as e:
        messagebox.showerror("Error", f"Failed to create scheduled task:\n{e}")

# GUI
def setup_gui():
    def browse_folder():
        folder = filedialog.askdirectory()
        if folder:
            folder_entry.delete(0, tk.END)
            folder_entry.insert(0, folder)

    def save_and_run():
        folder = folder_entry.get().strip()
        exe_path = get_current_exe_path()

        try:
            days = int(days_entry.get().strip())
        except ValueError:
            messagebox.showerror("Error", "Please enter a valid number of days.")
            return

        schedule_time = schedule_entry.get().strip()
        if not schedule_time:
            messagebox.showerror("Error", "Please enter a schedule time.")
            return

        frequency = frequency_var.get()
        if not os.path.isdir(folder):
            messagebox.showerror("Error", "Please select a valid folder.")
            return

        save_config(folder, days, schedule_time, frequency, exe_path)
        messagebox.showinfo("Saved", "Settings saved! Next time, cleanup will run automatically.")
        root.destroy()
        cleanup(folder, days)

        if messagebox.askyesno("Schedule", "Do you want to schedule automatic cleanup and run this app?"):
            create_task(exe_path=exe_path, task_name="BackupCleanupTask", schedule_time=schedule_time, frequency=frequency)

    root = tk.Tk()
    root.title("Backup Cleanup & Scheduler")
    root.geometry("500x320")

    tk.Label(root, text="Backup Folder:").pack(pady=5)
    folder_entry = tk.Entry(root, width=50)
    folder_entry.pack(pady=2)
    tk.Button(root, text="Browse", command=browse_folder).pack(pady=2)

    tk.Label(root, text="Days to Keep:").pack(pady=5)
    days_entry = tk.Entry(root, width=10)
    days_entry.insert(0, "7")
    days_entry.pack(pady=2)

    tk.Label(root, text="Schedule Time (HH:MM):").pack(pady=5)
    schedule_entry = tk.Entry(root, width=10)
    schedule_entry.insert(0, "09:00")
    schedule_entry.pack(pady=2)

    tk.Label(root, text="Frequency:").pack(pady=5)
    frequency_var = tk.StringVar(value="DAILY")
    frequency_combo = ttk.Combobox(root, textvariable=frequency_var, values=["DAILY", "WEEKLY", "ONCE"], state="readonly")
    frequency_combo.pack(pady=2)

    tk.Button(root, text="Save & Run Cleanup", command=save_and_run, bg="green", fg="white").pack(pady=15)

    root.mainloop()

# Main
if __name__ == "__main__":
    config = load_config()
    if config:
        cleanup(config["folder"], config["days"])
    else:
        setup_gui()
