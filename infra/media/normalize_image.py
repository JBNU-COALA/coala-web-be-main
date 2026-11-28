"""Disposable native image decoder; emits only normalized JPEG bytes."""
import resource
import sys

from worker import normalize


def main():
    # RLIMIT_DATA also bounds anonymous mmap allocations on Linux. Keep room for
    # shared decoder libraries while limiting the actual image working set.
    resource.setrlimit(resource.RLIMIT_DATA, (160 * 1024 ** 2, 160 * 1024 ** 2))
    resource.setrlimit(resource.RLIMIT_AS, (512 * 1024 ** 2, 512 * 1024 ** 2))
    resource.setrlimit(resource.RLIMIT_CPU, (60, 60))
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    try:
        data = sys.stdin.buffer.read(12_000_001)
        if len(data) > 12_000_000:
            raise ValueError('Image exceeds download limit')
        payload, _, _ = normalize(data)
        sys.stdout.buffer.write(payload)
    except Exception as error:
        print(type(error).__name__, file=sys.stderr)
        raise SystemExit(1)


if __name__ == '__main__':
    main()
