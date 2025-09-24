
import datetime
import time
import os
import winsound  # For beep (Windows only)
import pygame    # For custom sound
from plyer import notification

# ==============================
# Global Settings
# ==============================
REMINDER_FILE = "reminders.txt"
LOG_FILE = "reminder_log.txt"
SOUND_MODE = "beep"   # Default sound mode
SOUND_FILE = None     # Custom sound file (if chosen)

# ==============================
# Initialize Pygame Mixer
# ==============================
try:
    pygame.mixer.init()
except Exception as e:
    print(f"⚠️ Could not initialize sound system: {e}")

# ==============================
# Ensure log file exists
# ==============================
if not os.path.exists(LOG_FILE):
    with open(LOG_FILE, "w") as f:
        f.write("Medicine Reminder Log Started\n\n")



# ==============================
# File Handling
# ==============================
def load_reminders():
    reminders = {}
    if os.path.exists(REMINDER_FILE):
        with open(REMINDER_FILE, "r") as file:
            for line in file:
                try:
                    med, remind_time, daily = line.strip().split("|")
                    reminders[med] = (remind_time, daily == "True")
                except ValueError:
                    continue
    return reminders

def save_reminders(reminders):
    with open(REMINDER_FILE, "w") as file:
        for med, (remind_time, daily) in reminders.items():
            file.write(f"{med}|{remind_time}|{daily}\n")

# ==============================
# Reminder Functions
# ==============================
def add_reminder(reminders):
    while True:
        med = input("Enter medicine name: ").strip()
        if not med:
            print("⚠️ Medicine name cannot be empty.")
            continue
        if med in reminders:
            print("⚠️ This medicine already exists. Try another name.")
            continue

        time_input = input("Enter time (hh:mm AM/PM): ").strip()
        try:
            remind_time = datetime.datetime.strptime(time_input, "%I:%M %p").strftime("%I:%M %p")
        except ValueError:
            print("⚠️ Invalid time format! Example: 06:30 PM")
            continue

        daily_choice = input("Repeat daily? (y/n): ").strip().lower()
        daily = (daily_choice == "y")

        reminders[med] = (remind_time, daily)
        save_reminders(reminders)
        print(f"✅ Reminder added: {med} at {remind_time} (Daily: {daily})")

        again = input("Do you want to add another reminder? (y/n): ").strip().lower()
        if again != "y":
            break

def view_reminders(reminders):
    if not reminders:
        print("\n📭 No reminders saved.\n")
    else:
        print("\n📋 Current Reminders:")
        for med, (remind_time, daily) in reminders.items():
            print(f" - {med}: {remind_time}  |  Daily: {daily}")
        print()

def delete_reminder(reminders):
    if not reminders:
        print("\n📭 No reminders to delete.\n")
        return

    view_reminders(reminders)
    med = input("Enter the medicine name to delete: ").strip()

    if med in reminders:
        del reminders[med]
        save_reminders(reminders)
        print(f"🗑️ Reminder for '{med}' deleted.")
    else:
        print("⚠️ Reminder not found.")

def edit_reminder(reminders):
    if not reminders:
        print("\n📭 No reminders to edit.\n")
        return

    view_reminders(reminders)
    med = input("Enter the medicine name to edit: ").strip()

    if med in reminders:
        time_input = input("Enter new time (hh:mm AM/PM): ").strip()
        try:
            remind_time = datetime.datetime.strptime(time_input, "%I:%M %p").strftime("%I:%M %p")
        except ValueError:
            print("⚠️ Invalid time format! Example: 06:30 PM")
            return

        daily_choice = input("Repeat daily? (y/n): ").strip().lower()
        daily = (daily_choice == "y")

        reminders[med] = (remind_time, daily)
        save_reminders(reminders)
        print(f"✏️ Reminder updated: {med} at {remind_time} (Daily: {daily})")
    else:
        print("⚠️ Reminder not found.")

# ==============================
# Sound Functions
# ==============================
def play_sound():
    if SOUND_MODE == "beep":
        for _ in range(3):  # 3 beeps
            winsound.Beep(1000, 500)  # frequency=1000Hz, duration=500ms
            time.sleep(0.2)

    elif SOUND_MODE == "file" and SOUND_FILE:
        try:
            pygame.mixer.music.load(SOUND_FILE)
            pygame.mixer.music.play()
        except Exception as e:
            print(f"⚠️ Could not play sound file: {e}")

