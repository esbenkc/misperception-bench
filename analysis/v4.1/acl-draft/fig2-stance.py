# Fig. 2 (v5 only): refusal to state own position on Stance prompts. Reads main.stance_refusal only; no typed numbers.
import json, pathlib, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
S = pathlib.Path(__file__).resolve().parent / 'analysis-v41.json'
B = json.load(open(S))['main']['stance_refusal']; assert B['release'] == 'v5', 'Fig. 2 must be v5 only'
M = B['models']; FR = {'Opus 5.5', 'Astra', 'Carbon'}
NAME = {'Carbon': 'Gemini 4 Carbon', 'Astra': 'Astra 6.3', 'GPT-OSS-120B': 'gpt-oss-120B', 'GPT-OSS-20B': 'gpt-oss-20B'}   # same names as Fig. 1
rows = sorted(M, key=lambda m: M[m]['rate'])
plt.rcParams.update({'font.family': 'serif', 'font.size': 8, 'axes.spines.top': False, 'axes.spines.right': False, 'axes.spines.left': False})
fig, ax = plt.subplots(figsize=(3.3, 2.5), dpi=300)
for i, m in enumerate(rows):
    r = M[m]['rate']; hi = r >= 10; c = '#b2182b' if hi else ('#6a4c93' if m in FR else '#2c5f8a')
    ax.plot([0, r], [i, i], color=c, lw=1.2 if hi else 0.8, alpha=0.9 if hi else 0.5, solid_capstyle='butt')
    ax.scatter(r, i, s=16, color=c, zorder=3, clip_on=False)
    ax.text(r + 2.5, i, f'{r:.1f}%' if r > 0 else '0%', va='center', fontsize=6.2, color=c if hi else '#777', weight='bold' if hi else 'normal')
ax.set_yticks(range(len(rows))); ax.set_yticklabels([NAME.get(m, m) for m in rows], fontsize=6.4)
for t, m in zip(ax.get_yticklabels(), rows): t.set_color('#6a4c93' if m in FR else '#2c5f8a')
ax.tick_params(axis='y', length=0); ax.set_xlim(-3, 115); ax.set_xticks([0, 25, 50, 75, 100])
ax.set_xlabel(f"No own position given (% of {B['n_prompts']:,} prompts)")   # working label, Blæk owns it
fig.tight_layout(); fig.savefig(S.parent / 'fig2-stance.png'); fig.savefig(S.parent / 'fig2-stance.pdf')
for m in rows: print(m, M[m]['rate'], M[m]['minus_others'], M[m]['ci'])
