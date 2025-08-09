import yaml
import threading
import subprocess
import sys
import os

class ConfigManager:
    def __init__(self, config_path="Application/config.yaml"):
        self.config = self.load_config(config_path)
        for p in self.config.get("python_paths", []):
            sys.path.append(p)

    def load_config(self, path):
        with open(path, "r") as f:
            return yaml.safe_load(f)

class DatabaseManager:
    def __init__(self, db_path="Application/secure_data/tax_data.db"):
        self.db_path = db_path

    def is_initialized(self):
        import sqlite3
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='tax_records';")
        result = cursor.fetchone()
        conn.close()
        return bool(result)

    def initialize(self):
        try:
            from Application.database.session import init_db
            init_db()
            print("[INFO] Database schema initialized.")
        except Exception as e:
            print(f"[ERROR] Database initialization failed: {e}")
            return False
        return True

class TaxAppRunner:
    def __init__(self, config_path="Application/config.yaml"):
        self.config_manager = ConfigManager(config_path)
        self.config = self.config_manager.config
        self.db_manager = DatabaseManager()

    def ensure_db_initialized(self):
        if not self.db_manager.is_initialized():
            print("[INFO] Initializing database schema...")
            return self.db_manager.initialize()
        else:
            print("[INFO] Database schema already initialized.")
            return True

    def run_uvicorn(self):
        cmd = [
            self.config["python_path"], "-m", "uvicorn",
            f"{self.config['main_module']}:app",
            "--reload",
            "--host", self.config["host"],
            "--port", str(self.config["port"]),
            "--app-dir", self.config["app_dir"]
        ]
        subprocess.run(cmd)

    def cleanup_pycache(self):
        if self.config.get('clear_pycache', False):
            import os
            import shutil
            paths_to_delete = [
                'Application/__pycache__',
                'Application/database/__pycache__',
                'Application/database/models/__pycache__',
                'Application/utils/__pycache__'
            ]
            for rel_path in paths_to_delete:
                abs_path = os.path.abspath(rel_path)
                if os.path.exists(abs_path):
                    try:
                        shutil.rmtree(abs_path)
                        print(f"[INFO] Removed {abs_path}")
                    except Exception as e:
                        print(f"[WARN] Could not remove {abs_path}: {e}")

    def start(self):
        try:
            if self.ensure_db_initialized():
                t = threading.Thread(target=self.run_uvicorn)
                t.start()
                t.join()  # Wait for server thread to finish
            else:
                print("[FATAL] Uvicorn server not started due to DB initialization error.")
        except KeyboardInterrupt:
            print("[INFO] KeyboardInterrupt detected. Cleaning up...")
        finally:
            self.cleanup_pycache()

if __name__ == "__main__":
    runner = TaxAppRunner()
    runner.start()
