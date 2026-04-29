import os
from datetime import datetime

DB_NAME = "clinic_system"
DB_USER = "root"

BACKUP_DIR = "backups"

if not os.path.exists(BACKUP_DIR):
    os.makedirs(BACKUP_DIR)

date = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
filename = f"{BACKUP_DIR}/backup_{date}.sql"

command = f'"C:\\xampp\\mysql\\bin\\mysqldump.exe" -u {DB_USER} {DB_NAME} > {filename}'

result = os.system(command)

if result == 0:
    print("Backup done ✅")
else:
    print("Backup failed ❌")

    for file in os.listdir("backups"):
    path = os.path.join("backups", file)
    if os.stat(path).st_mtime < time.time() - 7 * 86400:
        os.remove(path)