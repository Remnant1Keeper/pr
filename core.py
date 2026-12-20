from pathlib import Path
import os
import json
import re
import copy
import tempfile
import shutil
import sys
from datetime import datetime, timezone
from dotenv import load_dotenv
from openai import OpenAI

# ==========================
# Пути и директории
# ==========================

RESOURCE_DIR = Path(getattr(sys, '_MEIPASS', Path(__file__).resolve().parent))

def _data_directory() -> Path:
    override = os.getenv('VECTORAI_DATA_DIR')
    if override: return Path(override).expanduser()
    if not getattr(sys, 'frozen', False): return Path(__file__).resolve().parent
    if sys.platform == 'win32': return Path(os.getenv('LOCALAPPDATA') or (Path.home() / 'AppData' / 'Local')) / 'VectorAI'
    if sys.platform == 'darwin': return Path.home() / 'Library' / 'Application Support' / 'VectorAI'
    return Path(os.getenv('XDG_DATA_HOME') or (Path.home() / '.local' / 'share')) / 'VectorAI'

BASE_DIR = _data_directory()

CONFIG_DIR = BASE_DIR / "config"
DATA_DIR = BASE_DIR / "data"
CHATS_DIR = DATA_DIR / "chats"
MODELS_DIR = DATA_DIR / "models"
PROMPTS_DIR = DATA_DIR / "prompts"
ASSETS_DIR = BASE_DIR / "assets"
BACKGROUNDS_DIR = ASSETS_DIR / "backgrounds"
THEMES_DIR = ASSETS_DIR / "themes"
LOGS_DIR = BASE_DIR / "logs"

CONFIG_FILE = CONFIG_DIR / "config.json"

def ensure_directories() -> None:
    """Создаёт все нужные директории, если их нет."""
    for d in [
        CONFIG_DIR,
        DATA_DIR,
        CHATS_DIR,
        MODELS_DIR,
        PROMPTS_DIR,
        ASSETS_DIR,
        BACKGROUNDS_DIR,
        THEMES_DIR,
        LOGS_DIR,
    ]:
        os.makedirs(d, exist_ok=True)

DEFAULT_CONFIG = {
    "version": 1,
    # короткое имя модели, которой пользуемся по умолчанию
    "default_model": "free",
    # доступные модели
    "models": {
        # Owl Alpha — нулевая стоимость, идеален как дефолт [web:344][web:346][web:295][web:275]
        "owl": {
            "id": "openrouter/owl-alpha",
            "label": "Owl Alpha",
        },
        # NVIDIA Nemotron 3 Nano Omni (free) [web:347][web:349][web:295]
        "nemotron": {
            "id": "nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free",
            "label": "Nemotron 3 Nano Omni (free)",
        },
        "free": {
            "id": "openrouter/free",
            "label": "OpenRouter Free (router)",
        },
        "gpt4omini": {
            "id": "openai/gpt-4o-mini",
            "label": "GPT-4o Mini",
        },
    },
    "default_prompt": "default",
    "prompts": {
        "default": {
            "label": "Обычный",
            "text": "",
        },
        # пример второго промпта — потом сможешь редактировать через GUI
        "coder": {
            "label": "Кодер",
            "text": "Ты помощник-программист. Отвечай кратко и по делу, с упором на код.",
        },
    },
    "max_history_messages": 20,
    "ui": {
        "theme": "dark",
        "background_image": None,
        "language": "ru",
    },
    "paths": {
        "chats_dir": str(CHATS_DIR),
        "models_dir": str(MODELS_DIR),
        "prompts_dir": str(PROMPTS_DIR),
        "backgrounds_dir": str(BACKGROUNDS_DIR),
    },
}