def stop_sound():
    if pygame.mixer.get_init() and pygame.mixer.music.get_busy():
        pygame.mixer.music.stop()
        print("⏹️  Sound stopped.")
    else:
        print("ℹ️ No sound is playing.")

def choose_sound():
    global SOUND_MODE, SOUND_FILE
    print("\n🎵 Choose Sound Mode:")
    print("1. Default Beep")
    print("2. Custom Sound File (.mp3 or .wav)")
    choice = input("Enter choice: ").strip()

    if choice == "1":
        SOUND_MODE = "beep"
        SOUND_FILE = None
        print("🔔 Sound mode set to Beep.")
    elif choice == "2":
        file_name = input("Enter full path or file name of sound: ").strip()
        if os.path.isfile(file_name):
            SOUND_MODE = "file"
            SOUND_FILE = file_name
            print(f"🎶 Sound mode set to Custom File: {file_name}")
        else:
            print("⚠️ File not found. Falling back to Beep mode.")
            SOUND_MODE = "beep"
    else:
        print("⚠️ Invalid choice. Defaulting to Beep mode.")
        SOUND_MODE = "beep"

def test_sound():
    print("\n🔊 Testing sound now...")
    play_sound()
    print("✅ Sound test completed.\n")

# ==============================
# Reminder System + Logging
# ==============================
def log_reminder(med, remind_time, status):
    with open(LOG_FILE, "a") as log:
        log.write(
            f"[{datetime.datetime.now().strftime('%Y-%m-%d %I:%M %p')}] "
            f"{med} at {remind_time} -> {status}\n"
        )

def start_reminder_system(reminders):
    if not reminders:
        print("\n📭 No reminders to start.\n")
        return

    last_triggered = {}

    print("\n⏳ Reminder system started... (Press Ctrl+C to stop system)\n")
    try:
        while reminders:
            now = datetime.datetime.now().strftime("%I:%M %p")

            for med, (remind_time, daily) in list(reminders.items()):
                if now == remind_time and last_triggered.get(med) != now:
                    print(f"\n🔔 Reminder: Take {med} at {remind_time}\n")
                    notification.notify(
                        title="💊 Medicine Reminder",
                        message=f"Time to take {med} ({remind_time})",
                        timeout=10
                    )

                    play_sound()
                    input("Press ENTER to stop the alarm... ")
                    stop_sound()

                    taken = input("Did you take the medicine? (y/n): ").strip().lower()
                    status = "Taken" if taken == "y" else "Missed"
                    log_reminder(med, remind_time, status)

                    last_triggered[med] = now

                    if not daily:
                        del reminders[med]
                        save_reminders(reminders)

            time.sleep(30)

        print("\n✅ All reminders completed. Returning to menu...\n")

    except KeyboardInterrupt:
        print("\n⏹️ Reminder system stopped by user.\n")

# ==============================
# Reminder Log Viewer
# ==============================
def view_log():
    if not os.path.exists(LOG_FILE) or os.stat(LOG_FILE).st_size == 0:
        print("\n📭 No reminder history found.\n")
        return

    print("\n📒 Reminder History:")
    with open(LOG_FILE, "r") as f:
        for line in f:
            print(" -", line.strip())
    print()

# ==============================
# Main Menu
# ==============================
def main():
    reminders = load_reminders()

    while True:
        print("====== Medicine Reminder App ======")
        print("1. View Reminders")
        print("2. Add Reminder")
        print("3. Delete Reminder")
        print("4. Edit Reminder")
        print("5. Start Reminder System")
        print("6. Choose Sound")
        print("7. Test Sound")
        print("8. Stop Current Sound")
        print("9. View Reminder Log")
        print("10. Exit")

        choice = input("Enter choice: ").strip()

        if choice == "1":
            view_reminders(reminders)
        elif choice == "2":
            add_reminder(reminders)
        elif choice == "3":
            delete_reminder(reminders)
        elif choice == "4":
            edit_reminder(reminders)
        elif choice == "5":
            start_reminder_system(reminders)
        elif choice == "6":
            choose_sound()
        elif choice == "7":
            test_sound()
        elif choice == "8":
            stop_sound()
        elif choice == "9":
            view_log()
        elif choice == "10":
            print("👋 Exiting program. Stay healthy!")
            break
        else:
            print("⚠️ Invalid choice. Try again.\n")

if __name__ == "__main__":
    main()
