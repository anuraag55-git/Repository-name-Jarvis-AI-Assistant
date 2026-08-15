import webbrowser
import urllib.parse
import os


# ============================================================
# WEBSITE URLS
# ============================================================

WEBSITES = {

    "youtube": "https://www.youtube.com",
    "google": "https://www.google.com",
    "chatgpt": "https://chatgpt.com",
    "gmail": "https://mail.google.com",

}


# ============================================================
# OPEN WEBSITE
# ============================================================

def open_website(site):

    site = site.lower().strip()

    url = WEBSITES.get(site)

    if not url:

        print(
            "Website not found:",
            site
        )

        return "Website not found."

    try:

        print(
            "Opening website:",
            site
        )

        # Windows default browser
        webbrowser.open_new_tab(url)

        return f"Opening {site}."

    except Exception as e:

        print(
            "Website Error:",
            e
        )

        return f"Unable to open {site}."


# ============================================================
# GOOGLE SEARCH
# ============================================================

def google_search(query):

    query = query.strip()

    url = (
        "https://www.google.com/search?q="
        + urllib.parse.quote(query)
    )

    try:

        webbrowser.open_new_tab(url)

        return f"Searching Google for {query}"

    except Exception as e:

        print(
            "Google Search Error:",
            e
        )

        return "Unable to search Google."


# ============================================================
# YOUTUBE SEARCH
# ============================================================

def youtube_search(query):

    query = query.strip()

    url = (
        "https://www.youtube.com/results?search_query="
        + urllib.parse.quote(query)
    )

    try:

        webbrowser.open_new_tab(url)

        return f"Searching YouTube for {query}"

    except Exception as e:

        print(
            "YouTube Search Error:",
            e
        )

        return "Unable to search YouTube."


# ============================================================
# SPOTIFY SEARCH
# ============================================================

def spotify_search(song):

    song = song.strip()

    try:

        spotify_uri = (
            "spotify:search:"
            + urllib.parse.quote(song)
        )

        os.startfile(spotify_uri)

        return f"Searching Spotify for {song}"

    except Exception as e:

        print(
            "Spotify Search Error:",
            e
        )

        return "I couldn't open Spotify."