"""Shared paths and credentials for manually invoked server operations."""
import os
from pathlib import Path
from urllib.parse import urlsplit

REPO_ROOT = Path(__file__).resolve().parents[2]
OPS_DATA = Path(os.environ.get('COALA_OPS_DATA', REPO_ROOT / '.migration/ops'))
CONTEST_DATA = Path(os.environ.get('COALA_CONTEST_DATA', os.environ.get('DISCOVERY_ROOT', '/contest-data')))
os.environ['DISCOVERY_ROOT'] = str(CONTEST_DATA)
OPS_DATA.mkdir(parents=True, exist_ok=True, mode=0o700)


def database_environment():
    """Default to read-only; mutation tools must explicitly enable writes."""
    path = Path(os.environ.get('COALA_ENV_FILE', REPO_ROOT / '.env'))
    cfg = {}
    for line in path.read_text().splitlines():
        if line.strip() and not line.lstrip().startswith('#') and '=' in line:
            key, value = line.split('=', 1)
            cfg[key.strip()] = value.strip().strip('"').strip("'")
    url = urlsplit(cfg['DB_URL'].removeprefix('jdbc:'))
    if url.scheme != 'postgresql' or not url.hostname:
        raise ValueError('Expected JDBC PostgreSQL DB_URL')
    return dict(os.environ, PGHOST=url.hostname, PGPORT=str(url.port or 5432),
                PGDATABASE=url.path.lstrip('/'), PGUSER=cfg['DB_USERNAME'],
                PGPASSWORD=cfg['DB_PASSWORD'], PGCONNECT_TIMEOUT='15',
                PGOPTIONS='-c default_transaction_read_only=on')
