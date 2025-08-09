import yaml
import sys
import os
from datetime import datetime, timedelta, timezone

app_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.append(app_dir)
from generate_admin_token import AdminTokenGenerator

CONFIG_PATH = "Application/config.yaml"

def load_config(path=CONFIG_PATH):
    with open(path, 'r') as f:
        return yaml.safe_load(f)

def save_config(config, path=CONFIG_PATH):
    with open(path, 'w') as f:
        yaml.dump(config, f, default_flow_style=False)

def update_admin_token():
    config = load_config()
    secret_key = config.get('jwt_secret', 'secret')
    expire_minutes = 10  
    generator = AdminTokenGenerator(secret_key=secret_key, expire_minutes=expire_minutes)
    new_token = generator.generate()
    config['admin_token'] = new_token
    save_config(config)
    print("[INFO] admin_token updated in config.yaml")

if __name__ == "__main__":
    update_admin_token()
