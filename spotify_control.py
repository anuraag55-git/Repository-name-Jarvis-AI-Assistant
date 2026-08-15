import os
import re
import time

import spotipy
from spotipy.oauth2 import SpotifyOAuth


# =========================================================
# SPOTIFY CONFIG
# =========================================================

CLIENT_ID = os.environ.get("SPOTIFY_CLIENT_ID", "")
CLIENT_SECRET = os.environ.get("SPOTIFY_CLIENT_SECRET", "")

REDIRECT_URI = os.environ.get(
    "SPOTIFY_REDIRECT_URI",
    "http://127.0.0.1:8888/callback",
)

SCOPE = (
    "user-read-playback-state "
    "user-modify-playback-state "
    "user-read-currently-playing"
)


# =========================================================
# SPOTIFY CLIENT
# =========================================================

sp = None

if CLIENT_ID and CLIENT_SECRET:
    sp = spotipy.Spotify(
        auth_manager=SpotifyOAuth(
            client_id=CLIENT_ID,
            client_secret=CLIENT_SECRET,
            redirect_uri=REDIRECT_URI,
            scope=SCOPE,
            open_browser=True
        )
    )

# =========================================================
# DEVICE
# =========================================================

def _spotify_unavailable():
    return "Spotify is not configured. Set SPOTIFY_CLIENT_ID and SPOTIFY_CLIENT_SECRET environment variables."


def get_device():

    if sp is None:
        return None

    try:

        devices = sp.devices()["devices"]

        if not devices:
            return None

        # Prefer currently active device
        for device in devices:

            if device.get("is_active"):

                return device["id"]

        # Otherwise use first available device
        return devices[0]["id"]

    except Exception as e:

        print("Device Error:", e)

        return None


# =========================================================
# OPEN SPOTIFY
# =========================================================

def open_spotify():

    try:

        os.system("start spotify:")

        time.sleep(3)

        return "Opening Spotify."

    except Exception as e:

        print("Spotify Open Error:", e)

        return "Unable to open Spotify."


# =========================================================
# CLOSE SPOTIFY
# =========================================================

def close_spotify():

    try:

        os.system(
            "taskkill /F /IM Spotify.exe >nul 2>&1"
        )

        return "Spotify closed."

    except Exception as e:

        print("Spotify Close Error:", e)

        return "Spotify is not running."


# =========================================================
# CLEAN SONG QUERY
# =========================================================

def clean_song_query(song):

    query = song.lower().strip()

    # Remove wake word
    query = re.sub(
        r"\bhey\s+jarvis\b",
        "",
        query
    )

    query = re.sub(
        r"\bjarvis\b",
        "",
        query
    )

    # Remove command words
    query = re.sub(
        r"^\s*(play|please play|start playing)\s+",
        "",
        query
    )

    # Remove Spotify phrase
    query = re.sub(
        r"\s+(on|in)\s+spotify\s*$",
        "",
        query
    )

    query = query.strip()

    return query


# =========================================================
# EXTRACT SONG + ARTIST
# =========================================================

def parse_song_request(song):

    query = clean_song_query(song)

    print("Spotify raw query:", song)
    print("Spotify cleaned query:", query)

    # ---------------------------------------------
    # Pattern:
    #
    # attention by charlie puth
    # ---------------------------------------------

    match = re.match(
        r"(.+?)\s+by\s+(.+)$",
        query,
        re.IGNORECASE
    )

    if match:

        track_name = match.group(1).strip()

        artist_name = match.group(2).strip()

        return track_name, artist_name

    # ---------------------------------------------
    # Pattern:
    #
    # attention charlie puth
    #
    # We don't confidently split this because
    # the title itself may contain multiple words.
    # ---------------------------------------------

    return query, None


# =========================================================
# FIND BEST TRACK
# =========================================================

