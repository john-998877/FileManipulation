import os
import sys
import argparse
import json
import logging
from datetime import datetime
import time

try:
	from PIL import Image, ExifTags
except Exception:
	Image = None

import platform

def parse_exif_datetime(value):
	try:
		# EXIF date format: "YYYY:MM:DD HH:MM:SS"
		return datetime.strptime(value, "%Y:%m:%d %H:%M:%S")
	except Exception:
		return None

def get_exif_datetime(path):
	if Image is None:
		return None
	try:
		with Image.open(path) as img:
			exif = img._getexif()
			if not exif:
				return None
			# Map numeric tags to names
			tag_map = {}
			for tag, val in exif.items():
				name = ExifTags.TAGS.get(tag, tag)
				tag_map[name] = val
			for key in ("DateTimeOriginal", "DateTimeDigitized", "DateTime"):
				if key in tag_map:
					dt = parse_exif_datetime(tag_map[key])
					if dt:
						return dt
	except Exception:
		return None
	return None

def set_file_times(path, dt):
	"""Set file modification and creation times to dt (a datetime).
	Works on Windows (creation time) and other platforms (modification time).
	"""
	# Convert to POSIX timestamp (seconds since epoch). datetime.timestamp() assumes
	# naive datetimes are local time, which is appropriate for EXIF values.
	ts = dt.timestamp()
	# Set access and modified times
	os.utime(path, (ts, ts))

	# On Windows, also set creation time
	if platform.system() == "Windows":
		try:
			import ctypes
			from ctypes import wintypes

			# Constants
			GENERIC_WRITE = 0x40000000
			FILE_SHARE_READ = 0x00000001
			FILE_SHARE_WRITE = 0x00000002
			OPEN_EXISTING = 3
			FILE_ATTRIBUTE_NORMAL = 0x80

			class FILETIME(ctypes.Structure):
				_fields_ = [("dwLowDateTime", wintypes.DWORD), ("dwHighDateTime", wintypes.DWORD)]

			# Convert seconds since epoch to Windows FILETIME (100-ns intervals since 1601)
			windows_ts = int((ts + 11644473600) * 10000000)
			low = windows_ts & 0xFFFFFFFF
			high = windows_ts >> 32
			ft = FILETIME(low, high)

			CreateFileW = ctypes.windll.kernel32.CreateFileW
			SetFileTime = ctypes.windll.kernel32.SetFileTime
			CloseHandle = ctypes.windll.kernel32.CloseHandle

			handle = CreateFileW(path, GENERIC_WRITE, FILE_SHARE_READ | FILE_SHARE_WRITE, None, OPEN_EXISTING, FILE_ATTRIBUTE_NORMAL, None)
			if handle == -1:
				return False
			res = SetFileTime(handle, ctypes.byref(ft), ctypes.byref(ft), ctypes.byref(ft))
			CloseHandle(handle)
			return bool(res)
		except Exception:
			return False
	return True

def is_photo_file(name):
	ext = os.path.splitext(name)[1].lower()
	return ext in {".jpg", ".jpeg", ".tiff", ".tif"}

def process_directory(root, dry_run=False, verbose=False):
	changed = 0
	for dirpath, dirnames, filenames in os.walk(root):
		for fname in filenames:
			if not is_photo_file(fname):
				continue
			path = os.path.join(dirpath, fname)
			dt = get_exif_datetime(path)
			if not dt:
				if verbose:
					logging.info("No EXIF date for %s", path)
				continue
			try:
				# Compare current modification time to EXIF time
				current_mtime = os.path.getmtime(path)
			except Exception:
				current_mtime = None

			dt_ts = dt.timestamp()
			if current_mtime and abs(current_mtime - dt_ts) < 1:
				if verbose:
					logging.info("Timestamps already match for %s", path)
				continue

			if dry_run:
				logging.info("DRY RUN: would set times for %s to %s", path, dt.isoformat(sep=' '))
			else:
				success = set_file_times(path, dt)
				if success:
					logging.info("Updated times for %s -> %s", path, dt.isoformat(sep=' '))
					changed += 1
				else:
					logging.warning("Failed to set times for %s", path)
	return changed

def main():
	parser = argparse.ArgumentParser(description="Recursively set file timestamps from EXIF date-created metadata")
	parser.add_argument("path", nargs='?', default='.', help="Root path to process")
	parser.add_argument("--config", default='config.json', help="Path to JSON config file containing 'base_directory' or 'path'")
	parser.add_argument("--dry-run", action='store_true', help="Show changes without writing them")
	parser.add_argument("--verbose", action='store_true', help="Verbose logging")
	args = parser.parse_args()

	logging.basicConfig(level=logging.INFO if args.verbose else logging.WARNING, format='%(levelname)s: %(message)s')

	if Image is None:
		logging.error("Pillow not available. Install pillow: pip install pillow")
		sys.exit(1)

	# Determine root path: prefer JSON config 'base_directory' (or 'path') if present
	root = args.path
	cfg_path = args.config
	if cfg_path and os.path.exists(cfg_path):
		try:
			with open(cfg_path, 'r', encoding='utf-8') as fh:
				cfg = json.load(fh)
			base = cfg.get('base_directory') or cfg.get('path')
			if base:
				root = base
				logging.info("Using base directory from config: %s", root)
			else:
				logging.info("Config file found but no 'base_directory' or 'path' key; using CLI path: %s", root)
		except Exception as ex:
			logging.warning("Failed to read config %s: %s; using CLI path: %s", cfg_path, ex, root)
	else:
		if cfg_path and cfg_path != 'config.json':
			logging.warning("Config file not found: %s; using CLI path: %s", cfg_path, root)

	if not os.path.exists(root):
		logging.error("Path does not exist: %s", root)
		sys.exit(1)

	changed = process_directory(root, dry_run=args.dry_run, verbose=args.verbose)
	logging.info("Done. Files changed: %d", changed)

if __name__ == '__main__':
	main()

