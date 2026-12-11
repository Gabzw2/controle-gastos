#!/usr/bin/env python3
"""Folha dos dragões épicos: igual a folha_toon.py, com câmera mais afastada (asas largas).
Uso: /tmp/bvenv/bin/python dragao_folha.py A.glb B.glb -o folha.png [--tam 460] [--celular 200]"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import folha_toon  # noqa: E402

folha_toon.DIST = 3.4
folha_toon.ALVO_X = 0.0

if __name__ == "__main__":
    if "--tam" not in sys.argv:
        sys.argv += ["--tam", "520", "--celular", "210"]
    folha_toon.main()
