# file_organizer.py
import os
import shutil
from flask import Flask, jsonify

app = Flask(__name__)

DOWNLOAD_PATH = "/home/ashokkumar/Downloads"   # change this path

FILE_TYPES = {
    "Documents": [".pdf", ".docx", ".doc", ".txt", ".pptx", ".xlsx"],
    "Images": [".jpg", ".jpeg", ".png", ".gif", ".svg"],
    "Videos": [".mp4", ".mkv", ".avi", ".mov"],
    "Music": [".mp3", ".wav", ".flac"],
    "Archives": [".zip", ".tar", ".gz", ".rar", ".7z"],
    "Code": [".py", ".js", ".html", ".css", ".java", ".c", ".cpp"],
    "Others": []  # fallback
}

def organize_files():
    organized = {}
    for file in os.listdir(DOWNLOAD_PATH):
        path = os.path.join(DOWNLOAD_PATH, file)

        if os.path.isfile(path):
            ext = os.path.splitext(file)[1].lower()
            folder = "Others"
            for key, extensions in FILE_TYPES.items():
                if ext in extensions:
                    folder = key
                    break

            target_dir = os.path.join(DOWNLOAD_PATH, folder)
            os.makedirs(target_dir, exist_ok=True)

            target_path = os.path.join(target_dir, file)
            shutil.move(path, target_path)

            organized[file] = {"moved_to": folder}

    return organized


@app.route("/organize", methods=["POST"])
def organize():
    """Organize the download folder into categories"""
    result = organize_files()
    return jsonify(result)


if __name__ == "__main__":
    app.run(port=5000, debug=True)
