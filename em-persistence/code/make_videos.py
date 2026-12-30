"""Render the two EM videos. Usage: python make_videos.py OUTDIR [--test]
Needs numpy, matplotlib and ffmpeg."""
import os, subprocess, sys
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import Polygon
from em_model import run, TRUE_MU

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = {'reg': 'DejaVu Sans', 'bold': 'DejaVu Sans'}
def fp(kind, size):
    p = os.path.join(HERE, f'fam-{kind}.ttf')
    if os.path.exists(p):
        return font_manager.FontProperties(fname=p, size=size)
    return font_manager.FontProperties(family=FONT[kind], weight='bold' if kind == 'bold' else 'normal', size=size)

INK, SOFT, LINE = '#1b2a4a', '#53617c', '#d5deeb'
A, B, MID = [np.array(matplotlib.colors.to_rgb(c)) for c in ('#2f6fd0', '#d9730d', '#a9b2c1')]
FPS, STEPS = 30, 18
ease = lambda u: u * u * (3 - 2 * u)

def mix(ra):
    ra = ra[:, None]
    return np.where(ra > .5, MID + (A - MID) * (2 * ra - 1), MID + (B - MID) * (1 - 2 * ra))

def timeline():
    """(frames, kind, round) segments, the same for both videos."""
    seg = [(75, 'start', 0)]
    for t in range(1, STEPS + 1):
        slow = t <= 4
        seg += [(33 if slow else 12, 'E', t), (36 if slow else 15, 'M', t)]
    return seg + [(120, 'end', STEPS)]

