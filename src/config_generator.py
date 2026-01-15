"""
Config Generator for Bulk Image Audio Merger
Generates config.ini with defaults and helpful comments.
"""

from pathlib import Path


def generate_config_file(config_path='config.ini'):
    """
    Generate a config.ini file with default values and detailed comments.

    Args:
        config_path: Path where the config file should be created (default: 'config.ini')

    Returns:
        bool: True if config was created successfully, False otherwise
    """
    config_content = """# ============================================================
# BULK IMAGE + AUDIO MERGER - CONFIGURATION FILE
# ============================================================
# Edit these settings to customize your video output.
# Save this file after making changes.
#
# NOTE: If this file is deleted or corrupted, the program will
# recreate it with default settings automatically.
# ============================================================

[VIDEO]
# Resolution height in pixels (width adjusts automatically to maintain aspect ratio)
# Common options:
#   240  = Very low quality, smallest file size (~4 MB/min)
#   360  = Low quality, good for audio-focused content (~7 MB/min) [DEFAULT]
#   480  = Medium quality, decent balance (~10 MB/min)
#   720  = HD quality, better thumbnails (~15 MB/min)
#   1080 = Full HD, high quality, large files (~30 MB/min)
# Recommendation: Stick with 360 for audio content, use 720+ for visual content
resolution_height = 360

# Frames per second (FPS) - how many images shown per second
# Common options:
#   1   = Minimal (one frame per second, smallest size) [DEFAULT]
#   24  = Smooth for video content (larger files)
#   30  = Standard video framerate (larger files)
# Recommendation: Keep at 1 for static images, it's just a still image anyway
fps = 1

# Video bitrate - controls video quality vs file size
# Format: number + 'k' (kilobits per second)
# Common options:
#   500k  = Very compressed, smallest files
#   1000k = Good quality for 360p [DEFAULT]
#   2000k = Good quality for 720p
#   4000k = Good quality for 1080p
# Recommendation: Match bitrate to your resolution choice
video_bitrate = 1000k

[ENCODING]
# Encoding preset - balances speed vs compression
# Options (from fastest to slowest):
#   ultrafast = Fastest encoding, larger files [DEFAULT]
#   superfast = Very fast, slightly smaller files
#   veryfast  = Fast, good compression
#   faster    = Slower, better compression
#   fast      = Balanced speed and size
#   medium    = Good compression, slower
#   slow      = Best compression, very slow
# Recommendation: 'ultrafast' for bulk processing, 'medium' for best quality/size ratio
preset = ultrafast

# Number of threads for encoding (how many CPU cores to use)
# Options:
#   1-16 = Specific number of threads
#   0    = Use all available CPU cores [DEFAULT]
# Recommendation: Use 0 to automatically use all cores for fastest processing
threads = 0

# Video codec - how the video is compressed
# Options:
#   libx264 = Standard H.264, works everywhere [DEFAULT]
#   libx265 = H.265/HEVC, better compression but slower and less compatible
# Recommendation: Stick with libx264 for YouTube
video_codec = libx264

# Audio codec - how the audio is compressed
# Options:
#   aac  = Standard AAC, works everywhere [DEFAULT]
#   mp3  = MP3 format, widely compatible
#   copy = Keep original audio format (fastest, no re-encoding)
# Recommendation: Use 'aac' for best compatibility with YouTube
audio_codec = aac

[RESUME]
# Resume mode - what to do if output file already exists
# Options:
#   skip      = Skip files that already exist (resume interrupted batches) [DEFAULT]
#   overwrite = Always recreate videos, even if they exist
#   ask       = Ask user what to do for each existing file
# Recommendation: Use 'skip' to save time on re-runs
resume_mode = skip
"""

    try:
        config_path = Path(config_path)
        with open(config_path, 'w', encoding='utf-8') as f:
            f.write(config_content)
        print(f"✓ Created {config_path} with default settings")
        return True
    except Exception as e:
        print(f"✗ Error creating config file: {e}")
        return False


def get_default_config():
    """
    Get default configuration values as a dictionary.

    Returns:
        dict: Default configuration organized by sections
    """
    return {
        'VIDEO': {
            'resolution_height': '360',
            'fps': '1',
            'video_bitrate': '1000k'
        },
        'ENCODING': {
            'preset': 'ultrafast',
            'threads': '0',
            'video_codec': 'libx264',
            'audio_codec': 'aac'
        },
        'RESUME': {
            'resume_mode': 'skip'
        }
    }


if __name__ == "__main__":
    # Allow running this script standalone to regenerate config
    print("Generating config.ini...")
    if generate_config_file():
        print("\nConfig file created successfully!")
        print("You can now edit config.ini to customize your settings.")
    else:
        print("\nFailed to create config file.")
