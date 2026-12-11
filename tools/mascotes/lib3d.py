"""Mini-biblioteca para montar mascotes 'toy' low-poly a partir de primitivas.

Convenções: Y para cima, frente para +Z, unidades livres (o export normaliza
para altura 1.0 com os pés em y=0 e centro em x=z=0).
"""
from __future__ import annotations

import math
import numpy as np
import trimesh
from trimesh.visual.material import PBRMaterial


def _rgba(color):
    if isinstance(color, str):
        c = color.lstrip("#")
        rgb = [int(c[i:i + 2], 16) for i in (0, 2, 4)]
        return rgb + [255]
    c = list(color)
    return c + [255] if len(c) == 3 else c


def _rot_from_euler(rx=0.0, ry=0.0, rz=0.0):
    """Ângulos em graus, aplicados em X, depois Y, depois Z."""
    m = trimesh.transformations.euler_matrix(math.radians(rx), math.radians(ry), math.radians(rz), "sxyz")
    return m


class Mascot:
    def __init__(self, name: str):
        self.name = name
        self.parts: list[trimesh.Trimesh] = []

    # --- utilidades internas ---
    def _add(self, mesh: trimesh.Trimesh, color, pos=(0, 0, 0), rot=(0, 0, 0), roughness=0.6, metallic=0.0):
        mesh = mesh.copy()
        mesh.apply_transform(_rot_from_euler(*rot))
        mesh.apply_translation(pos)
        mat = PBRMaterial(baseColorFactor=_rgba(color), roughnessFactor=roughness, metallicFactor=metallic)
        mesh.visual = trimesh.visual.TextureVisuals(material=mat)
        self.parts.append(mesh)
        return mesh

    # --- primitivas ---
    def sphere(self, pos, r, color, **kw):
        return self._add(trimesh.creation.icosphere(subdivisions=3, radius=r), color, pos, **kw)

    def ellipsoid(self, pos, radii, color, rot=(0, 0, 0), **kw):
        m = trimesh.creation.icosphere(subdivisions=3, radius=1.0)
        m.apply_scale(radii)
        return self._add(m, color, pos, rot, **kw)

    def box(self, pos, size, color, rot=(0, 0, 0), **kw):
        return self._add(trimesh.creation.box(extents=size), color, pos, rot, **kw)

    def rounded_box(self, pos, size, color, rot=(0, 0, 0), **kw):
        """Caixa com cantos suaves (superelipsoide aproximado)."""
        m = trimesh.creation.icosphere(subdivisions=3, radius=1.0)
        v = m.vertices
        v[:] = np.sign(v) * np.abs(v) ** 0.45
        m.vertices = v / np.abs(v).max(axis=0)
        m.apply_scale(np.array(size) / 2.0)
        return self._add(m, color, pos, rot, **kw)

    def cylinder(self, pos, r, h, color, rot=(0, 0, 0), sections=24, **kw):
        """Cilindro com eixo em Y, centrado em pos."""
        m = trimesh.creation.cylinder(radius=r, height=h, sections=sections)
        m.apply_transform(_rot_from_euler(-90, 0, 0))
        return self._add(m, color, pos, rot, **kw)

    def cone(self, pos, r, h, color, rot=(0, 0, 0), sections=24, **kw):
        """Cone com base em pos e ponta para +Y (antes da rotação)."""
        m = trimesh.creation.cone(radius=r, height=h, sections=sections)
        m.apply_transform(_rot_from_euler(-90, 0, 0))
        return self._add(m, color, pos, rot, **kw)

    def capsule(self, pos, r, h, color, rot=(0, 0, 0), **kw):
        """Cápsula com eixo em Y, centrada em pos; h = comprimento da parte reta."""
        m = trimesh.creation.capsule(height=h, radius=r, count=[16, 16])
        m.apply_transform(_rot_from_euler(-90, 0, 0))
        return self._add(m, color, pos, rot, **kw)

    def torus(self, pos, major, minor, color, rot=(0, 0, 0), **kw):
        """Toro deitado no plano XZ (eixo em Y)."""
        m = trimesh.creation.torus(major_radius=major, minor_radius=minor, major_sections=32, minor_sections=12)
        m.apply_transform(_rot_from_euler(-90, 0, 0))
        return self._add(m, color, pos, rot, **kw)

    def limb(self, a, b, r, color, **kw):
        """Cápsula ligando os pontos a e b (braços, pernas, chifres retos)."""
        a, b = np.array(a, float), np.array(b, float)
        d = b - a
        length = float(np.linalg.norm(d))
        m = trimesh.creation.capsule(height=max(length, 1e-4), radius=r, count=[16, 16])
        # capsule nasce ao longo de Z; alinhar Z -> d
        T = trimesh.geometry.align_vectors([0, 0, 1], d / length)
        m.apply_transform(T)
        m.apply_translation((a + b) / 2)
        mat = PBRMaterial(baseColorFactor=_rgba(color), roughnessFactor=kw.get("roughness", 0.6),
                          metallicFactor=kw.get("metallic", 0.0))
        m.visual = trimesh.visual.TextureVisuals(material=mat)
        self.parts.append(m)
        return m

    def mirror_x(self, fn, *args, **kwargs):
        """Chama fn duas vezes: com pos/a/b como dados e espelhados em X. Use com sphere/ellipsoid/limb etc."""
        fn(*args, **kwargs)
        def flip(p):
            return (-p[0], p[1], p[2])
        args2 = list(args)
        if fn.__name__ == "limb":
            args2[0], args2[1] = flip(args2[0]), flip(args2[1])
        else:
            args2[0] = flip(args2[0])
        kw2 = dict(kwargs)
        if "rot" in kw2:
            rx, ry, rz = kw2["rot"]
            kw2["rot"] = (rx, -ry, -rz)
        fn(*args2, **kw2)

    # --- saída ---
    def _scene(self):
        combined = trimesh.util.concatenate([p for p in self.parts]) if False else None
        bounds = np.array([p.bounds for p in self.parts])
        lo = bounds[:, 0, :].min(axis=0)
        hi = bounds[:, 1, :].max(axis=0)
        height = hi[1] - lo[1]
        s = 1.0 / height
        offset = np.array([-(lo[0] + hi[0]) / 2, -lo[1], -(lo[2] + hi[2]) / 2])
        scene = trimesh.Scene()
        for i, p in enumerate(self.parts):
            q = p.copy()
            q.apply_translation(offset)
            q.apply_scale(s)
            scene.add_geometry(q, node_name=f"{self.name}_{i}")
        return scene

    def triangle_count(self):
        return int(sum(len(p.faces) for p in self.parts))

    def export_glb(self, path):
        scene = self._scene()
        data = scene.export(file_type="glb")
        with open(path, "wb") as f:
            f.write(data)
        return len(data)

    def preview_png(self, path, views=((15, 0), (15, 45), (15, 90))):
        """Render simples (matplotlib) de frente, 3/4 e lado, para conferir o visual."""
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        from mpl_toolkits.mplot3d.art3d import Poly3DCollection

        scene = self._scene()
        fig = plt.figure(figsize=(4 * len(views), 4.4))
        light = np.array([0.4, 0.8, 0.6]); light /= np.linalg.norm(light)
        for k, (elev, azim) in enumerate(views):
            ax = fig.add_subplot(1, len(views), k + 1, projection="3d")
            for geom in scene.geometry.values():
                base = np.array(geom.visual.material.baseColorFactor[:3]) / 255.0
                shade = np.clip(geom.face_normals @ light, 0, 1) * 0.6 + 0.4
                # trimesh: Y up -> matplotlib Z up
                tris = geom.vertices[geom.faces][:, :, [0, 2, 1]]
                cols = np.clip(base[None, :] * shade[:, None], 0, 1)
                ax.add_collection3d(Poly3DCollection(tris, facecolors=cols, edgecolors="none"))
            ax.set_xlim(-0.5, 0.5); ax.set_ylim(-0.5, 0.5); ax.set_zlim(0, 1)
            ax.view_init(elev=elev, azim=90 + azim)  # azim 0 = vista de frente (+Z do modelo)
            ax.set_box_aspect((1, 1, 1)); ax.axis("off")
        fig.suptitle(self.name)
        fig.tight_layout()
        fig.savefig(path, dpi=70)
        plt.close(fig)
