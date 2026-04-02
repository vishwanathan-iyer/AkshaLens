"""
File Watcher Service
---------------------
Monitors the input_images/ folder and auto-processes new images.
"""

import time
import threading
from pathlib import Path
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

from app.config import INPUT_DIR, IMAGE_EXTENSIONS, logger


class ImageEventHandler(FileSystemEventHandler):
    """Handles new image files appearing in the input folder."""

    def __init__(self, process_callback):
        """
        Args:
            process_callback: Function to call with the image path.
        """
        super().__init__()
        self.process_callback = process_callback
        self._processing_lock = threading.Lock()
        self._recently_processed = set()

    def on_created(self, event):
        """Called when a file is created in the watched directory."""
        if event.is_directory:
            return

        filepath = Path(event.src_path)

        # Only process image files
        if filepath.suffix.lower() not in IMAGE_EXTENSIONS:
            return

        # Avoid duplicate processing
        if filepath.name in self._recently_processed:
            return

        # Wait briefly for file to finish writing
        time.sleep(1)

        # Verify file still exists and is not empty
        if not filepath.exists() or filepath.stat().st_size == 0:
            return

        with self._processing_lock:
            self._recently_processed.add(filepath.name)
            try:
                logger.info("New image detected: %s", filepath.name)
                self.process_callback(str(filepath))
            except Exception as e:
                logger.error("Auto-process failed for %s: %s", filepath.name, e)
            finally:
                # Allow re-processing after some time (e.g., if file is replaced)
                threading.Timer(
                    30, lambda: self._recently_processed.discard(filepath.name)
                ).start()


class FolderWatcher:
    """Manages the watchdog observer for the input images folder."""

    def __init__(self, process_callback):
        self.process_callback = process_callback
        self.observer = None
        self._running = False

    def start(self):
        """Start watching the input folder."""
        if self._running:
            logger.info("Folder watcher already running.")
            return

        # Ensure directory exists
        INPUT_DIR.mkdir(parents=True, exist_ok=True)

        handler = ImageEventHandler(self.process_callback)
        self.observer = Observer()
        self.observer.schedule(handler, str(INPUT_DIR), recursive=False)
        self.observer.daemon = True
        self.observer.start()
        self._running = True
        logger.info("Folder watcher started on: %s", INPUT_DIR)

    def stop(self):
        """Stop the folder watcher."""
        if self.observer and self._running:
            self.observer.stop()
            self.observer.join(timeout=5)
            self._running = False
            logger.info("Folder watcher stopped.")

    @property
    def is_running(self) -> bool:
        return self._running
