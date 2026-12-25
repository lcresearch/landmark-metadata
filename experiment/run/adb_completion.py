"""Completion records for the pinned Android collector and its two harnesses."""

import re


def require_completion(operation: str, stdout: bytes, stderr: bytes) -> None:
    """Validate captured output separately from the command's exit code.

    Only recognize known transcripts. In particular both harnesses finish with
    code zero even when result.json records a caught consumer exception.
    """
    lines = stdout.splitlines()
    if operation == 'install':
        # A plain or streamed install ends at Success. In the saved incremental
        # installs adb adds progress messages on both output streams.
        if not stderr and lines in ([b'Success'], [b'Performing Streamed Install', b'Success']):
            return
        if (len(lines) == 4 and lines[:3] == [
                b'Serving...', b'Performing Incremental Install', b'Success'] and
                re.fullmatch(rb'Install command complete in [0-9]+ ms', lines[3]) and
                stderr.splitlines() in ([], [b'All files should be loaded. Notifying the device.'])):
            return
    elif operation == 'clear_previous_evidence':
        if not stdout and not stderr:
            return
    elif operation == 'instrumentation':
        if not stderr and lines == [
                b'INSTRUMENTATION_RESULT: evidence=files/evidence/result.json',
                b'INSTRUMENTATION_CODE: 0']:
            return
    else:
        raise ValueError('Unknown ADB operation: ' + operation)
    raise ValueError('Missing or unexpected ADB completion output for ' + operation)


def checked_device_run(run):
    """Check the captured transcript before allowing the next collector step."""
    def checked(command, log, **options):
        result = run(command, log, **options)
        if log.name in ('install', 'clear_previous_evidence', 'instrumentation'):
            if result.returncode != 0:
                raise ValueError(f'{log.name} exited {result.returncode}')
            require_completion(log.name, result.stdout, result.stderr)
        return result
    return checked
