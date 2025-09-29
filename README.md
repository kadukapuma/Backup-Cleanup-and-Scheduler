🗂️ BackupCleanup – Automated Backup Cleaner & Scheduler

  BackupCleanup is a lightweight Windows application built with Python and Tkinter that helps you automatically clean up old backup files (.zip / .rar) from a selected folder.
  
  It comes with a simple GUI to configure cleanup settings and integrates with Windows Task Scheduler to run automatically at your chosen time.

✨ Features

  ✅ Delete old backups – Removes .zip and .rar files older than X days.
  
  ✅ User-friendly GUI – Configure cleanup folder, retention days, schedule time, and frequency.
  
  ✅ Windows Task Scheduler integration – Automatically creates scheduled tasks to run cleanup at specific times (Daily, Weekly, or Once).
  
  ✅ Config persistence – Saves settings to a JSON config file in %APPDATA%.
  
  ✅ Portable – Can be run as a Python script or compiled into an .exe.

⚙️ How It Works

  Select a folder containing your backups.
  
  Set how many days to keep files.
  
  Choose a cleanup schedule (time + frequency).
  
  Save & run → Old backups are removed, and future cleanups can be automated.

📦 Tech Stack

  Python 
  
  Tkinter (GUI)
  
  subprocess & schtasks.exe (Windows Task Scheduler)
  
  JSON (Config persistence)

🚀 Usage

  Run backupC4.exe.
  
  Configure settings in the GUI.
  
  Run cleanup manually or schedule it.