def _write_json_atomic(path: Path, data: dict) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp_name = None
    try:
        with tempfile.NamedTemporaryFile('w', encoding='utf-8', dir=path.parent, prefix='.' + path.name + '.', suffix='.tmp', delete=False) as f:
            tmp_name = f.name
            json.dump(data, f, ensure_ascii=False, indent=4)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp_name, path)
        tmp_name = None
    finally:
        if tmp_name:
            try: os.unlink(tmp_name)
            except OSError: pass

def save_config(config: dict) -> None:
    ensure_directories()
    _write_json_atomic(CONFIG_FILE, config)

def load_config() -> dict:
    """Не затирает повреждённый конфиг без предварительной резервной копии."""
    ensure_directories()
    if not CONFIG_FILE.exists():
        data = copy.deepcopy(DEFAULT_CONFIG)
        save_config(data)
        return data
    try:
        with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
            data = json.load(f)
        if not isinstance(data, dict):
            raise ValueError('Корень конфигурации должен быть объектом')
    except (json.JSONDecodeError, UnicodeDecodeError, ValueError):
        from uuid import uuid4
        backup = CONFIG_FILE.with_name('config.corrupt.' + uuid4().hex[:10] + '.json')
        shutil.copy2(CONFIG_FILE, backup)  # Если не удалось сохранить копию — не перезаписывать.
        data = copy.deepcopy(DEFAULT_CONFIG)
        save_config(data)
        return data
    merged = copy.deepcopy(DEFAULT_CONFIG)
    merged.update(data)
    return merged

def init_project() -> dict:
    """Готовит директории и конфиг, возвращает config."""
    ensure_directories()
    config = load_config()
    return config

def pretty_name(path: str | Path) -> str:
    """Красивое имя файла без расширения."""
    p = Path(path)
    return p.stem

def auto_title_from_message(text: str) -> str:
    """Делает короткое название чата из первого сообщения."""
    text = text.strip()
    if not text:
        return "Новый чат"

    words = text.split()
    title_words = words[:4]
    title = " ".join(title_words)

    title = title[:40]
    title = re.sub(r"\s+", " ", title)

    return title.capitalize()

def now_iso() -> str:
    return datetime.now().astimezone().isoformat(timespec="seconds")

def create_chat(title: str = "Новый чат") -> dict:
    """Создаёт структуру нового чата (данные в памяти)."""
    chat_data = {
        "title": title,
        "created_at": now_iso(),
        "messages": [],
    }
    return chat_data

def chat_file_path(title: str) -> Path:
    """Путь к файлу чата по названию."""
    safe = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", title).strip(" .").replace(" ", "_") or "chat"
    return CHATS_DIR / f"{safe}.json"

def save_chat(chat_file: Path | str, chat_data: dict) -> None:
    ensure_directories()
    _write_json_atomic(Path(chat_file), chat_data)

def load_chat(chat_file: Path | str) -> dict:
    chat_file = Path(chat_file)
    with open(chat_file, "r", encoding="utf-8") as f:
        return json.load(f)

def list_json_files(directory: Path | str) -> list[Path]:
    directory = Path(directory)
    if not directory.exists():
        return []
    return sorted(directory.glob("*.json"))

def rename_chat(old_file: Path | str, new_title: str) -> Path:
    """Переименовывает файл чата и обновляет title внутри."""
    old_file = Path(old_file)
    chat_data = load_chat(old_file)
    chat_data["title"] = new_title
    new_path = chat_file_path(new_title)
    if new_path != old_file and new_path.exists():
        from uuid import uuid4
        new_path = new_path.with_name(new_path.stem + "_" + uuid4().hex[:8] + ".json")
    save_chat(new_path, chat_data)
    if old_file.exists() and old_file != new_path:
        old_file.unlink()
    return new_path

def add_message(chat_data: dict, role: str, content: str) -> None:
    chat_data.setdefault("messages", [])
    chat_data["messages"].append(
        {
            "role": role,
            "content": content,
            "created_at": now_iso(),
        }
    )

