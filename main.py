"""
main.py - Teletexto Deportivo Español
Punto de entrada de la aplicacion.
"""

import asyncio
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except:
        pass

from app import App


async def main():
    app = App()
    await app.load_data()
    await app.run()


if __name__ == "__main__":
    asyncio.run(main())