"""Reconstrói o executável: python -m pip install pyinstaller==6.11.1; python build_exe.py."""
import os
from pathlib import Path
import subprocess
import sys

if __name__ == '__main__':
    if sys.platform != 'win32':
        raise SystemExit('Use Windows para gerar o executável Windows.')
    root = Path(__file__).resolve().parent
    subprocess.run([
        sys.executable, '-m', 'PyInstaller', '--noconfirm', '--onefile',
        '--name', 'RespawnScript', '--distpath', str(root),
        '--workpath', str(root/'build/cache'), '--specpath', str(root/'build'),
        '--paths', str(root),
        '--add-data', str(root/'lexer.py') + os.pathsep + '.',
        '--add-data', str(root/'parser.py') + os.pathsep + '.',
        str(root/'main.py'),
    ], check=True)
