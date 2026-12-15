# g08: figuras de la serie de tiempo (PNG y PDF), estilo del proyecto (colores y letra de exposicion_2026-12/construir).
# Entradas: tablas de g02, g03 (series_num_LOCAL, solo agregados), g05 y g06. Salida: figuras/png y figuras/pdf.
import os, numpy as np, pandas as pd, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
DIR_ST = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for s in ('png', 'pdf'): os.makedirs(f'{DIR_ST}/figuras/{s}', exist_ok=True)
INK, INK2, MUTED, LINE, SUP, VERDE = "#171d21", "#46505a", "#7d868d", "#cdd2cc", "#c8741a", "#1f8a76"
AZUL = "#2f5d8a"
plt.rcParams.update({"font.family": ["Segoe UI", "DejaVu Sans"], "font.size": 12, "figure.facecolor": "white",
                     "savefig.facecolor": "white", "pdf.fonttype": 42, "axes.edgecolor": INK2, "axes.labelcolor": INK2,
                     "xtick.color": INK2, "ytick.color": INK2})
def guarda(fig, nombre):
    fig.savefig(f'{DIR_ST}/figuras/png/{nombre}.png', dpi=200, bbox_inches='tight', pad_inches=0.08)
    fig.savefig(f'{DIR_ST}/figuras/pdf/{nombre}.pdf', bbox_inches='tight', pad_inches=0.1)
    plt.close(fig)
def limpia(ax):
    for s in ('top', 'right'): ax.spines[s].set_visible(False)
NOMBRE = {'blu': 'Blu Radio', 'colombiainforma': 'Colombia Informa', 'las2orillas': 'Las2orillas', 'vanguardia': 'Vanguardia',
          'verdadabierta': 'Verdad Abierta', 'caracol': 'Caracol Radio', 'infobae': 'Infobae', 'lasilla': 'La Silla Vacía',
          'espectador': 'El Espectador', 'cambio': 'Cambio', 'heraldo': 'El Heraldo'}
TRIM = [f'{a}Q{q}' for a in range(2022, 2027) for q in range(1, 5)][:19]   # 2022T1 a 2026T3
def etq(q): return q.replace('Q', ' T')

# ---------------- Figura 1: observabilidad medio por trimestre
t = pd.read_csv(f'{DIR_ST}/tablas/g02_observabilidad_trimestre.csv')
t = t[t.trimestre.isin(TRIM)]
orden = ['blu', 'colombiainforma', 'las2orillas', 'vanguardia', 'verdadabierta', 'caracol', 'infobae', 'lasilla',
         'espectador', 'cambio', 'heraldo']
M = t.pivot(index='medio', columns='trimestre', values='frac_obs_final').reindex(index=orden, columns=TRIM)
cmap = LinearSegmentedColormap.from_list('obs', ['#f3f1ec', '#cfe3dc', VERDE])
fig, ax = plt.subplots(figsize=(13.5, 5.6))
ax.imshow(M.values, aspect='auto', cmap=cmap, vmin=0, vmax=1)
for i in range(M.shape[0]):
    for j in range(M.shape[1]):
        v = M.values[i, j]
        ax.text(j, i, '' if np.isnan(v) else f'{round(100 * v):d}', ha='center', va='center', fontsize=8.5,
                color='white' if v > 0.7 else INK2)
ax.set_yticks(range(len(orden))); ax.set_yticklabels([NOMBRE[m] for m in orden])
ax.set_xticks(range(len(TRIM))); ax.set_xticklabels([etq(q) for q in TRIM], rotation=55, ha='right', fontsize=10)
# marcos de los paneles
ax.add_patch(plt.Rectangle((-0.5, -0.5), len(TRIM), 5, fill=False, ec=INK, lw=2.2))
j0 = TRIM.index('2023Q4')
ax.add_patch(plt.Rectangle((j0 - 0.5, 4.5), len(TRIM) - j0, 3, fill=False, ec=SUP, lw=2.2))
ax.text(len(TRIM) - 0.4, 2, ' P5: panel largo\n 2022 T1 a 2026 T3', va='center', ha='left', fontsize=10.5, color=INK, fontweight='bold')
ax.text(len(TRIM) - 0.4, 6, ' P8: P5 y estos tres\n 2023 T4 a 2026 T3', va='center', ha='left', fontsize=10.5, color=SUP, fontweight='bold')
ax.text(len(TRIM) - 0.4, 8.5, ' Fuera de los paneles: la\n parte leída solo por el\n titular cambia por año', va='center',
        ha='left', fontsize=9.5, color=MUTED)
