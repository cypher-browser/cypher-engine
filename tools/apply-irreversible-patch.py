#!/usr/bin/env python3
#
# Copyright (C) 2026 by Clifford A. McCarthy
#
# Permission to use, copy, modify, and/or distribute this software for
# any purpose with or without fee is hereby granted.
#
# THE SOFTWARE IS PROVIDED "AS IS" AND THE AUTHOR DISCLAIMS ALL WARRANTIES
# WITH REGARD TO THIS SOFTWARE INCLUDING ALL IMPLIED WARRANTIES OF
# MERCHANTABILITY AND FITNESS. IN NO EVENT SHALL THE AUTHOR BE LIABLE FOR
# ANY SPECIAL, DIRECT, INDIRECT, OR CONSEQUENTIAL DAMAGES OR ANY DAMAGES
# WHATSOEVER RESULTING FROM LOSS OF USE, DATA OR PROFITS, WHETHER IN AN
# ACTION OF CONTRACT, NEGLIGENCE OR OTHER TORTIOUS ACTION, ARISING OUT
# OF OR IN CONNECTION WITH THE USE OR PERFORMANCE OF THIS SOFTWARE.
#

"""
Apply a patch created with --irreversible-delete.

This program will delete files that are removed in the patch, without
checking their content.  It only deletes the files from the workspace;
it does not register the files for deletion in the Git index.

The output of this program consists of the changes in modified and added
files, excluding the deletions.  The output should be piped to 'git am'
to apply the modifications.  The workspace deletions should then be
added to the commit by running 'git commit -a --amend --no-edit'.

Warning: This program attempts to check for malformed input that could
reference files outside the workspace, but if this program is used with
untrusted input, it may delete unintended files.
"""

import argparse
import os
import re
import subprocess
import sys


#
# An alternative approach would be to build a set of all known files
# with a single invocation of 'git ls-tree', but on a very large repo
# that can take a while to run.  Checking each file individually means
# more separate invocations of 'git', but the time scales with the size
# of the patch rather than the size of the repo.
#
def is_repo_file(repo_path, file_path):
    #
    # If the path exists in the current commit, this command prints it.
    # If it does not, this command prints nothing.  If the path is outside
    # the repo or some other error occurs, the command will exit non-zero
    # and this call will raise an exception.
    #
    ls_output = subprocess.check_output(
        ["git", "ls-files", "--", file_path],
        cwd=repo_path,
        encoding=sys.getdefaultencoding(),
    )
    # Remove trailing newline, if there was any output.
    ls_output = ls_output[:-1]
    if ls_output != file_path:
        return False
    return bool(ls_output)


def diff_chunks(file):
    chunk = []

    for line in file:
        if line.startswith("diff "):
            if chunk:
                yield chunk
                chunk = []
        chunk.append(line)
    yield chunk

def dry_delete(path):
    sys.stderr.write(f"dry run: remove {path}\n")

def irreversible_delete(path):
    os.remove(path)

def apply_delete(chunk, delete_action):
    #
    # This pattern is based on typical Git diff output.  File paths with
    # spaces or non-ASCII characters may produce unexpected results or
    # fail.
    #
    m = re.match(r"^diff --git a/+(.*) b/+\1$", chunk[0])
    if not m:
        raise Exception("Cannot parse chunk for deletion")

    path = m.group(1)

    if not is_repo_file(".", path):
        raise Exception("File not in repo: {}".format(path))

    delete_action(path)


def apply(path, dry_run):
    delete_action = dry_delete if dry_run else irreversible_delete
    with open(path) as f:
        for chunk in diff_chunks(f):
            if len(chunk) > 1 and chunk[1].startswith("deleted file mode "):
                apply_delete(chunk, delete_action)
                continue
            for line in chunk:
                sys.stdout.write(line)


def main():
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument(
        "file",
        metavar="FILE",
        help="patch file",
    )
    parser.add_argument(
        "--dry-run",
        action='store_true',
        help="dry run"
    )
    args = parser.parse_args()

    apply(args.file, args.dry_run)

if __name__ == "__main__":
    main()
