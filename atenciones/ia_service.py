"""
ia_service.py — Servicio de resumen de observaciones psicosociales.

Tres estrategias en cascada (la primera que funcione gana):

  1. Groq API  — si IA_PROVIDER='groq' y IA_API_KEY está configurada.
               Modelo gratuito: llama3-8b-8192.
  2. Endpoint propio — si IA_API_URL apunta a cualquier servidor compatible
               con el formato OpenAI Chat Completions.
  3. Resumen local — sin red, sin claves. Extrae las oraciones más
               relevantes de cada observación. Siempre funciona.

Interfaz pública:
    resumir(texto: str) -> str
    class IANoDisponibleError(Exception)
"""

import json
import re
import urllib.request
import urllib.error
from django.conf import settings

# ---------------------------------------------------------------------------
# Configuración por defecto (sobreescribible desde settings.py)
# ---------------------------------------------------------------------------

_PROVIDER  = getattr(settings, 'IA_PROVIDER',  'local')
_API_URL   = getattr(settings, 'IA_API_URL',   '')
_API_KEY   = getattr(settings, 'IA_API_KEY',   '')
_TIMEOUT   = getattr(settings, 'IA_TIMEOUT',   10)

GROQ_URL   = 'https://api.groq.com/openai/v1/chat/completions'
GROQ_MODEL = 'llama3-8b-8192'

# ---------------------------------------------------------------------------
# Prompt
# ---------------------------------------------------------------------------

PROMPT_SISTEMA = (
    'Eres un asistente de apoyo psicosocial del SENA. '
    'Resume en máximo 5 oraciones las observaciones clínicas de un caso, '
    'destacando: estado emocional general, intervenciones realizadas y '
    'evolución del caso. Usa lenguaje profesional y neutral en español.'
)

# ---------------------------------------------------------------------------
# Excepción pública
# ---------------------------------------------------------------------------

class IANoDisponibleError(Exception):
    """El backend de IA no respondió o devolvió un error no recuperable."""


# ---------------------------------------------------------------------------
# Helpers internos
# ---------------------------------------------------------------------------

def _llamar_openai_compatible(url: str, api_key: str, texto: str, timeout: int) -> str:
    """
    Realiza un POST al formato OpenAI Chat Completions con urllib.
    Retorna el texto del primer mensaje de la respuesta.
    Lanza IANoDisponibleError si la solicitud falla.
    """
    payload = {
        'model': GROQ_MODEL if 'groq' in url else 'gpt-3.5-turbo',
        'messages': [
            {'role': 'system', 'content': PROMPT_SISTEMA},
            {'role': 'user',   'content': f'Observaciones del caso:\n\n{texto}'},
        ],
        'max_tokens': 350,
        'temperature': 0.4,
    }
    body = json.dumps(payload).encode('utf-8')
    headers = {
        'Content-Type':  'application/json',
        'Authorization': f'Bearer {api_key}',
    }
    req = urllib.request.Request(url, data=body, headers=headers, method='POST')
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = json.loads(resp.read().decode('utf-8'))
        return data['choices'][0]['message']['content'].strip()
    except urllib.error.HTTPError as exc:
        raise IANoDisponibleError(f'HTTP {exc.code} desde {url}') from exc
    except urllib.error.URLError as exc:
        raise IANoDisponibleError(f'No se pudo conectar a {url}: {exc.reason}') from exc
    except (KeyError, IndexError, json.JSONDecodeError) as exc:
        raise IANoDisponibleError(f'Respuesta inesperada de la API: {exc}') from exc


def _resumen_local(texto: str) -> str:
    """
    Fallback sin dependencias externas.

    Divide el texto en oraciones, descarta las muy cortas,
    toma las primeras 5 y las devuelve como párrafo.
    Prefija con una etiqueta para que el usuario sepa que
    es el modo local.
    """
    # Separar por punto, signo de exclamación o interrogación seguido de espacio/fin
    oraciones_crudas = re.split(r'(?<=[.!?])\s+', texto.replace('\n', ' '))
    oraciones = [o.strip() for o in oraciones_crudas if len(o.strip()) > 30]

    if not oraciones:
        return 'No hay suficiente información para generar un resumen.'

    seleccion = oraciones[:5]
    cuerpo = ' '.join(seleccion)
    return f'[Resumen automático] {cuerpo}'


# ---------------------------------------------------------------------------
# API pública
# ---------------------------------------------------------------------------

def resumir(texto: str) -> str:
    """
    Genera un resumen del texto de observaciones de un caso psicosocial.

    Intenta en orden:
      1. Groq API (si IA_PROVIDER='groq' y IA_API_KEY presente)
      2. Endpoint propio (si IA_API_URL está configurado)
      3. Resumen local determinístico (siempre disponible)

    Nunca lanza excepción: si la IA falla, devuelve el resumen local.
    """
    texto = texto.strip()
    if not texto:
        return 'No hay observaciones registradas para resumir.'

    # Estrategia 1: Groq
    if _PROVIDER == 'groq' and _API_KEY:
        try:
            return _llamar_openai_compatible(GROQ_URL, _API_KEY, texto, _TIMEOUT)
        except IANoDisponibleError:
            pass   # intentar siguiente estrategia

    # Estrategia 2: Endpoint propio
    if _API_URL and _API_KEY:
        try:
            return _llamar_openai_compatible(_API_URL, _API_KEY, texto, _TIMEOUT)
        except IANoDisponibleError:
            pass   # intentar siguiente estrategia

    # Estrategia 3: Fallback local (nunca falla)
    return _resumen_local(texto)
