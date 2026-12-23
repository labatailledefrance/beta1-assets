# Barbelés et piquets des dépôts (E-01, D-05) : bobines de fil barbelé sur palette, couronnes de concertina et
# piquets en tas (voir piles.py). Importé par objets.py. Ne se lance pas seul.
from bidons import *
from defenses import VERT_ARMEE, corniere, lames, peindre_acier

RC, HK = 0.46, 0.15                     # couronne de concertina repliée : rayon, épaisseur
FIL = np.array((150, 152, 150)) / 255


def couronne(p, graine, tours=11):
    """Rouleau de concertina replié : ses spires serrées, leurs lames, trois liens."""
    a = np.linspace(0, 2 * math.pi * tours, tours * 22 + 1)
    n = np.stack([a * 0.45, 0 * a + graine * 7.3, 0 * a], 1)
    r = RC + 0.028 * np.sin(a * 0.41 + graine) + 0.022 * bruit(n, 1401)
    z = 0.012 + (HK - 0.024) * a / a[-1] + 0.014 * bruit(n, 1402)
    P = np.stack([r * np.cos(a), r * np.sin(a), np.clip(z, 0.006, HK - 0.004)], 1)
    tuyau(p(P), 0.0048, 'fil', 3, plan='fil', bouts=False, lisse=True)
    for k in range(3):
        b = 2.1 * k + graine
        c = np.array((math.cos(b), math.sin(b)))
        Q = [(*(c * (RC + 0.05 * math.cos(u))), HK / 2 + (HK / 2 - 0.004) * math.sin(u))
             for u in np.linspace(0, 2 * math.pi, 9)]
        tuyau(p(Q), 0.0042, 'lien', 3, plan='lien', bouts=False)
    # De loin : un anneau plein, ses spires peintes.
    t = np.linspace(0, 2 * math.pi, 13)
    S = np.array(((-0.05, 0.0), (0.05, 0.0), (0.05, HK), (-0.05, HK), (-0.05, 0.0)))
    A = np.array([np.stack([(RC + d) * np.cos(t), (RC + d) * np.sin(t), 0 * t + h], 1) for d, h in S])
    s = cumul(np.linalg.norm(np.diff(S, axis=0), axis=1))
    U = np.stack([np.repeat(t[None] * RC, 5, 0), np.repeat(s[:, None], 13, 1)], 2)
    ame = np.stack([RC * np.cos(t), RC * np.sin(t), 0 * t + HK / 2], 1)
    nappe(p(A).transpose(1, 0, 2), U.transpose(1, 0, 2), 'couronne-loin', 'couronne-loin', p(ame), (1, 1),
          q=np.concatenate([U, U[..., :1] * 0], 2).transpose(1, 0, 2), densite=0.4, loin=True)
    return lames(p(P), 0.1, 0.06, 0.03, graine)


def semer(F):
    """Toutes les lames d'un tas, en une nappe."""
    F = np.concatenate(F)
    semis(F, np.tile([[(0, 0), (0.08, 0), (0.08, 0.04), (0, 0.04)]], (len(F), 1, 1)), 'lame-fil', 'lames')


def queue_de_cochon(p):
    """Piquet à vis d'1,3 m, couché le long de x : trois œillets, une vrille au bout."""
    P = [(-0.65, 0, 0)]
    for x in (-0.6, -0.25, 0.1):
        P += [(x + 0.024 * math.sin(a), 0.024 - 0.024 * math.cos(a), 0.012 * a / 6.28) for a in np.linspace(0, 5.6, 8)]
    a = np.linspace(0, 2 * math.pi * 3.5, 22)
    P += [(0.3 + 0.3 * x / a[-1], 0.02 * math.sin(x), 0.02 - 0.02 * math.cos(x)) for x in a]
    tuyau(p(P + [(0.65, 0, 0.03)]), 0.0065, 'piquet-vis', 4, plan='piquet-vis', lisse=True)


