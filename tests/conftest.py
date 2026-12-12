"""Configuración de pytest para incluir la raíz del proyecto en el path."""

import sys
from pathlib import Path

# Agregar la raíz del proyecto al path para importar app.main
ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
