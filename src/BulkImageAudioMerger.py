import os
import sys
from PIL import Image
# Patch for Pillow 10+ compatibility
if not hasattr(Image, 'ANTIALIAS'):
    Image.ANTIALIAS = Image.LANCZOS
from moviepy.editor import ImageClip, AudioFileClip, CompositeVideoClip
from pathlib import Path
import concurrent.futures
import moviepy.config as conf
import re
import configparser
from datetime import datetime
import traceback
import config_generator

def initialize_moviepy():
    """Initialize MoviePy to use system FFmpeg from PATH."""
    try:
        conf.change_settings({"FFMPEG_BINARY": "ffmpeg"})
    except Exception as e:
        print(f"Warning: Failed to initialize FFmpeg: {e}")
        print("Please ensure FFmpeg is installed and available in system PATH")

def natural_sort_key(path):
    """Generate a key for natural sorting (handles numbers correctly)."""
    def convert(text):
        return int(text) if text.isdigit() else text.lower()
    return [convert(c) for c in re.split('([0-9]+)', path.stem)]

def log_error(log_file, error_message, image_path=None, audio_path=None):
    """Log error to file with timestamp."""
    try:
        with open(log_file, 'a', encoding='utf-8') as f:
            timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            f.write(f"\n{'='*60}\n")
            f.write(f"[{timestamp}]\n")
            if image_path:
                f.write(f"Image: {image_path}\n")
            if audio_path:
                f.write(f"Audio: {audio_path}\n")
            f.write(f"Error: {error_message}\n")
    except Exception as e:
        print(f"Warning: Could not write to error log: {e}")

def load_config():
    """Load configuration from config.ini or create with defaults."""
    config_path = Path('config.ini')
    config = configparser.ConfigParser()

    # Get default configuration from config_generator
    defaults = config_generator.get_default_config()

    # If config doesn't exist, create it
    if not config_path.exists():
        print("Note: config.ini not found, creating with default settings...")
        config_generator.generate_config_file(config_path)
        print()

    # Load the config file
    if config_path.exists():
        try:
            config.read(config_path, encoding='utf-8')
            # Validate required sections exist
            for section in defaults:
                if section not in config:
                    print(f"Warning: Missing section [{section}] in config.ini, using defaults")
                    config[section] = defaults[section]
        except Exception as e:
            print(f"Warning: Error reading config.ini: {e}")
            print("Using default settings...")
            for section, values in defaults.items():
                config[section] = values
    else:
        # Fallback if file creation failed
        print("Warning: Could not create config.ini, using default settings in memory")
        for section, values in defaults.items():
            config[section] = values

    return config

def get_config_value(config, section, key, default):
    """Safely get config value with fallback to default."""
    try:
        return config.get(section, key)
    except:
        return default

def create_video(image_path, audio_path, output_path, config, log_file):
    """Create a video from an image and audio file."""
    try:
        # Load the image and audio
        image_clip = ImageClip(str(image_path))
        audio_clip = AudioFileClip(str(audio_path))

        # Set the image duration to match the audio
        image_clip = image_clip.set_duration(audio_clip.duration)

        # Get config values
        resolution_height = int(get_config_value(config, 'VIDEO', 'resolution_height', '360'))
        fps = int(get_config_value(config, 'VIDEO', 'fps', '1'))
        video_bitrate = get_config_value(config, 'VIDEO', 'video_bitrate', '1000k')
        preset = get_config_value(config, 'ENCODING', 'preset', 'ultrafast')
        threads_config = get_config_value(config, 'ENCODING', 'threads', '0')
        threads = int(threads_config) if threads_config != '0' else os.cpu_count()
        video_codec = get_config_value(config, 'ENCODING', 'video_codec', 'libx264')
        audio_codec = get_config_value(config, 'ENCODING', 'audio_codec', 'aac')

        # Resize to configured resolution while maintaining aspect ratio
        aspect_ratio = image_clip.size[0] / image_clip.size[1]
        new_height = resolution_height
        new_width = int(new_height * aspect_ratio)
        image_clip = image_clip.resize(width=new_width, height=new_height)

        # Combine image and audio
        video = CompositeVideoClip([image_clip])
        video = video.set_audio(audio_clip)

        # Write the video file with configured settings
        video.write_videofile(
            str(output_path),
            fps=fps,
            codec=video_codec,
            audio_codec=audio_codec,
            preset=preset,
            threads=threads,
            bitrate=video_bitrate
        )

        # Clean up
        video.close()
        image_clip.close()
        audio_clip.close()

        return (True, output_path.name)
    except Exception as e:
        error_msg = str(e)
        full_traceback = traceback.format_exc()
        print(f"\n✗ Error processing {image_path.name} with {audio_path.name}")
        log_error(log_file, f"{error_msg}\n\nFull traceback:\n{full_traceback}",
                  image_path.name, audio_path.name)
        return (False, output_path.name)

def print_intro():
    """Display program introduction."""
    print("\n" + "="*60)
    print("  BULK IMAGE + AUDIO MERGER")
    print("="*60)
    print("  Combines images with audio files to create videos")
    print("  Each image is paired with an audio file by filename")
    print("="*60 + "\n")

