# Automated File Organizer
# Sorts the files of a folder into Documents, Images, Videos, Archives and Code

import os
import shutil
import logging

# extension -> folder name
file_types = {
    ".pdf": "Documents", ".doc": "Documents", ".docx": "Documents",
    ".txt": "Documents", ".xlsx": "Documents", ".pptx": "Documents",
    ".csv": "Documents",
    ".jpg": "Images", ".jpeg": "Images", ".png": "Images", ".gif": "Images",
    ".mp4": "Videos", ".mkv": "Videos", ".avi": "Videos", ".mov": "Videos",
    ".zip": "Archives", ".rar": "Archives", ".7z": "Archives",
    ".tar": "Archives", ".gz": "Archives",
    ".py": "Code", ".java": "Code", ".c": "Code", ".cpp": "Code",
    ".html": "Code", ".css": "Code", ".js": "Code",
}

LOG_FILE = "organizer_log.txt"


# show messages on screen and also save them in the log file
def setup_logging():
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(message)s",
        handlers=[logging.FileHandler(LOG_FILE, encoding="utf-8"),
                  logging.StreamHandler()]
    )


# if the name is already taken, add (1), (2) ... so nothing is overwritten
def get_new_path(folder, filename):
    name, extension = os.path.splitext(filename)
    path = os.path.join(folder, filename)
    count = 1
    while os.path.exists(path):
        path = os.path.join(folder, f"{name} ({count}){extension}")
        count = count + 1
    return path


# make a list of the files which can be moved
def find_files(directory):
    files = []
    # never move this program or its log file
    keep = [os.path.realpath(__file__), os.path.realpath(LOG_FILE)]

    with os.scandir(directory) as entries:
        for entry in entries:
            # skip folders, shortcuts (symlinks) and hidden files
            if not entry.is_file(follow_symlinks=False):
                continue
            if entry.name.startswith("."):
                continue
            if os.path.realpath(entry.path) in keep:
                continue

            extension = os.path.splitext(entry.name)[1].lower()
            if extension in file_types:
                files.append((entry.name, file_types[extension]))
    return files


def organize(directory, files):
    moved = {}    # folder name -> number of files moved
    failed = 0

    for filename, category in files:
        source = os.path.join(directory, filename)
        folder = os.path.join(directory, category)

        try:
            os.makedirs(folder, exist_ok=True)
            destination = get_new_path(folder, filename)
            shutil.move(source, destination)
            logging.info(f"Moved: {filename} -> {category}/{os.path.basename(destination)}")
            moved[category] = moved.get(category, 0) + 1
        except PermissionError:
            logging.error(f"Permission denied (file may be open): {filename}")
            failed = failed + 1
        except FileExistsError:
            logging.error(f"A file is using the folder name '{category}': {filename}")
            failed = failed + 1
        except OSError as error:
            logging.error(f"Could not move {filename}: {error}")
            failed = failed + 1

    return moved, failed


def show_summary(moved, failed):
    print("\n======= SUMMARY =======")
    for category in moved:
        print(f"{category:<12}: {moved[category]}")
    print("-----------------------")
    print(f"Total moved : {sum(moved.values())}")
    print(f"Failed      : {failed}")


def main():
    print("----- FILE ORGANIZER -----")
    directory = input("Enter folder path: ").strip().strip('"')

    if not os.path.isdir(directory):
        print("That folder does not exist.")
        return

    try:
        files = find_files(directory)
    except PermissionError:
        print("You don't have permission to open this folder.")
        return

    if len(files) == 0:
        print("No files to organize.")
        return

    # show the plan first, so the user can cancel
    print("\nThese files will be moved:")
    for filename, category in files:
        print(f"  {filename} -> {category}")

    if input("\nContinue? (y/n): ").strip().lower() != "y":
        print("Cancelled. Nothing was moved.")
        return

    setup_logging()
    moved, failed = organize(directory, files)
    show_summary(moved, failed)
    print("Log saved in", LOG_FILE)


main()