def trim_messages(chat_data: dict, max_messages: int) -> None:
    msgs = chat_data.get("messages", [])
    if len(msgs) > max_messages:
        chat_data["messages"] = msgs[-max_messages:]

def build_messages(chat_data: dict, system_prompt: str | None = None) -> list[dict]:
    msgs = []
    if system_prompt:
        msgs.append({"role": "system", "content": system_prompt})
    msgs.extend(chat_data.get("messages", []))
    return msgs

def get_chat_stats(chat_data: dict) -> dict:
    messages = chat_data.get("messages", [])
    total = len(messages)
    user_count = sum(1 for m in messages if m.get("role") == "user")
    assistant_count = sum(1 for m in messages if m.get("role") == "assistant")

    created_at = chat_data.get("created_at")
    last_at = None
    if messages:
        last_at = messages[-1].get("created_at")

    return {
        "title": chat_data.get("title", "Новый чат"),
        "total_messages": total,
        "user_messages": user_count,
        "assistant_messages": assistant_count,
        "created_at": created_at,
        "last_message_at": last_at,
    }

def list_models(config: dict) -> dict:
    return config.get("models", {})

def set_default_model(config: dict, short_name: str) -> dict:
    models = config.get("models", {})
    if short_name not in models:
        raise ValueError(f"Неизвестная модель: {short_name}")
    config["default_model"] = short_name
    save_config(config)
    return config

KEYRING_SERVICE = 'VectorAI.OpenRouter'
KEYRING_ACCOUNT = 'default'

def _credential_store():
    import keyring
    backend = keyring.get_keyring()
    module = type(backend).__module__
    # Never silently fall back to a plaintext third-party keyring.
    allowed = ('keyring.backends.Windows', 'keyring.backends.macOS', 'keyring.backends.SecretService')
    if not any(module.startswith(prefix) for prefix in allowed):
        raise RuntimeError('No supported OS credential store is available.')
    return backend

def set_openrouter_key(key: str) -> None:
    key = key.strip()
    if not key: raise ValueError('The key is empty.')
    _credential_store().set_password(KEYRING_SERVICE, KEYRING_ACCOUNT, key)

def clear_openrouter_key() -> None:
    store = _credential_store()
    if store.get_password(KEYRING_SERVICE, KEYRING_ACCOUNT):
        store.delete_password(KEYRING_SERVICE, KEYRING_ACCOUNT)

def get_openrouter_key() -> str | None:
    try:
        key = _credential_store().get_password(KEYRING_SERVICE, KEYRING_ACCOUNT)
        if key: return key
    except Exception:
        pass
    # Local development / advanced fallback. This file is never bundled or committed.
    load_dotenv(BASE_DIR / '.env', override=False)
    return os.getenv('OPENROUTER_API_KEY') or None

def get_client(config: dict):
    key = get_openrouter_key()
    if not key:
        raise ValueError('OpenRouter API key is not set. Open Settings → OpenRouter API key.')
    return OpenAI(
        base_url='https://openrouter.ai/api/v1',
        api_key=key,
        default_headers={'X-Title': 'Vector AI'},
    )

def ask_model(client, model_data: dict, messages: list[dict]) -> str:
    config = load_config()
    models_cfg = config.get("models", {})

    # короткое имя модели (ключ)
    key = model_data.get("name") or config.get("default_model", "owl")

    model_info = models_cfg.get(key)
    if isinstance(model_info, dict):
        model_full = model_info.get("id", key)
    else:
        # на случай старого формата (строка)
        model_full = str(model_info) if model_info else key

    completion = client.chat.completions.create(
        model=model_full,
        messages=messages,
        max_tokens=512,
    )

    return completion.choices[0].message.content
# Local and streaming providers share the existing model configuration.
def ollama_list(url='http://127.0.0.1:11434'):
    import urllib.request
    with urllib.request.urlopen(url.rstrip('/') + '/api/tags', timeout=5) as response:
        return [x['name'] for x in json.load(response).get('models', []) if x.get('name')]

