# BatchPhotoManipulation

Recursively update photo file creation and modification timestamps based on EXIF metadata (`DateTimeOriginal`, `DateTimeDigitized`, or `DateTime`).

## Features

- **Recursive directory traversal** — automatically processes all subdirectories
- **EXIF metadata extraction** — reads photo date-created from EXIF tags
- **Timestamp synchronization** — updates file modification times (and Windows creation times)
- **Dry-run mode** — preview changes without modifying files
- **JSON configuration** — define base directory in `config.json`
- **Cross-platform** — works on Windows (with creation time support) and Unix-like systems
- **Graceful error handling** — logs issues without stopping processing

## Supported Formats

- JPEG (`.jpg`, `.jpeg`)
- TIFF (`.tif`, `.tiff`)

## Requirements

- Python 3.6+
- `Pillow` (PIL) — for EXIF reading and image handling

## Installation

1. Clone or download this project
2. Install dependencies:
   ```bash
   pip install pillow
   ```

## Configuration

Edit `config.json` to specify the base directory for photo processing:

```json
{
  "base_directory": "D:\\Temp\\PicasaExport"
}
```

- `base_directory` — root directory to recursively search for photos
- Alternative key: `path` (if `base_directory` is not present)

## Usage

### Basic Usage

Process photos using the directory specified in `config.json`:
```bash
python BatchPhotoManipulation.py
```

### Override with Command-Line Path

Process a specific directory, overriding `config.json`:
```bash
python BatchPhotoManipulation.py "C:\Users\John\Pictures"
```

### Dry-Run Mode

Preview all changes without modifying files:
```bash
python BatchPhotoManipulation.py --dry-run
```

### Verbose Logging

Show detailed information about every file processed:
```bash
python BatchPhotoManipulation.py --verbose
```

### Custom Config File

Use a different configuration file:
```bash
python BatchPhotoManipulation.py --config "myconfig.json"
```

### Combined Options

```bash
python BatchPhotoManipulation.py "C:\Photos" --dry-run --verbose --config "myconfig.json"
```

## How It Works

1. **Scans** the base directory and all subdirectories recursively
2. **Filters** for JPEG and TIFF files
3. **Extracts** EXIF `DateTimeOriginal` (or fallback tags)
4. **Compares** current file modification time to EXIF date (skips if already within 1 second)
5. **Updates** file modification time (and Windows creation time if applicable)
6. **Logs** results (success, skipped, or error)

## Behavior

- **Skips** files without EXIF metadata
- **Skips** files whose timestamps already match EXIF dates (within 1 second tolerance)
- **Logs** all operations at INFO level
- **Dry-run mode** shows what would happen without making changes
- **Verbose mode** logs every file processed (helpful for troubleshooting)

## Windows-Specific

On Windows, the script updates both modification time and creation time (file creation date). On other platforms, only the modification time is updated.

## Example Output

```
INFO: Using base directory from config: D:\Temp\PicasaExport
INFO: Updated times for D:\Temp\PicasaExport\2020\photo1.jpg -> 2020-06-15 14:32:45
INFO: Updated times for D:\Temp\PicasaExport\2021\photo2.jpg -> 2021-08-22 10:15:30
INFO: Done. Files changed: 2
```

## Troubleshooting

**"Pillow not available"**
- Install Pillow: `pip install pillow`

**"Path does not exist"**
- Check that `base_directory` in `config.json` or the CLI argument points to a valid directory

**"No EXIF date for..."** (verbose mode)
- The photo file has no EXIF metadata or the EXIF tags are corrupted
- File timestamps will not be updated

**Permission denied**
- Ensure you have write permissions on the files and directories

## License

Provide your license here (e.g., MIT, GPL, etc.)

## Author

John
