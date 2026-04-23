import os
log_path = 'logs/str_reminder.log'
if not os.path.exists(log_path):
    print("Log file not found!")
else:
    try:
        with open(log_path, 'r', encoding='utf-8', errors='ignore') as f:
            lines = f.readlines()
            for line in lines[-50:]:
                print(line, end='')
    except Exception as e:
        print("Error reading log:", e)
