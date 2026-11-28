"""Storage configuration shared by setup and server restore."""
from urllib.parse import urlsplit


def read_values(text):
    return {key.strip(): value.strip().strip('\"').strip("'")
            for line in text.splitlines() if '=' in line and not line.lstrip().startswith('#')
            for key, value in [line.split('=', 1)]}


def external_storage(values):
    endpoint = values.get('APP_S3_ENDPOINT', '').strip()
    if not endpoint:
        return False
    url = urlsplit(endpoint)
    if url.scheme not in ('http', 'https') or not url.hostname or url.username or url.password:
        raise ValueError('APP_S3_ENDPOINT must be an HTTP(S) URL without credentials')
    return url.hostname != 'object-storage'


def storage_compose_files(files, values):
    if external_storage(values):
        parts = files.split(':')
        if not any(part.rsplit('/', 1)[-1] in ('compose.storage-external.yml', 'storage-external.yml')
                   for part in parts):
            parts.append('compose.storage-external.yml')
        return ':'.join(parts)
    return files
