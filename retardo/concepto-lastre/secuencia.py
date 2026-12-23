"""Dibujo conceptual de la secuencia de liberación de lastre (submarino de observación en un lago)."""
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse, Rectangle, Polygon, FancyBboxPatch

fig, axs = plt.subplots(1, 4, figsize=(16, 5.4))
titulos = ["1. Superficie (t = 0)\npulso de 12 V, 300 ms; se corta J5",
           "2. Descenso\nel lastre arrastra al vehículo",
           "3. Fondo (t = 30–60 s)\nla resistencia corta el hilo",
           "4. Ascenso\nel lastre queda; el vehículo sube"]
y_sub = [8.6, 5.2, 3.4, 6.8]
agua, fondo = "#cfe8f6", "#b59b72"
for i, ax in enumerate(axs):
    ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.set_aspect("equal"); ax.axis("off")
    ax.add_patch(Rectangle((0, 0.8), 10, 8.4, color=agua, zorder=0))
    ax.add_patch(Rectangle((0, 0), 10, 0.8, color=fondo, zorder=1))
    ax.plot([0, 10], [9.2, 9.2], color="#2a6f97", lw=2)
    ax.text(0.2, 9.4, "superficie", fontsize=9, color="#2a6f97")
    ax.text(0.2, 0.25, "fondo del lago", fontsize=9, color="white")
    y = y_sub[i]
    ax.add_patch(Ellipse((5, y), 4.2, 1.5, color="#f2b134", ec="k", zorder=3))
    ax.add_patch(Ellipse((6.4, y + 0.15), 0.8, 0.6, color="#9fd3f0", ec="k", zorder=4))  # cámara
    ax.add_patch(Rectangle((3.6, y - 0.35), 1.0, 0.7, color="#555", zorder=4))           # electrónica
    if i == 2:
        ax.text(2.6, y + 1.0, "temporizador\n+ resistencia", ha="center", va="bottom", fontsize=7.5, zorder=5)
    else:
        ax.text(4.1, y - 0.95, "temporizador\n+ resistencia", ha="center", va="top", fontsize=7.5, zorder=5)
    # cuerda y lastre
    if i < 2:
        ys = y - 3.0
        ax.plot([5, 5], [y - 0.75, ys + 0.5], color="k", lw=1.5, zorder=2)
        ax.add_patch(Polygon([[4.2, ys], [5.8, ys], [5.5, ys + 0.7], [4.5, ys + 0.7]], color="#777", ec="k", zorder=3))
        ax.text(6.0, ys + 0.2, "lastre\n(piedra)", fontsize=8)
    elif i == 2:
        ax.add_patch(Polygon([[4.2, 0.8], [5.8, 0.8], [5.5, 1.5], [4.5, 1.5]], color="#777", ec="k", zorder=3))
        ax.plot([5, 5], [y - 0.75, y - 1.3], color="k", lw=1.5, zorder=2)
        ax.plot([5, 5], [1.5, 1.95], color="k", lw=1.5, zorder=2)
        ax.text(5.3, y - 1.6, "corte", fontsize=10, color="#b3261e", va="center")
        ax.text(0.4, 7.0, "t = 30–60 s\nla resistencia corta\nel hilo y el mecanismo\nsuelta la cuerda", fontsize=9, color="#b3261e")
    else:
        ax.add_patch(Polygon([[4.2, 0.8], [5.8, 0.8], [5.5, 1.5], [4.5, 1.5]], color="#777", ec="k", zorder=3))
        ax.text(6.0, 1.0, "lastre queda\nen el fondo", fontsize=8)
        for dx in (-1.2, 0, 1.2):
            ax.annotate("", xy=(5 + dx, y + 2.0), xytext=(5 + dx, y + 0.9),
                        arrowprops=dict(arrowstyle="->", color="#2a6f97", lw=2))
        ax.text(7.3, y + 1.2, "flotación\npositiva", fontsize=8, color="#2a6f97")
    if i == 0:
        ax.text(7.0, 6.6, "1) pulso 12 V, 300 ms\n2) cortar alambre J5\n3) arrojar", fontsize=8.5,
                bbox=dict(boxstyle="round", fc="white", ec="#b3261e"))
    if i == 1:
        ax.annotate("", xy=(8.5, 3.0), xytext=(8.5, 7.5), arrowprops=dict(arrowstyle="->", color="k", lw=2))
        ax.text(8.7, 5.2, "baja", fontsize=9, rotation=90, va="center")
    ax.set_title(titulos[i], fontsize=11)
fig.suptitle("Liberación de lastre por tiempo: secuencia (dibujo conceptual, sin escala)", fontsize=13)
fig.tight_layout()
import os
fig.savefig(os.path.join(os.path.dirname(os.path.abspath(__file__)), "secuencia_lastre.png"), dpi=150, bbox_inches="tight")
fig.savefig(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "informe-diseno", "figuras", "B_aplicacion.png"), dpi=150, bbox_inches="tight")