def provider_messages(messages, local=False):
    import base64, mimetypes
    result = []
    for m in messages:
        role, content = m.get('role'), m.get('content')
        if role not in ('user', 'assistant', 'system'): continue
        if isinstance(content, str):
            if content.strip(): result.append({'role': role, 'content': content})
        elif isinstance(content, dict) and content.get('type') == 'image' and content.get('path'):
            path = Path(content['path'])
            encoded = base64.b64encode(path.read_bytes()).decode('ascii')
            if local: result.append({'role': role, 'content': '', 'images': [encoded]})
            else:
                mime = mimetypes.guess_type(path.name)[0] or 'image/png'
                result.append({'role': role, 'content': [{'type': 'image_url', 'image_url': {'url': f'data:{mime};base64,{encoded}'}}]})
    return result

def stream_model(config, model_info, messages, stop, think_mode=None):
    import urllib.request, urllib.error
    local = isinstance(model_info, dict) and model_info.get('provider') == 'ollama'
    model = model_info.get('id', '') if isinstance(model_info, dict) else str(model_info)
    if not model: raise ValueError('Не указана модель.')
    messages = provider_messages(messages, local)
    if local:
        url = config.get('ollama_url', 'http://127.0.0.1:11434').rstrip('/') + '/api/chat'
        payload = {'model': model, 'messages': messages, 'stream': True}
        if think_mode in ('on', 'off'):
            payload['think'] = think_mode == 'on'
        request = urllib.request.Request(url, data=json.dumps(payload).encode(), headers={'Content-Type':'application/json'}, method='POST')
        try:
            with urllib.request.urlopen(request, timeout=30) as response:
                for line in response:
                    if stop.is_set(): break
                    data = json.loads(line)
                    if data.get('error'): raise RuntimeError(str(data['error']))
                    message = data.get('message') or {}
                    thinking = message.get('thinking') or ''
                    text = message.get('content') or ''
                    if thinking: yield ('thinking', thinking)
                    if text: yield ('answer', text)
                    if data.get('done'): break
        except urllib.error.HTTPError as e:
            raise RuntimeError(f'HTTP {e.code}: {e.read(4096).decode("utf-8", "replace")}') from e
    else:
        client = get_client(config)
        kwargs = {'model': model, 'messages': messages, 'stream': True, 'timeout': 30, 'max_tokens': 512 if think_mode == 'off' else 2048}
        if think_mode in ('on', 'off'):
            kwargs['extra_body'] = {'reasoning': {'enabled': think_mode == 'on'}}
        saw_answer = False
        finish_reason = None
        with client.with_options(max_retries=0).chat.completions.create(**kwargs) as stream:
            for event in stream:
                if stop.is_set(): break
                if not event.choices: continue
                choice = event.choices[0]
                finish_reason = getattr(choice, 'finish_reason', None) or finish_reason
                delta = choice.delta
                reasoning = getattr(delta, 'reasoning', None) or getattr(delta, 'reasoning_content', None)
                if not isinstance(reasoning, str): reasoning = ''
                if not reasoning:
                    details = getattr(delta, 'reasoning_details', None) or []
                    fragments = []
                    for detail in details:
                        detail = detail if isinstance(detail, dict) else (detail.model_dump() if hasattr(detail, 'model_dump') else {})
                        if detail.get('type') in ('reasoning.text', 'reasoning.summary'):
                            value = detail.get('text') or detail.get('summary')
                            if isinstance(value, str): fragments.append(value)
                    reasoning = ''.join(fragments)
                if reasoning: yield ('thinking', reasoning)
                text = getattr(delta, 'content', None) or ''
                if isinstance(text, str) and text:
                    saw_answer = True
                    yield ('answer', text)
        if finish_reason == 'length' and not saw_answer and not stop.is_set():
            raise RuntimeError('Лимит токенов исчерпан до появления ответа. Модель могла потратить его на мышление.')
