"""Gera folhas de prévia (PNG) dos mascotes a partir dos .glb e do catálogo.

Uso: python3 tools/mascotes/previa.py PASTA_SAIDA
Render simples por software (ordenado por profundidade), só para conferência.
"""
import json
import pathlib
import sys

import numpy as np
import trimesh
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection

AQUI = pathlib.Path(__file__).resolve().parent
ASSETS = AQUI.parents[1] / "app" / "src" / "main" / "assets"


def tris_e_cores(glb_path):
    scene = trimesh.load(glb_path, force="scene")
    tris, cols = [], []
    for node in scene.graph.nodes_geometry:
        T, gname = scene.graph[node]
        g = scene.geometry[gname].copy()
        g.apply_transform(T)
        try:
            c = np.array(g.visual.material.baseColorFactor[:3], float)
            c = c / 255.0 if c.max() > 1 else c
        except Exception:
            c = np.array([0.8, 0.8, 0.8])
        tris.append(g.vertices[g.faces])
        cols.append(np.repeat(c[None, :], len(g.faces), axis=0))
    return np.concatenate(tris), np.concatenate(cols)


def desenhar(ax, tris, cols, yaw_deg=30, pitch_deg=12):
    y, p = np.radians(yaw_deg), np.radians(pitch_deg)
    Ry = np.array([[np.cos(y), 0, np.sin(y)], [0, 1, 0], [-np.sin(y), 0, np.cos(y)]])
    Rx = np.array([[1, 0, 0], [0, np.cos(p), -np.sin(p)], [0, np.sin(p), np.cos(p)]])
    R = Rx @ Ry
    v = (tris - np.array([0, 0.5, 0])) @ R.T
    n = np.cross(v[:, 1] - v[:, 0], v[:, 2] - v[:, 0])
    n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
    frente = n[:, 2] > 0
    luz = np.array([-0.4, 0.7, 0.6]); luz /= np.linalg.norm(luz)
    dif = np.clip(n @ luz, 0, 1)
    spec = np.clip(n @ (luz + [0, 0, 1]) / np.linalg.norm(luz + [0, 0, 1]), 0, 1) ** 20
    shade = np.clip(cols * (0.45 + 0.6 * dif)[:, None] + 0.25 * spec[:, None], 0, 1)
    ordem = np.argsort(v[:, :, 2].mean(axis=1))
    ordem = ordem[frente[ordem]]
    ax.add_collection(PolyCollection(v[ordem][:, :, :2], facecolors=shade[ordem], edgecolors=shade[ordem], linewidths=0.2))
    ax.set_xlim(-0.6, 0.6); ax.set_ylim(-0.58, 0.62); ax.set_aspect("equal"); ax.axis("off")


def main(saida):
    saida = pathlib.Path(saida); saida.mkdir(parents=True, exist_ok=True)
    cat = json.loads((ASSETS / "mascotes" / "catalogo.json").read_text(encoding="utf-8"))
    for esp in cat["especies"]:
        skins = esp["skins"]
        fig, axes = plt.subplots(1, len(skins), figsize=(3.2 * len(skins), 3.9), facecolor="#F4F1EA")
        axes = np.atleast_1d(axes)
        for ax, s in zip(axes, skins):
            tris, cols = tris_e_cores(ASSETS / s["arquivo"])
            desenhar(ax, tris, cols)
            ax.set_title(s["nome"], fontsize=13, fontweight="bold")
            ax.text(0, -0.56, s["descricao"], ha="center", va="top", fontsize=8, wrap=True)
        fig.suptitle(esp["nome"], fontsize=18, fontweight="bold")
        fig.tight_layout()
        fig.savefig(saida / f"{esp['id']}.png", dpi=110, facecolor=fig.get_facecolor())
        plt.close(fig)
        print(saida / f"{esp['id']}.png")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "previas")
