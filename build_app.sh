#!/bin/bash
source venv/bin/activate
pyinstaller --name="parduskutuphane" \
            --windowed \
            --icon="assets/app_icon_v2.png" \
            --add-data="assets:assets" \
            --add-data="locales:locales" \
            --hidden-import="werkzeug.security" \
            main.py