def faisceau(p, n, graine, l=0.72):
    """Botte de `n` cornières d'acier, couchée le long de x, liée en deux endroits ; quatre par rang."""
    dx = lambda v: p(v) - p((0, 0, 0))
    for i in range(n):
        e = ecart(i + 1, graine, (0.05, 0.008, 0.0))
        y, z = (i % 4 - 1.5) * 0.05 + e[1] + 0.02 * (i // 4 % 2), 0.004 + 0.034 * (i // 4)
        corniere(p((-l + e[0], y, z)), p((l + e[0], y, z)), 0.04, 0.005, 'piquet', dx((0, 0, 1)), pas=(1, 1),
                 plan=f'piquet-{i % 3}', graine=i % 3)
    h = 0.012 + 0.036 * ((n - 1) // 4 + 1)
    for x in (-0.45, 0.45):
        tuyau(p([(x, -0.115, 0), (x, 0.125, 0), (x, 0.125, h), (x, -0.115, h), (x, -0.115, 0)]), 0.004, 'lien', 3,
              plan='lien', bouts=False)


def peindre_couronne_loin(q, flou):
    a, s, _ = q.T
    t = Toile(len(q), FIL * 0.5, flou)
    t.eclat(0.45 * bruit(np.stack([a * 3.0, s * 75.0, 0 * a], 1), 1411) + 0.3 * bruit(
        np.stack([a * 38.0, s * 90.0, 0 * a], 1), 1412))
    return t.c


def communs_fils():
    return {'fil': gris(FIL, 1421, 1.6), 'lame-fil': gris(FIL * 1.16, 1423, 1.5), 'lien': gris(VERT_ARMEE, 1425, 2.0),
            'piquet': peindre_acier(VERT_ARMEE * 0.92, 1427, 0.32)}


def tas_barbeles():
    """Sept couronnes de concertina en deux piles, une appuyée contre elles, et deux bottes de piquets."""
    with atelier():
        corniere(np.array((-0.72, 20.0, 0.1)), np.array((0.72, 20.0, 0.1)), 0.04, 0.005, 'piquet', (0, 0, 1),
                 plan='piquet-0', graine=0)
    p = repere()
    F = []
    k = 0
    for x, y, n in ((-0.5, 0.14, 4), (0.5, 0.16, 2)):
        for h in range(n):
            k += 1
            e = ecart(k, 101.0, (0.06, 0.06, 360.0))
            F.append(couronne(repere((x + e[0], y + e[1], HK * h), e[2]), k))
    # Contre la petite pile : elle porte par terre et sur le bord du dessus.
    F.append(couronne(repere((0.46, -0.2, 0.36), 0, 40), 9))
    semer(F)
    faisceau(repere((-0.12, -0.62, 0), 3), 11, 103.0)
    for i in range(5):
        e = ecart(i + 1, 105.0, (0.06, 0.0, 5.0))
        queue_de_cochon(repere((-0.1 + e[0], -0.5 - 0.055 * i, 0.11 + 0.02 * (i % 2)), 3 + e[2], 20 * i))
    return {**communs_fils(), 'piquet-vis': peindre_acier(np.array((92, 74, 60)) / 255, 1429, 0.6),
            'couronne-loin': peindre_couronne_loin}


# ---------------------------------------------------------------------------
# Bobines.

RB, HB_ = 0.185, 0.29                   # bobine : rayon, hauteur


def bobine(p, v, dessus=True):
    """Bobine de 25 kg de fil barbelé, ses picots ; rend leurs plaques."""
    rond(p, ((0.0, 0.15), (0.014, 0.174), (0.145, RB), (0.276, 0.174), (HB_, 0.15)), 'bobine', f'bobine-{v}', 16, g=v,
         lisse=True)
    if dessus:
        disque(p, 0.15, HB_, 'bobine-dessus', f'bobine-dessus-{v}', 16, r0=0.055, g=v)
        rond(p, ((0.12, 0.055), (HB_, 0.055)), 'creux', 'creux', 8, dedans=True)
        disque(p, 0.055, 0.12, 'creux', 'creux-fond', 8)
    n = 34
    h = np.arange(n) + 50 * v
    a, z = 2 * math.pi * hasard(h, 107.0), 0.02 + 0.25 * hasard(h, 109.0)
    r = 0.174 + 0.011 * (1 - ((z - 0.145) / 0.131) ** 2) + 0.004
    d, e = np.stack([np.cos(a), np.sin(a), 0 * a], 1), np.stack([-np.sin(a), np.cos(a), 0 * a], 1)
    c, w = d * r[:, None] + z[:, None] * (0, 0, 1), np.array((0, 0, 0.003))
    b = d * 0.013 + e * ((hasard(h, 111.0) - 0.5) * 0.016)[:, None]
    return p(np.stack([c - e * 0.009, c + b - w, c + e * 0.009, c - b * 0.3 + w], 1))


def peintres_bobines():
    def corps(q, flou):
        a, z, v = q.T
        t = Toile(len(q), NOIR * 1.7, flou)
        for s, g in ((-1, 1), (1, 0)):          # deux nappes de fil croisées, vides sombres entre elles
            w = z / 0.0155 + s * a * 1.5 + 0.9 * bruit(np.stack([a * 2.0 + v * 5, z * 12, 0 * a + g], 1), 1431)
            u = np.abs(w - np.round(w)) * 0.0155
            t.trait(u, FIL * (0.62 if g else 0.95), l=0.0033, force=0.95)
        t.eclat(0.18 * bruit(np.stack([a * 9.0 + v, z * 60.0, 0 * a], 1), 1432))
        rouiller(t, 0.5 * np.clip(bruit(np.stack([a * 3 + v * 7, z * 14, 0 * a], 1), 1433) - 0.25, 0, 1))
        return t.c

    def haut(q, flou):
        x, y, v = q.T
        t = Toile(len(q), FIL * 0.7, flou)
        r = np.hypot(x, y)
        w = r / 0.0085 + 0.6 * bruit(np.stack([x * 9 + v * 5, y * 9, 0 * x], 1), 1435)
        t.eclat(0.3 - 0.8 * np.abs(w - np.round(w)) * 2 * 0.7)
        rouiller(t, 0.4 * np.clip(bruit(np.stack([x * 9 + v * 7, y * 9, 0 * x], 1), 1437) - 0.3, 0, 1))
        return t.c

    def loin(q, flou):
        a, h, k = q.T
        t = Toile(len(q), FIL * 0.52, flou)
        u = np.abs(a % PASB - PASB / 2)
        z = h % HB_
        t.eclat(0.12 - 0.7 * (u / (PASB / 2)) ** 4 + 0.1 * bruit(np.stack([a * 30, h * 90, k], 1), 1439))
        t.eclat(-0.45 * np.exp(-np.minimum(z, HB_ - z) / 0.014))
        return t.c

    def loin_dessus(q, flou):
        x, y, _ = q.T
        t = Toile(len(q), FIL * 0.62, flou)
        r = np.hypot(np.abs((x / PASB + 0.5) % 1 - 0.5) * PASB, np.abs(np.abs(y) - PASB / 2))
        t.pose(0.17 - r, NOIR * 1.6, 0.8)
        t.pose(r - 0.055, NOIR * 1.3, 0.85)
        return t.c
    return {**communs_fils(), 'bobine': corps, 'bobine-dessus': haut, 'creux': gris(NOIR * 1.8, 1441, 2.0),
            'bobines-loin': loin, 'bobines-loin-dessus': loin_dessus}


PASB = 0.385


def palette_barbeles():
    """Dix-huit bobines en trois couches, une botte de piquets dessus, cerclées sur la palette."""
    with atelier():
        for v in range(2):
            bobine(seul(v), v)
    p = repere()
    palette_nue(p)
    F = []
    k = 0
    for h in range(3):
        for i in (-1, 0, 1):
            for s in (-1, 1):
                k += 1
                e = ecart(k, 113.0, (0.006, 0.006, 360.0))
                F.append(bobine(repere((i * PASB + e[0], s * PASB / 2 + e[1], HP + HB_ * h), e[2]), k % 2, h == 2))
    semer(F)
    z = HP + 3 * HB_
    faisceau(repere((0, 0, z), 0), 12, 115.0, 0.58)
    for x in (-0.2, 0.2):
        cerclage(p, 'x', x, 0.382, 0.119, z + 0.004)
    etiquette(p, -0.105, -0.39, HP + 0.36)
    x = 1.5 * PASB
    pave(p, -x, x, -PASB, PASB, HP, z, 'bobines-loin', 'bobines-loin-dessus', plan='bobines-loin', pas=(1, 1),
         densite=0.35, loin=True)
    return {**peintres_palette(), **peintres_bobines(), 'feuillard': peindre_feuillard, 'galva': peindre_galva,
            'fiche': peindre_fiche('BARBELES', ('18 BOBINES', '12 PIQUETS', '480 KG'))}
