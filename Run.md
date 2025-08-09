One Time Setup -
cd Application & python -m venv venv & cd ..
Application\venv\Scripts\python.exe -m pip install -r .\Application\requirements.txt
Application\venv\Scripts\python.exe .\generate_key.py

Every New Run
Application\venv\Scripts\python.exe .\Application\update_admin_token.py
Application\venv\Scripts\python.exe .\run.py