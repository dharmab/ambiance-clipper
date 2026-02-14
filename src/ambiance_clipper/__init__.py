import argparse
import hashlib
import random
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import durationpy


def get_duration(path: str) -> float:
    """Get audio duration in seconds using ffprobe."""
    result = subprocess.run(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            path,
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    return float(result.stdout.strip())


def short_name(url: str) -> str:
    """Generate a short filename from the URL."""
    return hashlib.sha256(url.encode()).hexdigest()[:8]


def main():
    parser = argparse.ArgumentParser(
        description="Download and clip ambiance audio from YouTube"
    )
    parser.add_argument("url", help="YouTube video URL")
    parser.add_argument(
        "-o",
        "--output",
        help="Output filename (without extension). Defaults to a short hash of the URL.",
    )
    parser.add_argument(
        "--from-start",
        action="store_true",
        help="Clip from the start of the file instead of a random offset",
    )
    parser.add_argument(
        "--no-clip",
        action="store_true",
        help="Skip the clipping step",
    )
    parser.add_argument(
        "-d",
        "--duration",
        default="15m",
        help="Maximum clip duration as a Go-style duration (default: 15m)",
    )
    args = parser.parse_args()

    try:
        max_duration = durationpy.from_str(args.duration).total_seconds()
    except durationpy.DurationError:
        parser.error(
            f"invalid duration: {args.duration!r} (expected Go-style duration like 15m, 1h30m, 90s)"
        )

    for tool in ("yt-dlp", "ffprobe", "ffmpeg"):
        if not shutil.which(tool):
            print(f"Error: {tool} not found in PATH", file=sys.stderr)
            sys.exit(1)

    output_name = args.output or short_name(args.url)
    output_path = Path(f"{output_name}.opus")

    with tempfile.TemporaryDirectory() as tmpdir:
        # Download audio
        download_path = str(Path(tmpdir) / "download.%(ext)s")
        print(f"Downloading audio from {args.url}...")
        subprocess.run(
            [
                "yt-dlp",
                "-x",
                "--audio-format",
                "best",
                "-o",
                download_path,
                args.url,
            ],
            check=True,
        )

        # Find the downloaded file
        downloaded = list(Path(tmpdir).glob("download.*"))
        if not downloaded:
            print("Error: no file was downloaded", file=sys.stderr)
            sys.exit(1)
        source = str(downloaded[0])

        duration = get_duration(source)
        print(f"Duration: {duration:.0f}s ({duration / 60:.1f} min)")

        # Build ffmpeg command
        ffmpeg_cmd = ["ffmpeg", "-y", "-i", source]

        needs_clip = not args.no_clip and duration > max_duration
        if needs_clip:
            if args.from_start:
                start = 0.0
            else:
                start = random.uniform(0, duration - max_duration)
            print(
                f"Clipping {max_duration:.0f}s ({max_duration / 60:.1f} min) starting at {start:.0f}s ({start / 60:.1f} min)"
            )
            ffmpeg_cmd += ["-ss", str(start), "-t", str(max_duration)]

        ffmpeg_cmd += ["-c:a", "libopus", "-b:a", "32k", "-vn", str(output_path)]

        print("Encoding to Opus at 32kbps...")
        subprocess.run(ffmpeg_cmd, check=True)

    print(f"Output: {output_path}")