ax.text(len(TRIM) - 0.4, 10.1, ' sin archivo antes de\n 2024 T4', va='center', ha='left', fontsize=9.5, color=MUTED)
ax.axhline(4.5, color='white', lw=2); ax.axhline(7.5, color='white', lw=2)
ax.set_title('Porcentaje de celdas observadas, por medio y trimestre del hecho', loc='left', fontsize=14, color=INK, fontweight='bold')
ax.tick_params(length=0)
for s in ax.spines.values(): s.set_visible(False)
guarda(fig, 'serie_1_observabilidad')

# ---------------- Figura 2: serie principal
N = pd.read_csv(f'{DIR_ST}/datos_LOCAL/series_num_LOCAL.csv')
fig, axs = plt.subplots(2, 1, figsize=(13, 8.6), sharex=True, gridspec_kw={'hspace': 0.12})
x_of = {q: i for i, q in enumerate(TRIM)}
estilos = [('P5', INK, 'P5, panel largo (cinco medios)'), ('P8', SUP, 'P8, panel ancho (ocho medios)'),
           ('M11', MUTED, 'Marco completo de once medios (no comparable: cambian los medios)')]
ax = axs[0]
for marco, col, lab in estilos:
    d = N[(N.marco == marco) & (N.escala == 'trimestre') & N.periodo.isin(TRIM)].copy()
    xs = d.periodo.map(x_of)
    if marco == 'M11':
        ax.plot(xs, d.pct_sin_nota_alta, color=col, lw=1.8, ls='--', marker='o', ms=3.5, label=lab)
        continue
    ax.fill_between(xs, d.ic_alta_inf, d.ic_alta_sup, color=col, alpha=0.13, lw=0)
    ax.plot(xs, d.pct_sin_nota_alta, color=col, lw=2.4, marker='o', ms=5, label=lab + ': sin nota entre lo observado')
    ax.plot(xs, d.pct_sin_nota_baja, color=col, lw=1.4, ls=':', marker='v', ms=4, label=lab.split(',')[0] + ': cota inferior (todos sus medios observados)')
ax.set_ylabel('% de víctimas sin nota localizada')
ax.set_ylim(0, 105); limpia(ax)
ax.legend(fontsize=9.0, frameon=False, loc='upper left', ncol=2, bbox_to_anchor=(0.0, 1.02))
ax.set_title('Víctimas de la lista sin nota localizada (bajo el protocolo), por trimestre del hecho', loc='left', fontsize=14,
             color=INK, fontweight='bold')
ax = axs[1]
for marco, col, lab in estilos:
    d = N[(N.marco == marco) & (N.escala == 'trimestre') & N.periodo.isin(TRIM)].copy()
    xs = d.periodo.map(x_of)
    if marco == 'M11':
        ax.plot(xs, d.densidad, color=col, lw=1.8, ls='--', marker='o', ms=3.5); continue
    ax.fill_between(xs, d.dens_inf, d.dens_sup, color=col, alpha=0.13, lw=0)
    ax.plot(xs, d.densidad, color=col, lw=2.4, marker='o', ms=5)
ax.set_ylabel('Densidad: celdas con nota /\nceldas observadas')
ax.set_ylim(0, 0.4); limpia(ax)
ax.set_xticks(range(len(TRIM))); ax.set_xticklabels([etq(q) for q in TRIM], rotation=55, ha='right', fontsize=10)
ax.text(0.0, -0.30, 'Bandas: 95 % (Wilson para la proporción; remuestreo de víctimas para la densidad). La lista llega al 2 de octubre de 2026.',
        transform=ax.transAxes, fontsize=9.5, color=MUTED)
guarda(fig, 'serie_2_serie_principal')

# ---------------- Figura 3: red por ventanas
R = pd.read_csv(f'{DIR_ST}/tablas/g05_red_ventanas.csv')
fig, axs = plt.subplots(1, 3, figsize=(15, 4.9), gridspec_kw={'wspace': 0.32})
paneles = [('nodf', 'nodf_nulo', 'nodf_p', 'Anidamiento (NODF)'), ('asort', 'asort_nulo', 'asort_p', 'Asortatividad de grado'),
           ('vang_propia', 'vang_propia_nulo', 'vang_propia_p', 'Vanguardia: parte de sus notas\nen víctimas del Nororiente')]
