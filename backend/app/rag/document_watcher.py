
from pathlib import Path
from threading import Timer, Lock

from watchdog.events import FileSystemEventHandler
from watchdog.observers import Observer

from backend.app.rag.vector_store import (
    KNOWLEDGE_BASE_DIR,
    sync_knowledge_base
)

from backend.app.rag.document_loader import SUPPORTED_FORMATS


# --------------------------------------------------
# 1. WATCHER CONFIGURATION
# --------------------------------------------------

DEBOUNCE_SECONDS = 2


# --------------------------------------------------
# 2. DOCUMENT EVENT HANDLER
# --------------------------------------------------

class KnowledgeBaseEventHandler(FileSystemEventHandler):

    def __init__(self):

        self.timer = None

        self.lock = Lock()

    # ----------------------------------------------
    # Check whether the event concerns a document
    # ----------------------------------------------

    def is_supported_file(self, path):

        if not path:
            return False

        return Path(path).suffix.lower() in SUPPORTED_FORMATS

    # ----------------------------------------------
    # Schedule synchronization
    # ----------------------------------------------

    def schedule_sync(self):

        with self.lock:

            if self.timer is not None:
                self.timer.cancel()

            self.timer = Timer(
                DEBOUNCE_SECONDS,
                self.run_sync
            )

            self.timer.daemon = True

            self.timer.start()

    # ----------------------------------------------
    # Run synchronization
    # ----------------------------------------------

    def run_sync(self):

        try:

            print("\nDocument changes detected.")

            result = sync_knowledge_base()

            print("Knowledge base synchronization completed.")

            print(f"Added: {result['added']}")
            print(f"Updated: {result['updated']}")
            print(f"Deleted: {result['deleted']}")
            print(f"Unchanged: {result['unchanged']}")

            if result["errors"]:

                print("Synchronization errors:")

                for error in result["errors"]:
                    print(error)

        except Exception as error:

            print(
                f"Knowledge base synchronization failed: {error}"
            )

        finally:

            with self.lock:
                self.timer = None

    # ----------------------------------------------
    # Handle filesystem events
    # ----------------------------------------------

    def on_any_event(self, event):

        if event.is_directory:
            return

        allowed_events = {
            "created",
            "modified",
            "deleted",
            "moved"
        }

        if event.event_type not in allowed_events:
            return

        source_path = getattr(
            event,
            "src_path",
            None
        )

        destination_path = getattr(
            event,
            "dest_path",
            None
        )

        relevant = (
            self.is_supported_file(source_path)
            or self.is_supported_file(destination_path)
        )

        if relevant:
            self.schedule_sync()


# --------------------------------------------------
# 3. START DOCUMENT WATCHER
# --------------------------------------------------

class KnowledgeBaseWatcher:

    def __init__(self):

        self.observer = Observer()

        self.event_handler = KnowledgeBaseEventHandler()

    def start(self):

        knowledge_base = Path(KNOWLEDGE_BASE_DIR)

        knowledge_base.mkdir(
            parents=True,
            exist_ok=True
        )

        self.observer.schedule(
            self.event_handler,
            str(knowledge_base),
            recursive=True
        )

        self.observer.start()

        print("TechStore document watcher started.")

        print(f"Monitoring: {knowledge_base}")

    def stop(self):

        self.observer.stop()

        self.observer.join()

        with self.event_handler.lock:

            if self.event_handler.timer is not None:

                self.event_handler.timer.cancel()

                self.event_handler.timer = None

        print("TechStore document watcher stopped.")


# --------------------------------------------------
# 4. WATCHER ENTRY POINT
# --------------------------------------------------

def start_document_watcher():

    watcher = KnowledgeBaseWatcher()

    watcher.start()

    return watcher