def find_track(song):

    if sp is None:
        return None

    track_name, artist_name = parse_song_request(song)

    print("Track:", track_name)
    print("Artist:", artist_name)

    # ---------------------------------------------
    # Artist-specific search
    # ---------------------------------------------

    if artist_name:

        query = (
            f'track:"{track_name}" '
            f'artist:"{artist_name}"'
        )

        print(
            "Spotify search:",
            query
        )

        result = sp.search(
            q=query,
            type="track",
            limit=10
        )

        tracks = result["tracks"]["items"]

        if tracks:

            # Prefer exact artist match
            for track in tracks:

                artists = [
                    artist["name"].lower()
                    for artist in track["artists"]
                ]

                if artist_name.lower() in artists:

                    return track

            return tracks[0]

    # ---------------------------------------------
    # General track search
    # ---------------------------------------------

    result = sp.search(
        q=f'track:"{track_name}"',
        type="track",
        limit=10
    )

    tracks = result["tracks"]["items"]

    if tracks:

        return tracks[0]

    return None


# =========================================================
# PLAY SONG
# =========================================================

def play_song(song):

    if sp is None:
        return _spotify_unavailable()

    try:

        track = find_track(song)

        if not track:

            return "I couldn't find that song."

        device = get_device()

        if not device:

            open_spotify()

            time.sleep(2)

            device = get_device()

        if not device:

            return (
                "Spotify is open, but I couldn't find "
                "an active Spotify device."
            )

        # -----------------------------------------
        # Start playback
        # -----------------------------------------

        sp.start_playback(
            device_id=device,
            uris=[track["uri"]]
        )

        track_name = track["name"]

        artists = ", ".join(
            artist["name"]
            for artist in track["artists"]
        )

        print(
            f"Playing: {track_name} - {artists}"
        )

        return (
            f"Playing {track_name} "
            f"by {artists}"
        )

    except Exception as e:

        print("Play Error:", e)

        return "Unable to play the song."


# =========================================================
# PAUSE
# =========================================================

def pause():

    if sp is None:
        return _spotify_unavailable()

    try:

        sp.pause_playback()

        return "Paused."

    except Exception as e:

        print("Pause Error:", e)

        return "Unable to pause Spotify."


def resume():

    if sp is None:
        return _spotify_unavailable()

    try:

        # Find an available Spotify device
        device = get_device()

        # If no device is available, try opening Spotify
        if not device:

            print("No Spotify device found. Opening Spotify...")

            open_spotify()

            # Give Spotify time to register itself
            time.sleep(5)

            device = get_device()

        # Still no device
        if not device:

            return (
                "Spotify is open, but I couldn't find "
                "a Spotify playback device."
            )

        print(
            "Spotify resume device:",
            device
        )

        # Make this device the active playback device
        try:

            sp.transfer_playback(
    device_id=device,
    force_play=False
)

            time.sleep(1)

        except Exception as e:

            print(
                "Transfer playback warning:",
                e
            )

        # Resume playback on the selected device
        sp.start_playback(
            device_id=device
        )

        return "Resumed."

    except Exception as e:

        print(
            "Resume Error:",
            e
        )

        return "Unable to resume Spotify."


# =========================================================
# NEXT
# =========================================================

def next_song():

    if sp is None:
        return _spotify_unavailable()

    try:

        sp.next_track()

        return "Playing next song."

    except Exception as e:

        print("Next Error:", e)

        return "Unable to skip."


# =========================================================
# PREVIOUS
# =========================================================

def previous_song():

    if sp is None:
        return _spotify_unavailable()

    try:

        sp.previous_track()

        return "Playing previous song."

    except Exception as e:

        print("Previous Error:", e)

        return "Unable to go back."


# =========================================================
# CURRENT SONG
# =========================================================

def current_song():

    try:

        track = sp.current_playback()

        if not track or not track.get("item"):

            return "Nothing is playing."

        item = track["item"]

        artists = ", ".join(
            artist["name"]
            for artist in item["artists"]
        )

        return (
            f"Currently playing "
            f"{item['name']} "
            f"by {artists}"
        )

    except Exception as e:

        print("Current Song Error:", e)

        return "Unable to get the current song."