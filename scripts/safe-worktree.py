#!/usr/bin/env python3
"""Remove a named task worktree only after local integration and preservation."""
import argparse
import os
from pathlib import Path
import subprocess
import sys


def remove(repo, worktree, branch, integration):
    def git(*args):
        return subprocess.check_output(['git', '-C', str(repo), *args])

    repo, worktree = repo.resolve(), worktree.resolve()
    task_ref = 'refs/heads/' + branch
    base_ref = 'refs/heads/' + integration
    for ref in (task_ref, base_ref):
        git('check-ref-format', ref)
    records = git('worktree', 'list', '--porcelain', '-z').split(b'\0\0')
    expected = {os.fsencode(f'worktree {worktree}'), os.fsencode(f'branch {task_ref}')}
    owned = any(expected.issubset(record.split(b'\0')) for record in records)

    if not owned or branch == integration or worktree == repo:
        raise ValueError('worktree/branch ownership does not match the explicit task target')
    # Include ignored artifacts: a handoff does not become disposable because git ignores it.
    status = git('-C', str(worktree), 'status', '--porcelain', '--untracked-files=all', '--ignored')
    if status:
        raise ValueError('dirty, untracked or ignored artifacts remain; preserve them first')
    tracked = git('-C', str(worktree), 'ls-files', '-v', '-z')
    if any(entry[:1].islower() or entry.startswith(b'S ') for entry in tracked.split(b'\0')):
        raise ValueError('index flags can hide edits, inspect git ls-files -v before cleanup')
    task_commit = git('show-ref', '--verify', '--hash', task_ref).strip()
    base_commit = git('show-ref', '--verify', '--hash', base_ref).strip()
    if git('merge-base', task_commit, base_commit).strip() != task_commit:
        raise ValueError('task commits are not integrated into the selected integration branch')
    subprocess.run(['git', '-C', str(repo), 'worktree', 'remove', str(worktree)], check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo', type=Path, required=True)
    parser.add_argument('--worktree', type=Path, required=True)
    parser.add_argument('--branch', required=True)
    parser.add_argument('--integration', required=True)
    args = parser.parse_args()
    try:
        remove(args.repo, args.worktree, args.branch, args.integration)
    except (ValueError, OSError, subprocess.CalledProcessError) as error:
        print(f'BLOCKED: unsafe worktree cleanup\nWHY: {error}\nFIX: git -C {str(args.worktree)!r} status --short --ignored', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
