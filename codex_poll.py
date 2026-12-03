"""Retry the most recent Codex exec task after its usage limit resets.
Run from the project directory: python codex_poll.py
"""
import subprocess
import time

POLL_SECONDS = 15 * 60
COMMAND = 'codex exec resume --last "Continue the unfinished task from where it stopped. Do not redo completed work."'
LIMIT_MARKERS = (
    'usage limit', 'rate limit', 'usage cap', 'quota exceeded',
    'limit reached', 'try again later', 'try again at',
    'too many requests', 'you have hit your limit',
)

while True:
    print('Trying to resume the latest Codex exec task...', flush=True)
    result = subprocess.run(
        COMMAND, shell=True, text=True,
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
        errors='replace',
    )
    output = result.stdout or ''
    print(output, flush=True)

    if result.returncode == 0:
        print('Codex finished this turn. Stopping.')
        break

    lower = output.lower()
    if 'already has an active writer' in lower or 'thread-store conflict' in lower:
        print('Session is open elsewhere. Close the other Codex process, then rerun this script.')
        break

    if not any(marker in lower for marker in LIMIT_MARKERS):
        print(f'Codex exited with code {result.returncode}, not a recognized usage-limit error. Stopping.')
        break

    print(f'Usage unavailable. Retrying in {POLL_SECONDS // 60} minutes...', flush=True)
    time.sleep(POLL_SECONDS)
