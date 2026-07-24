import os
import sys
import logging
from logging.handlers import RotatingFileHandler
from config import CONFIG_DIR

LOG_DIR = os.path.join(CONFIG_DIR, "logs")
LOG_FILE = os.path.join(LOG_DIR, "harvis.log")
DEBUG_FILE = os.path.join(LOG_DIR, "harvis_debug.log")


def setup_logging(verbose: bool = False):
    os.makedirs(LOG_DIR, exist_ok=True)

    root = logging.getLogger("harvis")
    root.setLevel(logging.DEBUG if verbose else logging.INFO)
    root.handlers.clear()

    fmt = logging.Formatter("%(asctime)s [%(levelname)s] %(name)s: %(message)s")

    info_handler = RotatingFileHandler(LOG_FILE, maxBytes=1024 * 1024, backupCount=3)
    info_handler.setLevel(logging.INFO)
    info_handler.setFormatter(fmt)
    root.addHandler(info_handler)

    debug_handler = RotatingFileHandler(DEBUG_FILE, maxBytes=5 * 1024 * 1024, backupCount=2)
    debug_handler.setLevel(logging.DEBUG)
    debug_handler.setFormatter(fmt)
    root.addHandler(debug_handler)

    if verbose:
        console = logging.StreamHandler(sys.stdout)
        console.setLevel(logging.DEBUG)
        console.setFormatter(logging.Formatter("[harvis] %(message)s"))
        root.addHandler(console)

    return root


def get_logger(name: str):
    return logging.getLogger(f"harvis.{name}")
