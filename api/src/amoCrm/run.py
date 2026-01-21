import os
from amocrm.v2 import tokens

def init_amocrm():
    try:
        from api.config import settings
    except ImportError:
        from config import settings

    # Определяем абсолютный путь к папке api, где лежат файлы токенов
    # amoRoistatTg/api/src/amoCrm/run.py -> amoRoistatTg/api/
    base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

    tokens.default_token_manager(
        client_id=settings.amoCliedID,
        client_secret=settings.amoClientSecret,
        subdomain=settings.amoSubdomain,
        redirect_url=settings.amoRedirectUrl,
        storage=tokens.FileTokensStorage(directory_path=base_dir),
    )

    tokens.default_token_manager.init(code=settings.amoInit, skip_error=True)