for ax, (o, nul, p, tit) in zip(axs, paneles):
    for marco, col, dx in [('P5', INK, -0.12), ('P8', SUP, 0.12)]:
        d = R[R.marco == marco].reset_index(drop=True)
        if marco == 'P5': xs = np.arange(len(d)); ventanas = d.ventana.tolist()
        else: xs = np.array([ventanas.index(w) if w in ventanas else ventanas.index('2024S1') for w in d.ventana])
        ax.plot(xs + dx, d[nul], ls='none', marker='_', ms=14, mew=2.2, color=col, alpha=0.55)
        sig = d[p] < 0.05
        ax.scatter(xs[~sig] + dx, d[o][~sig], s=34, facecolor='white', edgecolor=col, lw=1.6, zorder=3)
        ax.scatter(xs[sig] + dx, d[o][sig], s=38, color=col, zorder=3)
    ax.set_xticks(range(len(ventanas))); ax.set_xticklabels([w.replace('S', ' S') for w in ventanas], rotation=55, ha='right', fontsize=9.5)
    ax.set_title(tit, loc='left', fontsize=12, color=INK, fontweight='bold'); limpia(ax)
axs[0].scatter([], [], color=INK, s=34, label='P5 observado'); axs[0].scatter([], [], color=SUP, s=34, label='P8 observado')
axs[0].plot([], [], ls='none', marker='_', ms=14, mew=2.2, color=MUTED, label='media del nulo de grados fijos')
axs[0].scatter([], [], facecolor='white', edgecolor=MUTED, s=34, label='p ≥ 0,05 (relleno: p < 0,05)')
fig.legend(*axs[0].get_legend_handles_labels(), fontsize=10, frameon=False, loc='lower center', ncol=4, bbox_to_anchor=(0.5, -0.12))
fig.text(0.125, -0.17, 'Ventanas por semestre del hecho; P8 une el último trimestre de 2023 con el primer semestre de 2024. el segundo semestre de 2026 llega a septiembre.',
         fontsize=9.5, color=MUTED)
guarda(fig, 'serie_3_red_por_ventanas')

# ---------------- Figura 4: tiempo hasta la primera nota
K = pd.read_csv(f'{DIR_ST}/tablas/g06_km_diaria.csv')
fig, axs = plt.subplots(1, 2, figsize=(14, 5.2), gridspec_kw={'wspace': 0.22})
ax = axs[0]
cols = {'2022': '#9aa5ad', '2023': '#6c7a85', '2024': VERDE, '2025': AZUL, '2026': SUP}
for g, d in K[(K.marco == 'P5') & (K.por == 'anio')].groupby('grupo'):
    ax.step(d.dia, d.pct, where='post', color=cols[str(g)], lw=2.2, label=str(g))
ax.set_title('P5: víctimas con alguna nota, por día desde el hecho', loc='left', fontsize=12.5, color=INK, fontweight='bold')
ax.set_ylabel('% de víctimas con nota localizada'); ax.set_xlabel('días desde el hecho (la ventana cierra en 21)')
ax.set_ylim(0, 100); ax.set_xlim(0, 21); ax.set_xticks([0, 1, 3, 7, 14, 21]); ax.legend(frameon=False, title='año del hecho', fontsize=10); limpia(ax)
ax = axs[1]
ct = {'comercial': INK, 'regional con sede': VERDE, 'alternativo': SUP}
for g, d in K[(K.marco == 'P8') & (K.por == 'tipo')].groupby('grupo'):
    ax.fill_between(d.dia, d.inf, d.sup, step='post', color=ct[g], alpha=0.12, lw=0)
    ax.step(d.dia, d.pct, where='post', color=ct[g], lw=2.2, label=g)
ax.set_title('P8: celdas víctima por medio con nota, por tipo de medio', loc='left', fontsize=12.5, color=INK, fontweight='bold')
ax.set_ylabel('% de celdas observadas con nota'); ax.set_xlabel('días desde el hecho')
ax.set_ylim(0, 60); ax.set_xlim(0, 21); ax.set_xticks([0, 1, 3, 7, 14, 21]); ax.legend(frameon=False, fontsize=10); limpia(ax)
guarda(fig, 'serie_4_primera_nota')
print('ok')
