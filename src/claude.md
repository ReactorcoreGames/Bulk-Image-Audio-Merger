# Claude Context - Bulk Image Audio Merger

## Project Overview
A Python-based command-line utility that batch processes image and audio files to create video files suitable for YouTube upload. Designed for bulk conversion of audio content (podcasts, music) into video format with static images.

## File Structure

### Core Files
- **BulkImageAudioMerger.py** (316 lines) - Main application
- **config_generator.py** (147 lines) - Configuration file generator
- **config.ini** (83 lines) - User-editable configuration file (auto-generated)
- **readme.md** - User documentation
- **claude.md** - This file, technical context for AI assistance

### Directories
- **images_and_audio_here/** - Input folder (auto-created)
- **output_videos/** - Output folder (auto-created)
- **error_log.txt** - Error log file (created when errors occur)

## Architecture

### BulkImageAudioMerger.py
Main application flow:
1. Display intro banner
2. Load configuration from config.ini (or create with defaults)
3. Initialize MoviePy/FFmpeg
4. Validate input/output folders exist
5. Scan for image and audio files
6. Sort files using natural sorting algorithm
7. Pair files by alphabetical order (with warnings for mismatches)
8. Check for existing output files (resume capability)
9. Display processing queue and get user confirmation
10. Process videos using ThreadPoolExecutor (parallel processing)
11. Display summary with success/failure counts

### Key Functions

**initialize_moviepy()** (lines 17-23)
- Configures MoviePy to use system FFmpeg from PATH

**natural_sort_key(path)** (lines 25-29)
- Implements natural sorting (handles numbers: file1, file2, file10 instead of file1, file10, file2)

**log_error(log_file, error_message, image_path, audio_path)** (lines 31-44)
- Appends errors to error_log.txt with timestamps and file information

**load_config()** (lines 46-80)
- Loads config.ini or creates it with defaults if missing
- Validates sections exist, uses defaults for missing values

**get_config_value(config, section, key, default)** (lines 82-87)
- Safe config value retrieval with fallback to defaults

**create_video(image_path, audio_path, output_path, config, log_file)** (lines 89-142)
- Core video creation function (runs in parallel thread)
- Loads image and audio using MoviePy
- Resizes image to configured resolution maintaining aspect ratio
- Combines image and audio into video
- Writes output with configured codec/bitrate/preset settings
- Returns (success_bool, output_filename) tuple
- Logs full traceback on error

**main()** (lines 153-312)
- Primary application entry point
- Orchestrates entire workflow

### config_generator.py
Utility module for creating config.ini files:

**generate_config_file(config_path)** (lines 9-111)
- Generates config.ini with extensive inline documentation
- Returns True/False for success

**get_default_config()** (lines 114-136)
- Returns default configuration as nested dictionary
- Used by main program for fallback values

## Configuration System

### config.ini Sections

**[VIDEO]**
- resolution_height: 240-1080 (default: 360)
- fps: 1-30 (default: 1)
- video_bitrate: e.g., "1000k" (default: 1000k)

**[ENCODING]**
- preset: ultrafast/superfast/veryfast/faster/fast/medium/slow (default: ultrafast)
- threads: 0-16 (0 = use all cores) (default: 0)
- video_codec: libx264/libx265 (default: libx264)
- audio_codec: aac/mp3/copy (default: aac)

**[RESUME]**
- resume_mode: skip/overwrite/ask (default: skip)

## Dependencies

### Python Libraries
- **moviepy** - Video editing framework (wraps FFmpeg)
- **Pillow (PIL)** - Image processing
- **configparser** - INI file parsing (stdlib)
- **concurrent.futures** - Parallel processing (stdlib)
- **pathlib** - Modern path handling (stdlib)

### External Tools
- **FFmpeg** - Required, must be in system PATH

### Compatibility Notes
- Lines 4-6 in BulkImageAudioMerger.py: Pillow 10+ compatibility patch for ANTIALIAS constant

## Supported Formats

### Images (lines 196-197)
.jpg, .jpeg, .png, .webp, .bmp, .gif, .tiff

### Audio (lines 199-201)
.mp3, .wav, .ogg, .flac, .aac, .m4a, .wma

## Key Features

### Natural Sorting
- Uses regex-based natural sort algorithm
- Correctly handles numeric sequences in filenames
- Ensures file1 + file2 + file10 pairs correctly (not file1 + file10 + file2)

### Resume Capability
- Checks if output file exists before processing
- Three modes: skip (default), overwrite, ask
- Displays skipped files in summary

### Pairing Logic
- Files paired by alphabetical/natural sort order
- Not by matching filenames (though recommended)
- Warns user if image_stem != audio_stem (case-insensitive)

### Error Handling
- Comprehensive try/catch blocks
- Full traceback logging to error_log.txt
- Graceful degradation (continues processing other files on error)
- User-friendly error messages

### Multi-threading
- Uses ThreadPoolExecutor with max_workers = os.cpu_count()
- Processes multiple videos in parallel
- Each video creation is independent (no shared state)

## Output Behavior

### Video Naming
- Output videos named after audio file stem: `{audio_file.stem}.mp4`
- Ensures easy identification of source audio

### Video Properties
- Format: MP4 container
- Video codec: H.264 (libx264) or H.265 (libx265)
- Audio codec: AAC (default), MP3, or copy
- Resolution: Configurable height, width auto-calculated maintaining aspect ratio
- Duration: Matches audio file duration exactly

## Common Issues & Solutions

### "FFmpeg not found"
- Install FFmpeg and add to system PATH
- MoviePy looks for 'ffmpeg' command

### "Number of images doesn't match audio files"
- Ensure equal count of image and audio files
- Check for hidden files or wrong extensions

### "Pairing warnings"
- Files paired alphabetically, not by name matching
- Rename files to match if pairings are incorrect
- Use natural numbering (1, 2, 10 not 01, 02, 10)

### Processing slow
- Change encoding preset in config.ini (ultrafast → medium)
- Check threads setting (0 = use all cores)
- Lower resolution_height or video_bitrate

### Large file sizes
- Reduce resolution_height (1080 → 360)
- Lower video_bitrate
- Use slower encoding preset for better compression
- Change fps from 30 → 1 (static images don't need high FPS)

## Code Characteristics

### Style
- Comprehensive inline comments
- Docstrings for all functions
- User-friendly print statements with Unicode symbols (✓, ✗, ⚠, ⏭)
- Defensive programming (extensive validation)

### Error Recovery
- Creates missing directories automatically
- Regenerates config.ini if missing/corrupted
- Logs errors but continues processing remaining files
- Waits for user input before exiting (input("Press Enter..."))

### User Experience
- Preview of processing queue before execution
- Confirmation prompt (y/n)
- Progress indication (though not granular per-file)
- Summary statistics at end
- Helpful tips in error messages

## Potential Improvements (Not Requested)
- Progress bar for individual video encoding
- GUI interface
- Drag-and-drop support
- Automatic FFmpeg installation/bundling
- Preview thumbnails in processing queue
- Custom pairing mode (by name matching vs alphabetical)
- Batch size limiting (process N at a time)
- Output format options beyond MP4

## Development Notes

### Testing Approach
- Test with various image/audio format combinations
- Test with mismatched file counts
- Test resume capability (partial batch)
- Test with missing FFmpeg
- Test with corrupted config.ini
- Test natural sorting with various number patterns
- Test with very long audio files
- Test with unusual image aspect ratios

### Modification Guidelines
- Maintain backward compatibility with config.ini format
- Keep user-facing messages clear and helpful
- Add new config options to both config_generator.py and get_default_config()
- Update readme.md when adding features
- Log errors comprehensively for debugging
- Test with both absolute and relative paths
