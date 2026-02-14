# Ambiance Clipper

Script for making ambient audio clips for use with Roll20 (virtual tabletop). Roll20's free tier has a very small limit on uploaded asset sizes, so I can't just upload a full 1 hour clip of ambient audio or music. This tool clips short sections of audio and aggressively compresses it so I don't blow my Roll20 library file size quota.

# Requirements

- uv
- ffmpeg
- yt-dlp
- deno (for handling JavaScript when downloading audio)

Example installation on macOS with Homebrew:

```sh
brew install uv yt-dlp deno ffmpeg
```

# Usage

```sh
# Download, clip a random 15-minute segment, and compress to Opus at 32kbps
uv run ambiance-clipper "https://www.youtube.com/watch?v=VIDEO_ID"

# Clip from the start instead of a random offset
uv run ambiance-clipper --from-start "https://www.youtube.com/watch?v=VIDEO_ID"

# Skip clipping (keep full audio, just compress)
uv run ambiance-clipper --no-clip "https://www.youtube.com/watch?v=VIDEO_ID"

# Specify output filename (produces campfire.opus)
uv run ambiance-clipper -o campfire "https://www.youtube.com/watch?v=VIDEO_ID"

# Clip to 10 minutes instead of the default 15
uv run ambiance-clipper -d 10m "https://www.youtube.com/watch?v=VIDEO_ID"
```

Output is written to the current working directory. The filename defaults to a short hash of the URL (e.g. `a1b2c3d4.opus`). Use `-o` to choose an output filename. The `-d` flag accepts a Go-style duration (e.g. `15m`, `1h30m`, `90s`; default: `15m`). If the video is shorter than the clip duration, no clipping is performed regardless of flags.
