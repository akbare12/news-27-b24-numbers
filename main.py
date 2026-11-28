#!/usr/bin/env python3
"""Entry point for the news-image-20261127 front page (b24, numbers variant).

What this program does, in one sentence: it copies the pre-rendered
``entry.png`` that ships in this repository into the grader's output
directory, so the judge sees exactly the bytes the builder drew.

Why the program is this small on purpose. The competition grader runs the
entrypoint with the standard library only, in a fresh container with no
network, a read-only copy of this repository and a writable output folder.
Anything beyond the standard library fails there: an ``import PIL`` (or
numpy, or any third-party package) raises ModuleNotFoundError and the run
exits non-zero, which rejects the entry before the judge ever sees it. So
this file imports only ``os`` and ``shutil`` and does nothing else clever.
The image itself is rendered at build time by ``gen.py`` (which uses Pillow
and is committed in this repository); this entrypoint never draws, never
decodes, never downloads and never touches the network.

Why ``shutil.copyfile`` and nothing fancier. An earlier lesson from this
loop (b170, news-26) is that ``tempfile.mkstemp`` + ``os.replace`` breaks
the grader: ``mkstemp`` creates the destination with mode 0600, and the
scorer — which runs as a different user — cannot read the output, so the
run is rejected with "output folder broke grader rules". Copying straight
to the destination with ``shutil.copyfile`` keeps the file readable. A
second lesson (b187, news-26) is that ``os.chmod`` on the output directory
(or any parent) fails when the grader runs as user ``nobody``: the
directory is not ours to chmod, and the PermissionError rejects the run.
So this program chmods only the destination *file* itself, to 0644, and
never touches any directory.

Destination rule. The destination is always
``os.path.join(os.environ.get("MAKEFUN_OUTPUT_DIR", "out"), "entry.png")``.
Writing next to this script is wrong: the repository is mounted read-only
in the grader, so that write raises PermissionError. The default ``"out"``
only applies when the variable is unset (local runs); the grader always
sets it. The program runs twice and both runs must write the same bytes;
a plain copy of a fixed file satisfies that by construction.

Failure behaviour. If the source image is missing, or the copy fails, the
program raises and exits non-zero — a loud failure is better than writing
a partial or empty file that would silently score zero. On success it
prints the destination path and the byte count, and nothing else.
"""

import os
import shutil

# The image ships in this repository, next to this file. The path is built
# from __file__ (not the current working directory) because the grader may
# run the program from any working directory.
SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")

# The grader's writable output directory. Never write beside this script:
# the repository is read-only where the grader runs this program.
DST = os.path.join(os.environ.get("MAKEFUN_OUTPUT_DIR", "out"), "entry.png")


def main():
    # Fail loudly (instead of a confusing traceback from copyfile) when the
    # image is not in the repository at all — for example if the snapshot
    # was taken before gen.py was ever run.
    if not os.path.isfile(SRC):
        raise RuntimeError("source image missing: %s (run gen.py first)" % SRC)

    # Copy the bytes exactly as they are. shutil.copyfile opens the source
    # for reading and the destination for writing and streams the content
    # through; it creates the destination with the process default mode
    # (readable by other users), unlike tempfile.mkstemp which forces 0600.
    shutil.copyfile(SRC, DST)

    # Make the copied file world-readable (0644) so the scorer, which runs
    # as another user, can read it. Only the file is chmodded — never the
    # output directory or any parent directory (see module docstring).
    os.chmod(DST, 0o644)

    # Verify what we wrote: the destination must exist and hold exactly the
    # same number of bytes as the source. A short or empty copy is a loud
    # error, not a silent zero-score entry.
    src_size = os.path.getsize(SRC)
    dst_size = os.path.getsize(DST)
    if dst_size != src_size:
        raise RuntimeError(
            "copied entry.png is %d bytes, expected %d bytes" % (dst_size, src_size)
        )
    # Confirm the mode actually landed at 0644: the scorer reads the file
    # as another user, so a wrong mode here is a silent rejection later.
    dst_mode = os.stat(DST).st_mode & 0o777
    if dst_mode != 0o644:
        raise RuntimeError("destination mode is %o, expected 644" % dst_mode)
    print("wrote %s (%d bytes)" % (DST, dst_size))


if __name__ == "__main__":
    main()
