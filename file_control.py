import os
import re
from pathlib import Path


# ============================================================
# SPECIAL WINDOWS FOLDERS
# ============================================================

SPECIAL_FOLDERS = {

    "downloads": Path.home() / "Downloads",
    "download": Path.home() / "Downloads",

    "desktop": Path.home() / "Desktop",

    "documents": Path.home() / "Documents",
    "document": Path.home() / "Documents",

    "pictures": Path.home() / "Pictures",
    "picture": Path.home() / "Pictures",

    "music": Path.home() / "Music",

    "videos": Path.home() / "Videos",
    "video": Path.home() / "Videos",

}


# ============================================================
# SEARCH LOCATIONS
# ============================================================

SEARCH_LOCATIONS = [

    Path.home() / "Desktop",
    Path.home() / "Documents",
    Path.home() / "Downloads",
    Path.home() / "Pictures",
    Path.home() / "Music",
    Path.home() / "Videos",

    # OneDrive folders
    Path.home() / "OneDrive" / "Desktop",
    Path.home() / "OneDrive" / "Documents",
    Path.home() / "OneDrive" / "Pictures",
    Path.home() / "OneDrive" / "Music",
    Path.home() / "OneDrive" / "Videos",

]

# ============================================================
# OPEN PATH
# ============================================================

def open_path(path):

    try:

        os.startfile(str(path))

        return True

    except Exception as e:

        print(
            "File Open Error:",
            e
        )

        return False


# ============================================================
# OPEN FILE / FOLDER
# ============================================================

def open_file(name):

    name = name.lower().strip()

    print(
        "FILE REQUEST:",
        name
    )

    # ========================================================
    # SPECIAL FOLDERS
    # ========================================================

    for folder_name, path in SPECIAL_FOLDERS.items():

        if name == folder_name:

            if path.exists():

                if open_path(path):

                    return (
                        f"Opening {folder_name}."
                    )

            return (
                f"I couldn't find your {folder_name} folder."
            )

    # ========================================================
    # SEARCH FILES / FOLDERS
    # ========================================================

    for location in SEARCH_LOCATIONS:

        if not location.exists():

            continue

        try:

            for item in location.rglob("*"):

                item_name = item.name.lower()

                # ========================================================
                # NORMALIZE SPOKEN FILE NAME
                # ========================================================

                spoken_name = name.lower().strip()

                # Convert:
                # k1 jpg  -> k1.jpg
                # resume pdf -> resume.pdf
                # photo png -> photo.png

                spoken_name = re.sub(
                    r"\s+(jpg|jpeg|png|gif|pdf|doc|docx|xls|xlsx|ppt|pptx|txt|py|mp3|mp4)$",
                    r".\1",
                    spoken_name,
                    flags=re.IGNORECASE
                )

                # ========================================================
                # EXACT MATCH
                # ========================================================

                if item_name == spoken_name:

                    if open_path(item):

                        return f"Opening {item.name}."

                # ========================================================
                # SPOKEN NAME WITHOUT DOT
                # ========================================================

                # ========================================================
                # NORMALIZE JPEG / JPG
                # ========================================================

                item_normalized = item_name

                spoken_normalized = spoken_name

                item_normalized = item_normalized.replace(
                    ".jpeg",
                    ".jpg"
                )

                spoken_normalized = spoken_normalized.replace(
                    ".jpeg",
                    ".jpg"
                )

                # Remove dots and spaces for spoken matching
                item_normalized = re.sub(
                    r"[\.\s]",
                    "",
                    item_normalized
                )

                spoken_normalized = re.sub(
                    r"[\.\s]",
                    "",
                    spoken_normalized
                )

                if item_normalized == spoken_normalized:

                    if open_path(item):

                        return f"Opening {item.name}."

        except Exception as e:

            print(
                "Search Error:",
                e
            )

    # ========================================================
    # NOT FOUND
    # ========================================================

    return (
        f"I couldn't find {name}."
    )