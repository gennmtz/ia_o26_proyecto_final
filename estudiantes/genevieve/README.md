# Genevieve

Un agente de estrategia creativa para artistas independientes. Mira su obra (fotos, videos, música), conoce su perfil y sus límites, y propone publicaciones para Instagram ya editadas. **Nunca publica nada**: cada propuesta queda pendiente hasta que la artista la aprueba, la edita o la rechaza.

- **Demo en vivo:** <https://meetgenevieve.com> (PWA instalable).
- **Proyecto de tesis** (ITAM). La documentación completa, paso por paso, está en `docs/GENEVIEVE_LEARNING_LOG.md`; el README original del proyecto, en `README_GENEVIEVE.md`.

## Cómo correrlo

```bash
docker compose up --build
```

Luego:

1. Abre <http://localhost:8000> y escribe cualquier correo en «Entrar».
2. En modo local no se manda correo: el enlace para entrar aparece en el registro de la web.

   ```bash
   docker compose logs web | grep -o 'http://localhost:8000/entrar/enlace[^ ]*' | tail -1
   ```

3. Crea tu perfil (con al menos un límite) y sube material en la biblioteca.
4. Para que Genevieve conteste, conecta una clave de OpenRouter en «Ajustes» (hay modelos gratuitos). Sin clave, todo lo demás funciona: biblioteca, perfil, fuentes web, calendario base.

Para correr las pruebas sin Docker (Python 3.11+):

```bash
python3.11 -m venv .venv
.venv/bin/python -m pip install -e ".[dev]"
.venv/bin/python -m pytest -q
```

## Datos y modelos

- **No hay datos de personas reales en el repositorio.** Las pruebas usan datos sintéticos (`data/synthetic/`) y un modelo falso, así que no gastan ninguna clave.
- **El modelo de lenguaje no se entrena ni se descarga:** cada artista conecta su propia clave de OpenRouter, que se guarda cifrada.
- Los subtítulos usan Whisper local (`faster-whisper`), que se descarga al construir la imagen.

## Cómo funciona

```text
navegador (PWA) ── recepción (FastAPI) ── celda de la artista ── harness ── modelo (OpenRouter)
                        │                                          │
                     cuentas, llaves                         herramientas MCP (17)
                     (cifradas)                              perfil · biblioteca · edición
                                                              guardrails · propuestas
```

- **Harness propio** (`src/genevieve/harness.py`). Arma el contexto (perfil validado y biblioteca) y ofrece solo las herramientas que permite el nivel de autonomía (allowlist). Exige mirar el material antes de editarlo, corta bucles con topes de pasos y llamadas, y deja una traza por trabajo.
- **Guardrails verificables.** Los límites de la artista son inviolables. La evidencia de cada recomendación se recalcula. Los textos se revisan contra el plagio de tendencias, y ninguna propuesta se guarda si algo está bloqueado.
- **La artista decide.** Autonomía máxima de nivel 2 (planificadora): Genevieve propone y edita copias; el original queda intacto y nada se publica.
- **Aislamiento por artista.** Cada artista tiene su propia celda: un contenedor sin internet, sin secretos y de solo lectura, con su propia base.
- **Aprende sin entrenar.** Lo que aprende de la artista son reglas escritas que ella puede ver, confirmar y borrar.
- **Fuentes web.** Lee páginas públicas sobre la artista con defensa contra SSRF. Solo usa las que ella aprueba.
- **Experimento de la tesis:** diseño 2 × 2 (autonomía × verificación), en `experimentos/`.
