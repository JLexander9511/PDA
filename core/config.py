# core/config.py
import json
import os

CONFIG_FILE = "user_config.json"

def is_user_registered() -> bool:
    """Verifica si el perfil local ya existe."""
    return os.path.exists(CONFIG_FILE)

def save_user(name: str):
    """Guarda el nombre del usuario y crea la configuración base."""
    data = {"name": name.strip()}
    with open(CONFIG_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=4)

def get_user_name() -> str:
    """Retorna el nombre del usuario si existe."""
    if is_user_registered():
        with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
            data = json.load(f)
            return data.get("name", "Usuario")
    return ""