# Ancre à pattes articulées, à poste contre l'étrave : importé par les navires. Ne se lance pas seul.
import math
import numpy as np

from formes import plan_neuf
from nappes import peau


def ancre(bord, x, z, h, s, sorte, collerette=None):
    """Ancre de hauteur `h`, la verge rentrée dans l'écubier (x, z) ; `bord` (x, z) : demi-largeur de la coque ; `s` : 1 à
    bâbord, -1 à tribord ; `collerette` : peinture du bourrelet de l'écubier."""
    P = lambda a, b: np.array([a, s * bord(a, b), b])
    c = P(x, z)
    u = c - P(x, z - h); u /= np.linalg.norm(u)             # la corde : la coque, creuse, reste derrière
    w = P(x + .5, z - h / 2) - P(x - .5, z - h / 2)
    w -= u * (w @ u); w /= np.linalg.norm(w)
    n = np.cross(w, u); n *= np.sign(n[1]) * s

    def anneaux(L, a, b, m):
        """Anneaux de centre p et de demi-axes selon a et b."""
        t = np.linspace(0, 2 * math.pi, m + 1)[:, None]
        return [c + h * np.asarray(p) @ np.stack([w, u, n]) + h * (ra * np.cos(t) * a + rb * np.sin(t) * b) for p, ra, rb in L]

    def piece(L, a, b, m=12, pas=(2, 2), peinture=sorte):
        peau(anneaux(L, a, b, m), plan_neuf('ancre'), peinture, pas, densite=.6)

    # Verge, diamant, pattes (repère : le long de la coque, vers le haut, vers le large).
    piece([((0, .2, -.12), .08, .08), ((0, -.3, .07), .085, .08), ((0, -.86, .13), .10, .09)], w, n, 10)
    piece([((k, -.86, .13), r, r * .9) for k, r in ((-.37, .002), (-.35, .07), (-.2, .115), (0, .135), (.2, .115), (.35, .07), (.37, .002))], u, n)
    for k in (-1, 1):
        d = np.array([k * .17, .80, .05]); d /= np.linalg.norm(d)
        a = np.array([d[1], -d[0], 0]) @ np.stack([w, u, n])
        piece([(np.array([k * .24, -.88, .13]) + d * t, ra, rb) for t, ra, rb in
               ((-.02, .002, .002), (0, .10, .06), (.12, .14, .065), (.34, .135, .05), (.56, .09, .035), (.72, .035, .02), (.76, .002, .002))], a, n, 10)
    if collerette:
        piece([((0, 0, e), r, r) for e, r in ((-.3, .27), (.03, .27), (.075, .235), (.07, .18), (-.02, .15), (-.2, .13), (-.2, .002))], w, u, 20,
              (1, 2), collerette)
