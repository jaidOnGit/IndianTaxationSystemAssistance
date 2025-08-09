import yaml

class KeyGenerator:
    def __init__(self, config=None):
        from cryptography.fernet import Fernet
        self.Fernet = Fernet
        self.config = config or {}

    def generate(self):
        key = self.Fernet.generate_key()
        save_path = self.config.get('fernet_key_path')
        if save_path:
            with open(save_path, 'w') as f:
                f.write(key.decode())
        print(key.decode())
        return key

def load_config(config_path='Application/config.yaml'):
    try:
        with open(config_path, 'r') as f:
            return yaml.safe_load(f)
    except Exception:
        return {}

if __name__ == "__main__":
    config = load_config()
    generator = KeyGenerator(config)
    generator.generate()