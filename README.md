![StreamHub Banner](images/rmbanner.jpg)

# PinxStreamHub

A lightweight, self-hosted personal media theater built with Python (Flask) and single-file HTML/CSS/JS. Designed for fast browser playback on desktop and local Wi-Fi devices with an infinite-scroll grid, genre grouping, custom channel integration, and local hard drive streaming.

## Features
* **J.Pinx Home Feed:** Auto-populates directly with uploads from [@jpinx1](https://youtube.com).
* **Full-Length Movies & TV Series:** Infinite-scroll vertical catalog grouped into genres (*Movies*, *TV Series*, *True Crime*, *Horror*, *Sci-Fi*, *Comedy*, *Romance*, *Action*, *Docs*, and *Anime*) with built-in modal playback.
* **Local Hard Drive Vault:** Point the app to any local or external drive folder to stream `.mp4`, `.mkv`, `.webm`, or `.mov` files across your home Wi-Fi.
* **LAN Multi-Device Access:** Runs on `0.0.0.0:5050` so any laptop or device on your home network can watch via browser without extra setup.

## Quick Start
1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Run `Start-StreamHub.bat` (or `python server.py`) and open `http://127.0.0.1:5050`.
