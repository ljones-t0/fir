"""Linear-programming FIR designer.

Unlike firpm (minimax: shrinks the weighted error everywhere), this treats the
attenuation as a hard limit and spends every remaining degree of freedom on the
passband. With H(f) = config.H (pre-filter) and F the FIR:

  hard constraints (all linear in the FIR's cosine coefficients):
    F(0) = 1                                  DC gain 2^0
    taps symmetric                            linear phase (built into the parametrization)
    |F(f) H(f)|   <= delta   on [f_stop, 0.5]  stopband
    |F(f) H(1-f)| <= delta   on [f_trans_l, f_trans_r]  pre-filter alias zone  (ALIAS)
    d/df F(f)H(f) <= 0       on (0, f_stop]    monotone decreasing     (MONOTONE; margins SLOPE, MU)
    F(f) H(f)     >= floor   on [0, f_stop]    no zeros in the band    (MONOTONE)
    10^(-RIPPLE_DB/20) <= F H / H(0) <= 1  on [0, f_pass]  passband ripple (peak-to-peak, DC is the peak)
    (ln F H)''    <= 0       where F H > LC_DB  slope of the dB response monotone (LOG_CONCAVE, iterated LP)
  objective: maximise F(f_pass) H(f_pass)  (monotone => smallest droop over [0, f_pass])

Uses config.{ntaps, attenuation, f_pass, f_trans_l, f_trans_r, f_stop, H}; checks the result with fir.fir_tf.
The constraints are enforced on a grid of spacing DF; the result is checked on a finer grid.
"""
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.optimize import linprog

import config
import fir

DF = 5e-5            # constraint grid spacing
MARGIN_DB = 0.05     # design this much below config.attenuation so the limits hold between grid points
RIPPLE_DB = 0.1      # max passband ripple over [0, f_pass] (None: no limit, just maximise F H at f_pass)
ALIAS = False        # enforce |F(f) H(1-f)| <= delta on the alias zone [config.f_trans_l, config.f_trans_r]
MONOTONE = True      # enforce monotone decrease + no zeros on [0, f_stop]
FLOOR_DB = -150      # minimum |F H| on [0, f_stop] (keeps the first zero off the band edge)
MU = 1.0             # strict decrease past config.f_trans_l: (F H)' <= -MU (F H), so it holds between grid points
SLOPE = 1e-6         # and (F H)' <= -SLOPE everywhere, so solver round-off can't produce tiny rises
LOG_CONCAVE = False   # dB response has a monotone (never increasing) slope wherever it is above LC_DB: no shelves
LC_DB = -135         # ... (enforced from 3 dB lower so the edge is covered) below this level only plain monotonicity applies (shape is irrelevant there, and the
                     #     solver's 1e-10 tolerance can't resolve the curvature of a ~-200 dB response)
LC_FLOOR_DB = -200   # FLOOR_DB used with LOG_CONCAVE: the transition is steep by f=0.18, and a slope that only
                     #     gets steeper ends far below -150 dB at f_stop
LC_ITERS = 20        # sequential-LP iterations for LOG_CONCAVE


