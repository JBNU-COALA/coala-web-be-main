#!/usr/bin/env python3
"""Create durable local S3 credentials/config without printing secrets."""
import os
import secrets
import subprocess
from pathlib import Path

root = Path(__file__).resolve().parents[1]
env = root / '.env'
text = env.read_text() if env.exists() else ''
values = dict(line.split('=', 1) for line in text.splitlines() if '=' in line and not line.startswith('#'))
defaults = {'APP_S3_ACCESS_KEY': 'GK' + secrets.token_hex(16),
            'APP_S3_SECRET_KEY': secrets.token_hex(32), 'APP_S3_BUCKET': 'coala-collected',
            'APP_S3_ENABLED': 'true', 'APP_S3_ENDPOINT': 'http://object-storage:3900',
            'APP_S3_REGION': 'garage'}
for key, value in defaults.items():
    if not values.get(key):
        text += f'\n{key}={value}'
        values[key] = value
env.write_text(text.rstrip() + '\n')
env.chmod(0o600)
config = Path(values.get('APP_OBJECT_CONFIG_PATH') or '/home/ubuntu/.config/coala/garage.toml')
config.parent.mkdir(parents=True, exist_ok=True)
if not config.exists():
    config.write_text((root / 'infra/media/garage.toml.example').read_text().replace(
        'GENERATED_BY_SETUP_SCRIPT', secrets.token_hex(32)))
    config.chmod(0o600)
compose = ['/snap/bin/docker', 'compose'] if Path('/snap/bin/docker').exists() else ['docker', 'compose']
docker = ['/snap/bin/docker'] if Path('/snap/bin/docker').exists() else ['docker']
network = 'coala-local-mtu1450'
if subprocess.run(docker + ['network', 'inspect', network], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode:
    subprocess.run(docker + ['network', 'create', '--driver', 'bridge', '--opt', 'com.docker.network.driver.mtu=1450', network], check=True, stdout=subprocess.DEVNULL)
subprocess.run(compose + ['up', '-d', 'object-storage'], cwd=root, check=True)
print('Local S3 configuration initialized; credentials retained in server .env.')