def main():
    try:
        # Display intro
        print_intro()

        # Load configuration
        config = load_config()

        # Setup error log
        log_file = Path('error_log.txt')

        # Initialize MoviePy
        initialize_moviepy()

        # Setup paths
        input_folder = Path('images_and_audio_here')
        output_folder = Path('output_videos')

        # Create input folder if it doesn't exist
        try:
            input_folder.mkdir(exist_ok=True)
        except Exception as e:
            print(f"\nError creating input folder: {e}")
            print("Please create the 'images_and_audio_here' folder manually.")
            input("\nPress Enter to exit...")
            return
        
        if not any(input_folder.iterdir()):
            print(f"\nError: The '{input_folder}' folder is empty!")
            print("Please place your image and audio files in this folder.")
            input("\nPress Enter to exit...")
            return
        
        try:
            output_folder.mkdir(exist_ok=True)
        except Exception as e:
            print(f"\nError creating output folder: {e}")
            print("Please create the 'output_videos' folder manually.")
            input("\nPress Enter to exit...")
            return
        
        # Get lists of image and audio files
        image_files = []
        for ext in ['.jpg', '.jpeg', '.png', '.webp', '.bmp', '.gif', '.tiff']:
            image_files.extend(input_folder.glob(f'*{ext}'))

        audio_files = []
        for ext in ['.mp3', '.wav', '.ogg', '.flac', '.aac', '.m4a', '.wma']:
            audio_files.extend(input_folder.glob(f'*{ext}'))
        
        if not image_files or not audio_files:
            print("\nError: No compatible files found!")
            print("Supported formats:")
            print("Images: .jpg, .jpeg, .png, .webp, .bmp, .gif, .tiff")
            print("Audio: .mp3, .wav, .ogg, .flac, .aac, .m4a, .wma")
            input("\nPress Enter to exit...")
            return
        
        # Sort files naturally (handles numbers correctly: image1, image2, image10)
        image_files.sort(key=natural_sort_key)
        audio_files.sort(key=natural_sort_key)
        
        if len(image_files) != len(audio_files):
            print(f"\nError: Number of images ({len(image_files)}) does not match")
            print(f"number of audio files ({len(audio_files)})")
            input("\nPress Enter to exit...")
            return

        # Get resume mode
        resume_mode = get_config_value(config, 'RESUME', 'resume_mode', 'skip')

        # Create pairs of files to process
        file_pairs = []
        skipped_pairs = []
        warnings = []

        for image_file, audio_file in zip(image_files, audio_files):
            # Use audio filename for output video
            output_name = f"{audio_file.stem}.mp4"
            output_path = output_folder / output_name

            # Check if output already exists (resume capability)
            if output_path.exists() and resume_mode == 'skip':
                skipped_pairs.append((image_file, audio_file, output_path))
                continue

            file_pairs.append((image_file, audio_file, output_path))

            # Warn if filenames don't match (suggesting possible mismatch)
            if image_file.stem.lower() != audio_file.stem.lower():
                warnings.append(f"  ⚠ '{image_file.name}' paired with '{audio_file.name}' (different names)")

        # Show skipped files if any
        if skipped_pairs:
            print(f"\n⏭ Skipped {len(skipped_pairs)} existing file(s) (resume mode: {resume_mode}):")
            for img, aud, out in skipped_pairs:
                print(f"  ⏭ {out.name} (already exists)")

        # Check if there's anything to process
        if not file_pairs:
            print("\n✓ All videos already exist! Nothing to process.")
            input("\nPress Enter to exit...")
            return

        # Print preview
        print("\nProcessing Queue:")
        for img, aud, out in file_pairs:
            print(f"  {img.name} + {aud.name} → {out.name}")

        # Show warnings if any
        if warnings:
            print("\n⚠ PAIRING WARNINGS:")
            print("Files are paired by alphabetical/numerical order, not by matching names.")
            for warning in warnings:
                print(warning)
            print("\nIf pairings look wrong, rename your files to match (e.g., 'image1' + 'image1')")

        # Confirm with user
        response = input("\nProceed with processing? (y/n): ")
        if response.lower() != 'y':
            print("Operation cancelled.")
            input("\nPress Enter to exit...")
            return
        
        # Process files
        print(f"\nProcessing {len(file_pairs)} videos...")
        max_workers = os.cpu_count()
        with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as executor:
            futures = [
                executor.submit(create_video, image_path, audio_path, output_path, config, log_file)
                for image_path, audio_path, output_path in file_pairs
            ]
            results = [future.result() for future in concurrent.futures.as_completed(futures)]

        # Summarize results
        successes = [r for r in results if r[0]]
        failures = [r for r in results if not r[0]]

        print("\n" + "="*60)
        print("PROCESSING SUMMARY")
        print("="*60)
        print(f"Total files found: {len(image_files)}")
        if skipped_pairs:
            print(f"⏭ Skipped (already exist): {len(skipped_pairs)}")
        print(f"Processed: {len(file_pairs)}")
        print(f"✓ Successful: {len(successes)}")
        print(f"✗ Failed: {len(failures)}")

        if failures:
            print("\nFailed videos:")
            for _, filename in failures:
                print(f"  ✗ {filename}")
            print(f"\nDetailed error information saved to: {log_file}")

        print("\nProcessing complete!")
        input("\nPress Enter to exit...")
        
    except Exception as e:
        print(f"\nAn unexpected error occurred: {e}")
        input("\nPress Enter to exit...")

if __name__ == "__main__":
    main()