def basis(N):
    '''cosine frequencies of the linear-phase amplitude A(f) = sum_m b_m cos(2 pi w_m f)'''
    return np.arange(1, N//2 + 1) - 0.5 if N % 2 == 0 else np.arange(0, (N-1)//2 + 1, dtype=float)


def taps(b, N):
    '''symmetric taps from cosine coefficients'''
    if N % 2 == 0:
        half = b[::-1] / 2
        return np.concatenate((half, half[::-1]))
    half = np.concatenate((b[:0:-1] / 2, [b[0]]))
    return np.concatenate((half, half[-2::-1]))


def design(N=config.ntaps, f_pass=config.f_pass, f_stop=config.f_stop, att_db=config.attenuation, H=config.H,
           f_alias=(config.f_trans_l, config.f_trans_r)):
    w = 2*np.pi*basis(N)
    Phi = lambda f: np.cos(np.outer(f, w))
    dPhi = lambda f: -w*np.sin(np.outer(f, w))
    d2Phi = lambda f: -w**2*np.cos(np.outer(f, w))
    dH = lambda f, e=1e-7: (H(f+e) - H(f-e)) / (2*e)
    d2H = lambda f, e=1e-4: (H(f+e) - 2*H(f) + H(f-e)) / e**2
    d = 10**((att_db - MARGIN_DB)/20)

    rows, rhs = [], []
    def add(G, r):                  # G b <= r, rows normalised for conditioning
        G = np.atleast_2d(G)
        sc = np.max(np.abs(G), axis=1)
        rows.append(G / sc[:, None]); rhs.append(r / sc)

    fb = np.arange(0, f_stop + DF/2, DF)          # band [0, f_stop]
    fs = np.arange(f_stop, 0.5 + DF/2, DF)        # stopband [f_stop, 0.5]
    Ha = np.abs(H(1 - fb))
    k = (Ha > 1e-300) & (fb >= f_alias[0] - DF/2) & (fb <= f_alias[1] + DF/2)   # alias zone
    for s in (1, -1):
        if ALIAS:
            add(s * Phi(fb[k]) * Ha[k, None] / d, 1.0)    # alias
        add(s * Phi(fs) * H(fs)[:, None] / d, 1.0)        # stopband
    f = fb[1:]
    R0 = Phi(f) * H(f)[:, None]                                   # rows giving (F H)(f)
    R1 = dPhi(f)*H(f)[:, None] + Phi(f)*dH(f)[:, None]            # (F H)'(f)
    R2 = d2Phi(f)*H(f)[:, None] + 2*dPhi(f)*dH(f)[:, None] + Phi(f)*d2H(f)[:, None]   # (F H)''(f)
    if MONOTONE:
        mu = MU * (f >= config.f_trans_l)
        add(R1 + mu[:, None]*R0, -SLOPE)                          # (F H)' + mu F H <= -SLOPE
        add(-Phi(fb) * H(fb)[:, None], -10**((LC_FLOOR_DB if LOG_CONCAVE else FLOOR_DB)/20))   # F H >= floor
    if RIPPLE_DB is not None:
        fp = np.arange(0, f_pass + DF/2, DF)                      # passband [0, f_pass]
        P = Phi(fp) * H(fp)[:, None] / H(0.0)                     # (F H)(f) / (F H)(0)
        add(P, 1.0)                                               # no gain above DC
        add(-P, -10**(-RIPPLE_DB/20))                             # at most RIPPLE_DB below DC
    base = len(rows)

    c = -Phi([f_pass])[0] * H(f_pass)
    nb = len(w)
    def lp(phase1=False):
        # extra variable t: only the log-concavity rows use it (G b - t <= 0); phase 1 minimises t,
        # phase 2 fixes t = 0 and maximises the passband
        A = np.vstack(rows)
        tcol = np.zeros((len(A), 1)); tcol[sum(len(x) for x in rhs[:base]):] = -1.0
        cc = np.concatenate((np.zeros(nb), [1.0])) if phase1 else np.concatenate((c, [0.0]))
        for method in ('highs-ds', 'highs-ipm', 'highs'):
            r = linprog(cc, np.hstack((A, tcol)), np.concatenate(rhs), np.hstack((Phi([0.0]), [[0.0]])), [1.0],
                        bounds=[(None, None)]*nb + [(-1.0, None) if phase1 else (0.0, 0.0)], method=method,
                        options=dict(primal_feasibility_tolerance=1e-10, dual_feasibility_tolerance=1e-10))
            if r.status in (0, 2):
                break
        return r

    r = lp()
    if r.status != 0:
        raise RuntimeError(f"LP failed ({r.message}); try more taps, a lower f_pass, a looser RIPPLE_DB or attenuation")
    if not LOG_CONCAVE:
        return taps(r.x[:nb], N)

    # log-concave: slope of the dB response never increases, i.e. (ln FH)'' <= 0.
    # For ANY reference log-slope g(f):  (FH)'' - 2g (FH)' + g^2 FH <= 0
    #   <=>  (ln FH)'' + ((ln FH)' - g)^2 <= 0   =>   (ln FH)'' <= 0,
    # which is linear in b. Iterating g = log-slope of the previous solution tightens this
    # towards (ln FH)'' <= 0 itself (sequential convex restriction).
    # Phase 1 drives the (normalised) violation t to <= 0, phase 2 then optimises the passband.
    def set_g(x):
        v = R0 @ x[:nb]
        m = v > 10**((LC_DB - 3)/20)              # region where the shape is enforced (from the previous iterate)
        g = (R1[m] @ x[:nb]) / v[m]         # its log-slope
        del rows[base:], rhs[base:]
        add(R2[m] - 2*g[:, None]*R1[m] + (g**2)[:, None]*R0[m], 0.0)

    def ok(x):                              # (ln FH)'' <= 0 on x's own region (grid check)
        v, v1, v2 = R0 @ x[:nb], R1 @ x[:nb], R2 @ x[:nb]
        m = v > 10**((LC_DB - 3)/20)
        return np.all(v2[m]*v[m] - v1[m]**2 <= 1e-9*v1[m]**2)

    x = r.x
    for it in range(LC_ITERS):
        set_g(x)
        r = lp(phase1=True)
        if r.status != 0:
            raise RuntimeError(f"log-concave phase 1 failed ({r.message})")
        x = r.x
        if r.x[-1] <= 0 and ok(x):
            break
    else:
        raise RuntimeError(f"no log-concave design found (violation {r.x[-1]:.2e}); try more taps or a looser attenuation")
    best = x                                # phase-1 point already satisfies every constraint
    fun = np.inf
    for it in range(LC_ITERS):
        set_g(best)
        r = lp()
        if r.status != 0 or not ok(r.x) or r.fun >= fun - 1e-12*abs(fun if np.isfinite(fun) else 1):
            break
        best, fun = r.x, r.fun
    return taps(best[:nb], N)


def dB(x):
    with np.errstate(divide='ignore'):
        return 20*np.log10(np.abs(x))


def main():
    h = design()
    h = h / h.sum()
    print(f"h ({len(h)} taps) = [" + ", ".join(repr(float(x)) for x in h) + "]")

    f = np.arange(0, 0.5, 1e-6)
    F = fir.fir_tf(h, f)
    Hf, Ha = config.H(f), np.abs(config.H(1 - f))
    band, stop = f <= config.f_stop, f >= config.f_stop
    zone = (f >= config.f_trans_l) & (f <= config.f_trans_r)
    resp = F * Hf
    print(f"\nstopband max |F H|      : {dB(np.max(resp[stop])):.2f} dB  (limit {config.attenuation})")
    print(f"alias max |F H(1-f)|    : {dB(np.max(F[zone]*Ha[zone])):.2f} dB on [{config.f_trans_l}, {config.f_trans_r}]"
          f"  (limit {config.attenuation if ALIAS else 'none, ALIAS off'})")
    print(f"  over all of [0, f_stop] : {dB(np.max(F[band]*Ha[band])):.2f} dB")
    print(f"monotone on [0, f_stop] : {bool(np.all(np.diff(resp[band]) <= 1e-15))}")
    if LOG_CONCAVE:
        # (ln FH)'' from analytic derivatives (finite differences of dB values are swamped by round-off)
        N, H = len(h), config.H
        w = 2*np.pi*basis(N); b = 2*h[N//2-1::-1] if N % 2 == 0 else np.concatenate(([h[N//2]], 2*h[N//2-1::-1]))
        fl = f[band & (f > 0)]
        C, S = np.cos(np.outer(fl, w)), np.sin(np.outer(fl, w))
        A, A1, A2 = C @ b, -S @ (w*b), -C @ (w**2*b)
        H0 = H(fl); H1 = (H(fl+1e-7) - H(fl-1e-7)) / 2e-7; H2 = (H(fl+1e-4) - 2*H0 + H(fl-1e-4)) / 1e-8
        P, P1, P2 = A*H0, A1*H0 + A*H1, A2*H0 + 2*A1*H1 + A*H2
        m = dB(P) > LC_DB
        lc = (P2/P - (P1/P)**2)[m]
        print(f"dB slope monotone       : {bool(np.all(lc <= 0))} above {LC_DB} dB (max (ln FH)'' = {lc.max():.3g})")
    pb = dB(resp[f <= config.f_pass] / resp[0])
    print(f"passband ripple         : {pb.max() - pb.min():.4f} dB  (limit {RIPPLE_DB})")
    print(f"droop at f_pass={config.f_pass}  : {-dB(resp[np.searchsorted(f, config.f_pass)]):.4f} dB")
    for x in (0.01, 0.1, 1, 3):
        print(f"  {x:>4} dB droop reached at f = {f[np.argmax(dB(resp) < -x)]:.4f}")
    plot(f, F, Hf, Ha)


def plot(f, F, Hf, Ha, path='lp.png'):
    '''same layout as main.py: full response + passband zoom'''
    fig, (ax, axz) = plt.subplots(1, 2, figsize=(14, 5), width_ratios=[2, 1])
    plt.sca(ax)
    plt.plot(f, dB(Hf), label='H', color='C0', linestyle='-')
    plt.plot(f, dB(Ha), label='H alias', color='C0', linestyle='--')
    plt.plot(f, dB(Hf*F), label='H * FIR', color='C1', linestyle='-')
    plt.plot(f, dB(Ha*F), label='H alias * FIR', color='C1', linestyle='--')
    plt.axhline(config.attenuation, label=f'{config.attenuation}dB', color='gray', linestyle='--')
    plt.axvline(0.25, color='gray', linestyle='--')
    plt.axvspan(0,             config.f_pass, color='gray', alpha=0.1, linewidth=0)
    plt.axvspan(config.f_stop, 0.5,           color='gray', alpha=0.1, linewidth=0)
    if ALIAS:
        plt.axvspan(config.f_trans_l, config.f_trans_r, color='gray', alpha=0.1, linewidth=0)   # alias zone
    plt.ylim(-200, 20)
    plt.xlim(0, 0.5)
    plt.legend(loc='upper right')
    plt.xlabel('Normalized Frequency (f/f_s)')
    plt.ylabel('Magnitude (dB)')
    plt.title(f'{config.ntaps}-tap FIR')
    axz.axhline(0, color='gray')
    p = f < config.f_pass
    for l in ax.get_lines()[:-2]:  # skip the axhline/axvline
        axz.plot(f[p], l.get_ydata()[p], color=l.get_color(), linestyle=l.get_linestyle())
    pb = [dB(x[p]) for x in (F, Hf, Hf*F)]
    axz.set_xlim(0, config.f_pass)
    axz.set_ylim(min(map(np.min, pb)) - 0.1, max(map(np.max, pb)) + 0.1)
    axz.set_title('passband')
    plt.savefig(path, dpi=100)
    plt.close()
    print(f"saved {path}")


if __name__ == '__main__':
    main()