def render(weighted, out, only=None):
    X, w, H = run(weighted, STEPS)
    fig = plt.figure(figsize=(10.8, 12), dpi=100, facecolor='white')
    ax = fig.add_axes([.095, .255, .875, .605])
    ax.set(xlim=(-1.6, 9), ylim=(-.2, 11.4))
    for s in ('top', 'right'): ax.spines[s].set_visible(False)
    for s in ('left', 'bottom'): ax.spines[s].set_color('#aab6c9')
    ax.set_xticks([0, 2, 4, 6, 8]); ax.set_yticks([0, 2, 4, 6, 8, 10])
    ax.tick_params(colors=SOFT, length=0, pad=8)
    for l in ax.get_xticklabels() + ax.get_yticklabels(): l.set_fontproperties(fp('reg', 21))
    ax.set_xlabel('Birth', fontproperties=fp('reg', 24), color=SOFT, labelpad=4)
    ax.set_ylabel('Death', fontproperties=fp('reg', 24), color=SOFT, labelpad=4)
    ax.plot([-.2, 9], [-.2, 9], color=SOFT, lw=2, ls=(0, (6, 4)), zorder=1)
    size = 62 * w if weighted else np.full(len(X), 150)
    dots = ax.scatter(*X.T, s=size, c=[MID] * len(X), edgecolors='white', linewidths=1, zorder=3, alpha=.9)
    ax.scatter(*TRUE_MU.T, marker='D', s=190, facecolors='white', edgecolors=INK, linewidths=3, zorder=6)
    th = np.linspace(0, 2 * np.pi, 90); circ = np.stack([np.cos(th), np.sin(th)])
    ell, cross, tag = [], [], []
    for k, c in enumerate((A, B)):
        p = Polygon(circ.T, closed=True, facecolor=(*c, .09), edgecolor=c, lw=4, ls='-' if k == 0 else (0, (4, 2)), zorder=4)
        ax.add_patch(p); ell.append(p)
        cross.append(ax.plot([0], [0], marker='P', ms=21, mfc=c, mec='white', mew=2, zorder=7)[0])
        tag.append(ax.text(0, 0, 'AB'[k], fontproperties=fp('bold', 30), color=c * .8, zorder=8, va='center'))
    fig.text(.03, .945, 'Weights on' if weighted else 'Weights off', fontproperties=fp('bold', 46), color=INK, va='center')
    fig.text(.03, .897, 'weight = death \u2212 birth' if weighted else 'every dot counts the same', fontproperties=fp('reg', 27), color=SOFT, va='center')
    rnd = fig.text(.97, .945, '', fontproperties=fp('bold', 32), color=INK, ha='right', va='center')
    phase = fig.text(.97, .897, '', fontproperties=fp('reg', 27), color=SOFT, ha='right', va='center')
    lx = fig.add_axes([.42, .04, .53, .125])
    ll = np.array([h['ll'] for h in H]); pad = np.ptp(ll) * .15
    lx.set(xlim=(-.3, STEPS + .4), ylim=(ll.min() - pad, ll.max() + pad)); lx.set_yticks([]); lx.set_xticks([])
    for s in ('top', 'right', 'left'): lx.spines[s].set_visible(False)
    lx.spines['bottom'].set_color('#aab6c9')
    line, = lx.plot([], [], color=INK, lw=3); head, = lx.plot([], [], 'o', ms=11, color=INK)
    fig.text(.03, .128, 'Log-likelihood', fontproperties=fp('bold', 26), color=INK, va='center')
    val = fig.text(.03, .082, '', fontproperties=fp('reg', 26), color=SOFT, va='center')
    fig.canvas.draw()
    wd, ht = fig.canvas.get_width_height()
    tmp = out[:-4] + '.part.mp4'
    pipe = None if only else subprocess.Popen(
        ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{wd}x{ht}', '-r', str(FPS), '-i', '-',
         '-c:v', 'libx264', '-crf', '20', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', tmp], stdin=subprocess.PIPE)
    n = 0
    for frames, kind, t in timeline():
        for f in range(frames):
            n += 1
            if only and n not in only: continue
            u = ease(min(1, (f + 1) / (frames * .8)))
            if kind == 'start':
                col, h0, h1, u2 = np.tile(MID, (len(X), 1)), H[0], H[0], 0
                r_txt, p_txt = 'Start', 'two guesses, A and B'
            elif kind == 'E':
                prev = np.tile(MID, (len(X), 1)) if t == 1 else mix(H[t - 2]['r'][:, 0])
                col = prev + (mix(H[t - 1]['r'][:, 0]) - prev) * u
                h0 = h1 = H[t - 1]; u2 = 0
                r_txt, p_txt = f'Round {t}', 'E-step: who owns each dot?'
            else:
                col = mix(H[t - 1]['r'][:, 0]); h0, h1, u2 = H[t - 1], H[t], u
                r_txt, p_txt = f'Round {t}', 'M-step: move A and B'
                if kind == 'end': col = mix(H[t]['r'][:, 0]); h0 = h1; r_txt, p_txt = 'Settled', f'after {STEPS} rounds'
            dots.set_facecolor(np.clip(col, 0, 1))
            for k in range(2):
                m = h0['mu'][k] + (h1['mu'][k] - h0['mu'][k]) * u2
                S = h0['S'][k] + (h1['S'][k] - h0['S'][k]) * u2
                ell[k].set_xy((np.linalg.cholesky(S) @ circ).T + m)
                cross[k].set_data([m[0]], [m[1]]); tag[k].set_position((m[0] + .33, m[1] + .42))
            x = 0 if kind in ('start',) else (t - 1 if kind == 'E' else (t - 1 + u2 if kind == 'M' else t))
            i = int(x); y = np.interp(x, range(STEPS + 1), ll)
            line.set_data([*range(i + 1), x], [*ll[:i + 1], y]); head.set_data([x], [y])
            val.set_text(f'{y:.1f}'.replace('-', '\u2212')); rnd.set_text(r_txt); phase.set_text(p_txt)
            fig.canvas.draw()
            if only: fig.savefig(out[:-4] + f'-{n:04d}.png', dpi=100)
            else: pipe.stdin.write(fig.canvas.buffer_rgba())
    if pipe:
        pipe.stdin.close()
        if pipe.wait(): sys.exit('ffmpeg failed')
        os.replace(tmp, out)
        fig.savefig(out[:-4] + '-end.png', dpi=100)
    plt.close(fig)
    return H

if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    total = sum(s[0] for s in timeline())
    for name, wt in (('weights-off', False), ('weights-on', True)):
        H = render(wt, os.path.join(out, name + '.mp4'), {40, 165, total} if '--test' in sys.argv else None)
        print(name, total / FPS, 's', H[-1]['mu'].round(2).tolist(), H[-1]['pi'].round(2), round(H[-1]['ll'], 1), H[-1]['ll'] - H[-2]['ll'])
