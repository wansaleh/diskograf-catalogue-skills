"""Read one album from YouTube Music, Spotify and Apple Music. Read-only.

Usage: album_prep.py <out.json> <OLAK5uy_ playlist id> <Spotify album id or -> <Apple album id or ->
Prints one row per track: number, YouTube id, artist, seconds, credits, Spotify id, Apple id.
Needs node, and yt-dlp or uvx on PATH.
"""

import json
import re
import shutil
import subprocess
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor

YT_DLP = ["yt-dlp"] if shutil.which("yt-dlp") else ["uvx", "yt-dlp"]
CREDIT_LINE = re.compile(
    r"(Composer|Lyricist|Producer|Arranger|Author|Associated|Vocal|Guitar|Bass|Drum|Mix)"
)
SPOTIFY_TRACK = re.compile(
    r'"uri":"(spotify:track:\w+)","uid":"[^"]*","title":"((?:[^"\\]|\\.)*)".*?"duration":(\d+)'
)


def yt_dlp(*args):
    command = [*YT_DLP, "--no-warnings", "--js-runtimes", "node:" + shutil.which("node"), *args]
    return subprocess.run(command, capture_output=True, text=True, timeout=50).stdout


def fetch(url):
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    return urllib.request.urlopen(request, timeout=20).read().decode()


def normalize(title):
    return re.sub(r"\W", "", title.lower())


def playlist_videos(playlist_id):
    url = "https://music.youtube.com/playlist?list=" + playlist_id
    lines = yt_dlp("--flat-playlist", "--print", "%(id)s|%(title)s", url).splitlines()
    return [line.split("|", 1) for line in lines]


def video_details(video_id):
    """Return (seconds, description). yt-dlp fails at random, so try three times."""
    url = "https://www.youtube.com/watch?v=" + video_id
    for _ in range(3):
        text = yt_dlp("--skip-download", "--print", "%(duration)s\t%(description)j", url)
        if "\t" in text:
            seconds, description = text.split("\t", 1)
            return int(seconds), json.loads(description)
    return 0, ""


def spotify_tracks(album_id):
    html = fetch("https://open.spotify.com/embed/album/" + album_id)
    cover = re.search(r"image/(ab67616d\w{8})(\w+)", html)
    print("cover", cover and cover[2])
    return [
        {"id": uri, "title": json.loads(f'"{title}"'), "ms": int(ms)}
        for uri, title, ms in SPOTIFY_TRACK.findall(html)
    ]


def apple_tracks(album_id):
    url = f"https://itunes.apple.com/lookup?id={album_id}&entity=song&country=my"
    return [
        {"id": row["trackId"], "title": row["trackName"], "ms": row["trackTimeMillis"], "url": row["trackViewUrl"]}
        for row in json.loads(fetch(url))["results"]
        if row.get("trackName")
    ]


def match(tracks, index, title, seconds):
    """Same position within 3 seconds, or else the same title."""
    if index < len(tracks) and abs(tracks[index]["ms"] / 1000 - seconds) < 3:
        return tracks[index]
    return next((t for t in tracks if normalize(t["title"]) == normalize(title)), None)


def main():
    out, playlist_id, spotify_id, apple_id = sys.argv[1:5]
    videos = playlist_videos(playlist_id)
    with ThreadPoolExecutor(6) as pool:
        details = list(pool.map(lambda video: video_details(video[0]), videos))
    spotify = [] if spotify_id == "-" else spotify_tracks(spotify_id)
    apple = [] if apple_id == "-" else apple_tracks(apple_id)

    rows = []
    for index, ((video_id, title), (seconds, description)) in enumerate(zip(videos, details)):
        on_spotify = match(spotify, index, title, seconds)
        on_apple = match(apple, index, title, seconds)
        lines = description.split("\n")
        credits = [line for line in lines if CREDIT_LINE.match(line)]
        lead = lines[2] if len(lines) > 3 else ""
        rows.append({
            "n": index + 1,
            "yt": video_id,
            "title": title,
            "lead": lead,
            "dur": seconds,
            "credits": credits,
            "sp": on_spotify and on_spotify["id"],
            "spms": on_spotify and on_spotify["ms"],
            "ap": on_apple and on_apple["url"],
            "apt": on_apple and on_apple["title"],
        })
        spotify_track_id = on_spotify and on_spotify["id"].removeprefix("spotify:track:")
        apple_track_id = on_apple and on_apple["id"]
        print(index + 1, video_id, "|", lead or title, "|", seconds, "|", "; ".join(credits), "|", spotify_track_id, "|", apple_track_id)

    with open(out, "w") as file:
        json.dump(rows, file)


if __name__ == "__main__":
    main()
