# File: utilities/dump_repository_code.py
# Version: 1.2.0
# Last updated: 2026-01-12
# Description:
#   Utility to extract repository source code into a single text file
#   for review, analysis, or sharing with external tools.
#
#   Enhancements in v1.2.0:
#   - Added INCLUDED_FILES configuration:
#       * If INCLUDED_FILES is empty or None → dump entire repo (minus exclusions)
#       * If INCLUDED_FILES contains one or more paths → dump ONLY those files
#   - EXCLUDED_FILES and EXCLUDED_DIRECTORIES always take precedence
#   - Added META_BEGIN tag (paired with META_END) to clearly delimit each file
#   - Output is structured to be easy to scan and reason about

import os
from datetime import datetime

# --------------------------------------------------------------------------------------
# Configuration
# --------------------------------------------------------------------------------------

# Root of the repository (relative to where this script is executed)
REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

# Output file
OUTPUT_FILE = os.path.join(
    os.path.dirname(__file__),
    f"repo_code_dump_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
)

# ------------------------------------------------------------------------------
# INCLUDED FILES
#
# If this list is EMPTY or None:
#   → dump all repository files (except excluded ones)
#
# If this list contains one or more file paths:
#   → dump ONLY these files (still honoring exclusions)
#
# Paths must be relative to REPO_ROOT, using forward slashes.
# Example:
# INCLUDED_FILES = [
#     "app/routes/main.py",
#     "app/services/db.py",
#     "sharedlib/ingestion_signature.py",
#     "app/templates/upload_summary.html"
# ]
# ------------------------------------------------------------------------------

INCLUDED_FILES = []

# ------------------------------------------------------------------------------
# EXCLUDED DIRECTORIES (always excluded, no matter what)
# ------------------------------------------------------------------------------

EXCLUDED_DIRECTORIES = {
    ".git",
    "__pycache__",
    "venv",
    ".venv",
    "node_modules",
    "dist",
    "build",
    ".idea",
    ".vscode",
    "logs",
}

# ------------------------------------------------------------------------------
# EXCLUDED FILES (always excluded, no matter what)
# ------------------------------------------------------------------------------

EXCLUDED_FILES = {
    ".DS_Store",
    "dump_repository_code.py",  # prevent self-inclusion
}

# ------------------------------------------------------------------------------
# META TAGS
# ------------------------------------------------------------------------------

META_BEGIN = "===== META_BEGIN ====="
META_END = "===== META_END ====="

# --------------------------------------------------------------------------------------
# Helper functions
# --------------------------------------------------------------------------------------

def is_excluded(path: str) -> bool:
    """
    Determine whether a file or directory should be excluded.
    """
    parts = path.replace("\\", "/").split("/")
    for part in parts:
        if part in EXCLUDED_DIRECTORIES:
            return True
        if part in EXCLUDED_FILES:
            return True
    return False


def normalize_path(path: str) -> str:
    """
    Normalize path to forward-slash, repo-relative form.
    """
    return os.path.relpath(path, REPO_ROOT).replace("\\", "/")


def should_include_file(rel_path: str) -> bool:
    """
    Decide whether a file should be included based on INCLUDED_FILES.
    """
    if INCLUDED_FILES is None or len(INCLUDED_FILES) == 0:
        return True

    return rel_path in INCLUDED_FILES


# --------------------------------------------------------------------------------------
# Main dump logic
# --------------------------------------------------------------------------------------

def dump_repository_code() -> None:
    dumped_count = 0

    with open(OUTPUT_FILE, "w", encoding="utf-8") as out:
        out.write(f"# Repository Code Dump\n")
        out.write(f"# Generated: {datetime.now().isoformat()}\n")
        out.write(f"# Repository Root: {REPO_ROOT}\n\n")

        for root, dirs, files in os.walk(REPO_ROOT):
            # Prune excluded directories early
            dirs[:] = [
                d for d in dirs
                if not is_excluded(os.path.join(root, d))
            ]

            for filename in files:
                abs_path = os.path.join(root, filename)

                if is_excluded(abs_path):
                    continue

                rel_path = normalize_path(abs_path)

                if not should_include_file(rel_path):
                    continue

                try:
                    with open(abs_path, "r", encoding="utf-8") as f:
                        content = f.read()
                except Exception as e:
                    content = f"<< Unable to read file: {e} >>"

                out.write(f"{META_BEGIN}\n")
                out.write(f"FILE_PATH: {rel_path}\n")
                out.write(f"{META_END}\n\n")

                out.write(content)
                if not content.endswith("\n"):
                    out.write("\n")

                out.write("\n" + "=" * 80 + "\n\n")

                dumped_count += 1

        out.write(f"# End of dump. Files included: {dumped_count}\n")

    print(f"Repository code dump complete.")
    print(f"Output file: {OUTPUT_FILE}")
    print(f"Files included: {dumped_count}")


# --------------------------------------------------------------------------------------
# Entry point
# --------------------------------------------------------------------------------------

if __name__ == "__main__":
    dump_repository_code()
