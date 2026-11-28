#!/usr/bin/env python3
"""Create durable local S3 credentials/config without printing secrets."""
import secrets
import subprocess
from pathlib import Path
from storage_config import external_storage, read_values, storage_compose_files


def configure_storage(root):
    env = root / '.env'
    text = env.read_text() if env.exists() else ''
    values = read_values(text)
    if external_storage(values):
        required = ('APP_S3_ACCESS_KEY', 'APP_S3_SECRET_KEY', 'APP_S3_BUCKET', 'APP_S3_REGION')
        missing = [key for key in required if not values.get(key)]
        if missing:
            raise ValueError('External S3 configuration missing: ' + ', '.join(missing))
        files = storage_compose_files(values.get('COMPOSE_FILE') or 'docker-compose.yml', values)
        lines = [line for line in text.splitlines() if line.split('=', 1)[0].strip() != 'COMPOSE_FILE']
        env.write_text('\n'.join(lines + ['COMPOSE_FILE=' + files]) + '\n')
        env.chmod(0o600)
        return False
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
    return True


def main():
    root = Path(__file__).resolve().parents[1]
    local = configure_storage(root)
    docker = ['/snap/bin/docker'] if Path('/snap/bin/docker').exists() else ['docker']
    network = 'coala-local-mtu1450'
    if subprocess.run(docker + ['network', 'inspect', network], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode:
        subprocess.run(docker + ['network', 'create', '--driver', 'bridge', '--opt', 'com.docker.network.driver.mtu=1450', network], check=True, stdout=subprocess.DEVNULL)
    if local:
        subprocess.run(docker + ['compose', 'up', '-d', 'object-storage'], cwd=root, check=True)
        print('Local S3 configuration initialized; credentials retained in server .env.')
    else:
        print('External S3 configuration retained; local Garage startup skipped.')


if __name__ == '__main__':
    main()
