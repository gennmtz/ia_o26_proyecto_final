"""Arranque local para el proyecto del curso: `docker compose up --build` (ver compose.yaml).

    python tools/curso_arranque.py migrar   la llave local (si falta) y las migraciones
    python tools/curso_arranque.py web      la aplicación en 0.0.0.0:8000
    python tools/curso_arranque.py worker   el worker de la cola

La llave que cifra las claves de las artistas (GENEVIEVE_SECRET_KEY) vive en el volumen de
datos y se crea una sola vez: nunca está en el repositorio. Si hay un .env con la variable,
manda la del .env.
"""

import base64
import os
import subprocess
import sys
from pathlib import Path

LLAVE = Path("/app/data/private/llave-local")


def llave() -> str:
    if os.environ.get("GENEVIEVE_SECRET_KEY"):
        return os.environ["GENEVIEVE_SECRET_KEY"]
    if not LLAVE.exists() or not LLAVE.read_text().strip():
        LLAVE.parent.mkdir(parents=True, exist_ok=True)
        LLAVE.write_text(base64.urlsafe_b64encode(os.urandom(32)).decode())
        LLAVE.chmod(0o600)
    return LLAVE.read_text().strip()


def main(que: str) -> None:
    os.environ["GENEVIEVE_SECRET_KEY"] = llave()
    if que == "migrar":
        subprocess.run(["alembic", "upgrade", "head"], check=True)
        subprocess.run([sys.executable, "-m", "genevieve.cell_migration"], check=True)
    elif que == "web":
        os.environ.setdefault("GENEVIEVE_LISTEN_HOST", "0.0.0.0")
        os.execvp(sys.executable, [sys.executable, "-m", "genevieve.web"])
    elif que == "worker":
        os.execvp(sys.executable, [sys.executable, "-m", "genevieve.worker"])
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "")
