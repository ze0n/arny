import sys; sys.path.insert(0, "/tmp/claude-1000/-home-ze0n-workspace-arny/fd8284ed-e1a7-42b8-aa07-6c09769eead4/scratchpad/eda")
from nb import NB
n = NB()

n.md(r"""
# 00 — EDA: разведочный анализ датасета A51 / Katz et al.

Чистый взгляд на **сырые файлы**, до всякого моделирования. Ноутбук намеренно читает
`sources/data_set/*.csv` напрямую, а не через `arny.data.load()`: смысл в том, чтобы увидеть
данные **как они есть**, включая то, что пайплайн потом чинит или выбрасывает.

Единственный авторитет по этим данным — `sources/data_set/README.md`. Всё в `docs/` написано
до публикации постановки задачи и ошибается в знаке метки.

**Что здесь есть**

| § | тема | зачем |
|---|---|---|
| 1 | схема обоих файлов | что вообще есть в колонках |
| 2 | три белка | их всего три — это определяет всю постановку |
| 3 | `rscore` | распределение, шкала, порог |
| 4 | отрицательный хвост | −249 это не «слабое связывание» |
| 5 | повторы и шумовой потолок | верхняя граница любой модели |
| 6 | геометрия библиотеки | длина, рамка считывания, скрещенность |
| 7 | `design_class` | сильнейшая утечка в файле |
| 8 | вторичная структура | она **приложена**, а не предсказывается |
| 9 | анатомия шпильки | стебель / петля / балдж — где сидит специфичность |
| 10 | расстояние до дикого типа | ось экстраполяции |
| 11 | ортогональность | матрица «семейство аптамера × белок» |
| 12 | что вообще коррелирует с меткой | ранговые корреляции |
| 13 | аномалии и качество данных | то, что стоит выкинуть осознанно |
| 14 | выводы | что из этого следует для модели |
""")

n.code(r"""
# --- настройка -------------------------------------------------------------------------
from pathlib import Path
import sys, warnings

import numpy as np
import pandas as pd
import matplotlib as mpl
import matplotlib.pyplot as plt
from scipy.stats import spearmanr

warnings.filterwarnings("ignore", category=FutureWarning)

ROOT = Path.cwd()
while not (ROOT / "src" / "arny").exists() and ROOT != ROOT.parent:
    ROOT = ROOT.parent
sys.path.insert(0, str(ROOT / "src"))
DATA = ROOT / "sources" / "data_set"
print("корень репозитория:", ROOT)

# --- палитра ---------------------------------------------------------------------------
# Категориальные слоты в фиксированном порядке (не циклические). Ровно три белка -> ровно
# три слота, и первые три слота проходят валидацию на ВСЕХ парах, а не только на соседних,
# что нужно для scatter. Текст всегда чернилами, не цветом серии.
INK, MUTED, GRID = "#191919", "#666666", "#e4e4e4"
BLUE, ORANGE, AQUA = "#257de0", "#f47230", "#00b894"
CRIT, GOOD, WARN = "#dc3c3d", "#0aac23", "#fbb315"
SEQ = ["#cce3fd", "#9dc8f7", "#6aabf1", "#338ced", "#2370cd", "#1b64be", "#0f4a96"]
PROT = {"PP7": BLUE, "MS2": ORANGE, "Qb": AQUA}      # цвет закреплён за сущностью навсегда

mpl.rcParams.update({
    "figure.facecolor": "white", "axes.facecolor": "white",
    "axes.edgecolor": GRID, "axes.linewidth": 0.8,
    "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.titlesize": 10.5, "axes.titleweight": "semibold", "axes.titlelocation": "left",
    "axes.labelsize": 9, "axes.labelcolor": MUTED,
    "xtick.labelsize": 8.5, "ytick.labelsize": 8.5,
    "xtick.color": MUTED, "ytick.color": MUTED,
    "text.color": INK, "legend.frameon": False, "legend.fontsize": 8.5,
    "figure.dpi": 110, "savefig.bbox": "tight",
})

def tidy(ax, title=None, x=None, y=None):
    if title: ax.set_title(title, color=INK, pad=8)
    if x: ax.set_xlabel(x)
    if y: ax.set_ylabel(y)
    ax.tick_params(length=0)
    return ax
""")

n.md(r"""
## 1. Схема: два файла, соединение по имени белка

`interactions.csv` ⋈ `RBPs.csv` по `interactions.rbp` = `RBPs.name`.
""")

n.code(r"""
inter = pd.read_csv(DATA / "interactions.csv")
rbps  = pd.read_csv(DATA / "RBPs.csv")
print(f"interactions: {inter.shape[0]:,} строк x {inter.shape[1]} колонок")
print(f"RBPs:         {rbps.shape[0]} строк x {rbps.shape[1]} колонок")

rows = []
for c in inter.columns:
    s = inter[c]
    rows.append({
        "колонка": c, "тип": str(s.dtype), "различных": s.nunique(dropna=True),
        "пропусков": int(s.isna().sum()),
        "пример": str(s.dropna().iloc[0])[:30],
        "мин": round(float(s.min()), 2) if s.dtype.kind in "if" else "",
        "макс": round(float(s.max()), 2) if s.dtype.kind in "if" else "",
    })
display(pd.DataFrame(rows).set_index("колонка"))

# Соединение обязано быть many_to_one и не менять число строк.
assert set(inter.rbp) <= set(rbps.name), "в interactions есть белок, которого нет в RBPs"
df = inter.merge(rbps, left_on="rbp", right_on="name", how="left", validate="many_to_one")
assert len(df) == len(inter), "соединение изменило число строк"
print(f"\nпосле соединения: {df.shape[0]:,} x {df.shape[1]}  — число строк не изменилось")
""")

n.md(r"""
### Ключи: на что опираться

`aptamer_id` — стабильный ключ сайта. Он **не** взаимозаменяем с последовательностью.
""")

n.code(r"""
print("aptamer_id различных:   ", inter.aptamer_id.nunique())
print("aptamer_rna различных:  ", inter.aptamer_rna.nunique())
print("variant_id различных:   ", inter.variant_id.nunique())
print()
print("id с >1 последовательностью:", int((inter.groupby('aptamer_id').aptamer_rna.nunique() > 1).sum()))
print("последовательностей с >1 id:", int((inter.groupby('aptamer_rna').aptamer_id.nunique() > 1).sum()))
g = inter.groupby("aptamer_id").variant_id.nunique()
print(f"id с >1 variant_id:          {int((g > 1).sum())}  (всего variant_id в них: {int(g[g>1].sum())})")
print("\n-> 9851 id на 9850 последовательностей: одна последовательность носит два id.")
print("   Ключ — aptamer_id, если только вы НЕ хотите объединить по последовательности.")

print("\nдубли (aptamer_id, rbp):", int(inter.duplicated(['aptamer_id','rbp']).sum()),
      "— это ровно повторные измерения, см. §5. Слепой dedupe их уничтожит.")
""")

n.md(r"""
## 2. Три белка

Три. Не «мало» — ровно три. Это важнее любой архитектурной детали: ось «невиданный белок»
не является выборочной, это три поимённых переноса без доверительного интервала между ними.
""")

n.code(r"""
view = rbps[["name","protein","source_organism","aa_length","wt_binding_site_rna",
             "wt_binding_site_structure","changes_from_wt","addgene_id"]]
display(view.set_index("name"))

print("Это НЕ природные белки: aa_seq != wt_aa_seq.")
for _, r in rbps.iterrows():
    print(f"  {r['name']:4s} конструкт {r.aa_length} аа, отличия от дикого типа: {r.changes_from_wt[:60]}")
print("\ndelF-G — делеция FG-петли, стандартный приём против сборки капсида.")
""")

n.md(r"""
### Анатомия трёх диких сайтов

README датасета задаёт специфичность **анатомией**, а не линейным мотивом. Проверим, что
парсер `arny.anatomy` воспроизводит опубликованную таблицу.
""")

n.code(r"""
from arny import anatomy

rows = []
for _, r in rbps.iterrows():
    a = anatomy.parse(r.wt_binding_site_structure)
    rows.append({"белок": r["name"], "сайт": r.wt_binding_site_rna,
                 "структура": r.wt_binding_site_structure,
                 "верх. стебель": a["upper_stem_bp"], "петля": a["loop_len"],
                 "балдж": a["bulge5"] + a["bulge3"], "ниж. стебель": a["lower_stem_bp"]})
wt = pd.DataFrame(rows).set_index("белок")
display(wt)

print("README датасета утверждает:")
print("  PCP (PP7): верхний стебель 4 bp и больше, петля 5-8 нт, слабая зависимость от балджа")
print("  MCP (MS2): верхний стебель 2 bp, петля 4-5 нт, балдж ОБЯЗАТЕЛЕН")
print("  QCP (Qb):  между ними")
assert wt.loc["MS2", "верх. стебель"] == 2 and wt.loc["MS2", "петля"] == 4
assert wt.loc["PP7", "верх. стебель"] == 4 and 5 <= wt.loc["PP7", "петля"] <= 8
print("\nOK: парсер независимо воспроизводит опубликованный консенсус для MS2 и PP7.")
print("Для Qb README говорит только «между ними» — это не правило, поэтому в коде для Qb")
print("используется L1-расстояние до его собственной дикой анатомии, а не выдуманный диапазон.")
""")

n.md(r"""
## 3. `rscore` — метка

Формально это **логарифм отношения правдоподобий**, а не измеренная величина: сводка кривой
доза-ответ (наклон, R², sd по трём верхним уровням индукции) оценивается под гауссианой
положительного контроля против гауссианы отрицательного.

**Высокий `rscore` = сильная репрессия = сильное связывание.** Знак противоположен тому, что
предполагалось в `docs/`.
""")

n.code(r"""
y = df.rscore
print(f"диапазон   {y.min():.2f} .. {y.max():.2f}")
print(f"медиана    {y.median():.3f}     среднее {y.mean():.3f}     sd {y.std():.3f}")
print(f"асимметрия {y.skew():.2f}       эксцесс {y.kurt():.1f}")
print(f"совпадающих значений: {len(y) - y.nunique()}  (значения непрерывные)")
print()
q = y.quantile([.001,.01,.05,.25,.5,.75,.95,.99,.999]).round(2)
display(q.to_frame("rscore").T)

bins = [(-1e9,-100,"< -100  катастрофа"),(-100,-20,"-100..-20"),(-20,-5,"-20..-5"),
        (-5,-1,"-5..-1"),(-1,1,"-1..+1  «ничего не произошло»"),(1,3.5,"+1..+3.5  серая зона"),
        (3.5,10,"+3.5..+10  связывание"),(10,1e9,"> +10  сильное")]
tab = pd.DataFrame([{"диапазон": lab, "строк": int(((y>=lo)&(y<hi)).sum()),
                     "доля": f"{((y>=lo)&(y<hi)).mean():.1%}"} for lo,hi,lab in bins])
display(tab.set_index("диапазон"))
""")

n.code(r"""
fig, ax = plt.subplots(1, 3, figsize=(13, 3.2))

# Слева: полный диапазон. Хвост настолько длинный, что основная масса схлопывается в
# одну колонку — это и есть сообщение, поэтому график оставлен как есть.
ax[0].hist(y, bins=120, color=BLUE)
ax[0].axvline(3.5, color=CRIT, lw=1.5, ls="--")
ax[0].annotate("порог 3.5", xy=(3.5, ax[0].get_ylim()[1]*0.9), xytext=(-70, 0),
               textcoords="offset points", color=CRIT, fontsize=8.5)
tidy(ax[0], "Полный диапазон: хвост съедает картинку", "rscore", "строк")

# В центре: обрезанный вид — то, что на самом деле моделируется.
ax[1].hist(y.clip(-20, 50), bins=120, color=BLUE)
ax[1].axvline(3.5, color=CRIT, lw=1.5, ls="--")
tidy(ax[1], "Обрезка [-20, 50]: 13.5% строк прижаты слева", "rscore (обрезан)", "строк")

# Справа: ECDF, log-ось по x для отрицательной части невозможна -> symlog.
xs = np.sort(y.values)
ax[2].plot(xs, np.linspace(0, 1, len(xs)), color=INK, lw=1.6)
ax[2].set_xscale("symlog", linthresh=10)
ax[2].axvline(3.5, color=CRIT, lw=1.5, ls="--")
ax[2].axhline((y <= 3.5).mean(), color=MUTED, lw=0.8, ls=":")
tidy(ax[2], f"ECDF (symlog): связывателей {(y>3.5).mean():.1%}", "rscore", "F(x)")
plt.tight_layout(); plt.show()

print("Распределение НЕ бимодальное: 20% библиотеки сидит в [-1, +1] — индукция не меняет ничего.")
""")

n.md(r"""
### По белкам шкалы разные

Настолько разные, что сравнивать абсолютные ошибки между белками бессмысленно.
""")

n.code(r"""
stat = df.groupby("rbp").rscore.agg(
    строк="size", среднее="mean", медиана="median", sd="std",
    **{"доля>3.5": lambda s: (s > 3.5).mean(), "доля<-20": lambda s: (s < -20).mean()}).round(3)
display(stat.loc[["PP7","MS2","Qb"]])

fig, ax = plt.subplots(1, 2, figsize=(11, 3.3))
order = ["PP7", "MS2", "Qb"]
for i, p in enumerate(order):
    v = df.loc[df.rbp == p, "rscore"].clip(-60, 50)
    ax[0].hist(v, bins=70, histtype="step", lw=1.8, color=PROT[p], label=p)
ax[0].axvline(3.5, color=CRIT, lw=1.2, ls="--")
ax[0].legend(loc="upper left")
tidy(ax[0], "Распределение по белкам (обрезано до -60 для читаемости)", "rscore", "строк")

# Боксплот без выбросов: интерес в теле распределения, хвост показан слева.
bp = ax[1].boxplot([df.loc[df.rbp==p,"rscore"].clip(-60,50) for p in order],
                   labels=order, patch_artist=True, showfliers=False, widths=0.55,
                   medianprops=dict(color=INK, lw=1.6))
for patch, p in zip(bp["boxes"], order):
    patch.set_facecolor(PROT[p]); patch.set_alpha(0.75); patch.set_edgecolor(PROT[p])
ax[1].axhline(3.5, color=CRIT, lw=1.2, ls="--")
tidy(ax[1], "Qb: и больше связывателей, и больше катастроф", "", "rscore")
plt.tight_layout(); plt.show()
""")

n.md(r"""
## 4. Отрицательный хвост — что это на самом деле

`rscore` **не ограничен снизу**. Сильно отрицательное значение означает, что репортёр при
индукции пошёл **вверх** — это другое событие, записанное в ту же колонку, а не «очень
слабое связывание».

Проверим, с чем он связан.
""")

n.code(r"""
df["диапазон"] = pd.cut(df.rscore, [-300,-100,-50,-20,-5,1,3.5,50],
                        labels=["<-100","-100..-50","-50..-20","-20..-5","-5..+1","+1..3.5",">3.5"])
t = df.groupby("диапазон", observed=True).agg(
    строк=("rscore","size"), средняя_MFE=("mfe","mean"), средняя_длина=("site_length","mean"),
    доля_без_структуры=("mfe", lambda s: (s >= -0.01).mean())).round(3)
display(t)

fig, ax = plt.subplots(1, 2, figsize=(11, 3.3))
ax[0].bar(range(len(t)), t.средняя_MFE, color=BLUE, width=0.65)
ax[0].set_xticks(range(len(t))); ax[0].set_xticklabels(t.index, rotation=30, ha="right")
for i, v in enumerate(t.средняя_MFE):
    ax[0].annotate(f"{v:.2f}", (i, v), textcoords="offset points", xytext=(0,-13),
                   ha="center", fontsize=8, color=INK)
tidy(ax[0], "Чем глубже хвост, тем слабее структура сайта", "", "средняя MFE")

# Медианный rscore по бинам MFE: 25k точек в scatter — это каша, биннинг честнее.
df["mfe_bin"] = pd.qcut(df.mfe, 12, duplicates="drop")
m = df.groupby("mfe_bin", observed=True).agg(mfe=("mfe","mean"), med=("rscore","median"),
                                             lo=("rscore", lambda s: s.quantile(.25)),
                                             hi=("rscore", lambda s: s.quantile(.75)))
ax[1].fill_between(m.mfe, m.lo, m.hi, color=BLUE, alpha=0.18)
ax[1].plot(m.mfe, m.med, color=BLUE, lw=2, marker="o", ms=5)
ax[1].axhline(0, color=MUTED, lw=0.8)
tidy(ax[1], "Медиана rscore по бинам MFE (лента = межквартильный размах)", "MFE", "rscore")
plt.tight_layout(); plt.show()

print(f"spearman(mfe, rscore) = {spearmanr(df.mfe, df.rscore).statistic:+.3f}")
print("MFE отрицательнее = структура прочнее = rscore выше.")
print("\nВывод: значительная часть хвоста — артефакт метрики на несворачивающихся")
print("конструкциях. Логарифм отношения правдоподобий на плохой подгонке улетает в -249.")
""")

n.md(r"""
Но **не весь** хвост — артефакт. Проверим по повторным измерениям, воспроизводится ли он.
""")

n.code(r"""
r = df[df.replicate_group.notna()]
g = r.groupby("replicate_group").rscore.agg(["min","max","mean","std","size"])
deep = g[g["mean"] < -20].sort_values("std")
print(f"групп повторов со средним ниже -20: {len(deep)} из {len(g)}\n")
display(deep.round(1))
print("Некоторые воспроизводятся идеально (sd 0.8), другие — чистый шум (sd 73).")
print("По ОДНОЙ строке из хвоста нельзя сказать, реальный это эффект или сбой измерения.")
print("Поэтому в config.py стоит y_clip = [-20, 50].")
""")

n.md(r"""
## 5. Повторы и шумовой потолок

55 групп повторов — **единственная** оценка шума в датасете, и она тонкая.
Слепой `drop_duplicates` по (аптамер, белок) удаляет ровно эти 100 строк.
""")

n.code(r"""
print(f"строк с меткой повтора: {r.shape[0]}, групп: {r.replicate_group.nunique()}")
print("размеры групп:", r.groupby('replicate_group').size().value_counts().sort_index().to_dict())
print("групп, пересекающих >1 белок:", int((r.groupby('replicate_group').rbp.nunique()>1).sum()))

# Все пары внутри групп, симметризованные, на обрезанных значениях.
A, B = [], []
for _, sub in r.groupby("replicate_group"):
    v = sub.rscore.to_numpy()
    for i in range(len(v)):
        for j in range(i+1, len(v)):
            A += [v[i], v[j]]; B += [v[j], v[i]]
A, B = np.clip(A, -20, 50), np.clip(B, -20, 50)
rho = spearmanr(A, B).statistic

# Бутстрап по ГРУППАМ, не по парам: пары вложены в группы.
groups = [s.rscore.to_numpy() for _, s in r.groupby("replicate_group")]
rng = np.random.default_rng(0); boot = []
for _ in range(2000):
    xa, xb = [], []
    for k in rng.integers(0, len(groups), len(groups)):
        v = groups[k]
        for i in range(len(v)):
            for j in range(i+1, len(v)):
                xa += [v[i], v[j]]; xb += [v[j], v[i]]
    boot.append(spearmanr(np.clip(xa,-20,50), np.clip(xb,-20,50)).statistic)
lo, hi = np.percentile(boot, [2.5, 97.5])
print(f"\nпотолок: spearman {rho:.3f}, 95% ДИ [{lo:.3f}, {hi:.3f}]")
print(f"поправка на затухание sqrt(rho) = {np.sqrt(rho):.3f} — предел для ИДЕАЛЬНОЙ модели")
print(f"опубликованные модели дают ~0.5")
""")

n.code(r"""
fig, ax = plt.subplots(1, 3, figsize=(13, 3.4))

# Первые два члена каждой группы — 55 точек, каждая точка видна.
P = np.array([[s.rscore.to_numpy()[0], s.rscore.to_numpy()[1]] for _, s in r.groupby("replicate_group")])
lim = [-260, 60]
ax[0].plot(lim, lim, color=MUTED, lw=1, ls="--", zorder=1)
ax[0].axvline(3.5, color=CRIT, lw=0.9, ls=":"); ax[0].axhline(3.5, color=CRIT, lw=0.9, ls=":")
disagree = (P[:,0] > 3.5) != (P[:,1] > 3.5)
ax[0].scatter(P[~disagree,0], P[~disagree,1], s=42, color=BLUE, zorder=3,
              edgecolor="white", lw=0.8, label="согласны")
ax[0].scatter(P[disagree,0], P[disagree,1], s=58, color=CRIT, zorder=4,
              edgecolor="white", lw=0.8, label=f"расходятся ({disagree.sum()})")
ax[0].set(xlim=lim, ylim=lim); ax[0].legend(loc="lower right")
tidy(ax[0], "Повтор 1 против повтора 2 (55 пар)", "измерение A", "измерение B")

ax[1].scatter(P[~disagree,0], P[~disagree,1], s=42, color=BLUE, edgecolor="white", lw=0.8)
ax[1].scatter(P[disagree,0], P[disagree,1], s=58, color=CRIT, edgecolor="white", lw=0.8)
ax[1].plot([-25,45],[-25,45], color=MUTED, lw=1, ls="--")
ax[1].axvline(3.5, color=CRIT, lw=0.9, ls=":"); ax[1].axhline(3.5, color=CRIT, lw=0.9, ls=":")
ax[1].set(xlim=(-25,45), ylim=(-25,45))
tidy(ax[1], "То же, крупно: углы = несогласие по порогу", "измерение A", "измерение B")

ax[2].hist(boot, bins=50, color=BLUE)
ax[2].axvline(rho, color=INK, lw=1.8)
ax[2].axvspan(lo, hi, color=BLUE, alpha=0.15)
tidy(ax[2], f"Бутстрап потолка: ДИ [{lo:.2f}, {hi:.2f}] — очень широкий", "spearman", "")
plt.tight_layout(); plt.show()

print(f"{disagree.sum()} из 55 пар расходятся в вердикте «связыватель или нет».")
print("Одиночное значение rscore около 3.5 — НЕРАЗРЕШЁННОЕ измерение, а не слабый связыватель.")
""")

n.md(r"""
### Дикие типы не воспроизводят сами себя

Самая наглядная иллюстрация шума: эталонные сайты, измеренные против своего белка.
""")

n.code(r"""
w = df[df.design_class.str.endswith("_wt")]
display(w.groupby(["design_class","rbp"]).rscore.agg(["count","min","median","max"]).round(2))
print("ms2_wt против MS2: от 5.08 до 36.01 по пяти измерениям одной и той же конструкции.")
print("qb_wt против Qb:   от -3.98 до +2.85 — дикий тип Qb НЕ проходит собственный порог 3.5.")
""")

n.md(r"""
## 6. Геометрия библиотеки

### Длина сайта и `suffix`
""")

n.code(r"""
inter["suffix"] = inter.suffix.fillna("")
fig, ax = plt.subplots(1, 2, figsize=(11, 3.2))
L = inter.site_length.value_counts().sort_index()
ax[0].bar(L.index, L.values, color=BLUE, width=0.72)
for x in (19, 20, 25):
    ax[0].annotate("ДТ", (x, L[x]), textcoords="offset points", xytext=(0, 4),
                   ha="center", fontsize=8, color=CRIT, fontweight="bold")
tidy(ax[0], "Длина сайта: три пика = три диких типа", "нуклеотидов", "строк")

# suffix против длины по модулю 3
ct = pd.crosstab(inter.suffix.replace("", "нет"), inter.site_length % 3)
bottom = np.zeros(len(ct.columns))
for i, (name, row) in enumerate(ct.iterrows()):
    ax[1].bar(ct.columns, row.values, bottom=bottom, width=0.6,
              color=[BLUE, ORANGE, AQUA][i], label=f"suffix «{name}»",
              edgecolor="white", linewidth=2)   # 2px зазор между сегментами
    bottom += row.values
ax[1].set_xticks([0,1,2]); ax[1].legend()
tidy(ax[1], "suffix полностью определён длиной по модулю 3", "site_length mod 3", "строк")
plt.tight_layout(); plt.show()

total = 1 + inter.site_length + inter.suffix.str.len()
print("len(prefix) + site_length + len(suffix), остаток от деления на 3:",
      (total % 3).value_counts().to_dict())
print("\n-> suffix это НЕ батч-ковариата, а ПРОКЛАДКА РАМКИ СЧИТЫВАНИЯ: она держит ORF mCherry")
print("   в рамке. Детерминированная функция site_length % 3, собственной информации не несёт.")
print("   В config.py features.suffix выключен именно поэтому.")
print(f"\nprefix: {inter.prefix.unique().tolist()}   position: {inter.position.unique().tolist()}  — константы")
""")

n.md(r"""
### Скрещенность: 97% строк делят аптамер с другой строкой

Это и есть причина, по которой случайное разбиение по строкам льстит модели.
""")

n.code(r"""
per_apt = inter.groupby("aptamer_id").rbp.nunique()
print("аптамеров, измеренных против 1 / 2 / 3 белков:", per_apt.value_counts().sort_index().to_dict())
share = inter.aptamer_id.duplicated(keep=False).mean()
print(f"доля строк, делящих aptamer_id с другой строкой: {share:.1%}")

fig, ax = plt.subplots(1, 2, figsize=(11, 3.1))
v = per_apt.value_counts().sort_index()
ax[0].bar(v.index, v.values, color=BLUE, width=0.55)
for i, val in v.items():
    ax[0].annotate(f"{val:,}", (i, val), textcoords="offset points", xytext=(0,4),
                   ha="center", fontsize=8.5, color=INK)
ax[0].set_xticks([1,2,3])
tidy(ax[0], "Против скольких белков измерен каждый аптамер", "белков", "аптамеров")

# Матрица заполненности: какие пары белков встречаются вместе
pairs = inter.groupby("aptamer_id").rbp.apply(lambda s: tuple(sorted(set(s))))
pv = pairs.value_counts().head(7)
ax[1].barh([" + ".join(k) for k in pv.index][::-1], pv.values[::-1], color=BLUE, height=0.6)
for i, val in enumerate(pv.values[::-1]):
    ax[1].annotate(f"{val:,}", (val, i), textcoords="offset points", xytext=(4,0),
                   va="center", fontsize=8.5, color=INK)
tidy(ax[1], "Комбинации белков на один аптамер", "аптамеров", "")
plt.tight_layout(); plt.show()
""")

n.md(r"""
## 7. `design_class` — сильнейшая утечка в файле

48 классов. Варианты внутри класса почти идентичны, поэтому случайное разбиение размазывает
класс между обучением и тестом. Удержание целых классов стоит **0.167 Spearman** — больше,
чем любая другая ось.
""")

n.code(r"""
vc = inter.design_class.value_counts()
print(f"классов: {len(vc)}, медианный размер {int(vc.median())}, максимум {vc.max()}")
fam = inter.design_class.str.split("_").str[0]
print("семейства:", fam.value_counts().to_dict())

fig, ax = plt.subplots(1, 2, figsize=(13, 5.2))
top = vc.head(18)[::-1]
cols = [PROT.get({"pp7":"PP7","ms2":"MS2","qb":"Qb"}.get(k.split("_")[0], ""), MUTED) for k in top.index]
ax[0].barh(range(len(top)), top.values, color=cols, height=0.7)
ax[0].set_yticks(range(len(top))); ax[0].set_yticklabels(top.index, fontsize=8)
for i, val in enumerate(top.values):
    ax[0].annotate(f"{val:,}", (val, i), textcoords="offset points", xytext=(4,0),
                   va="center", fontsize=8, color=INK)
tidy(ax[0], "18 крупнейших классов дизайна (цвет = семейство)", "строк", "")

big = vc[vc >= 100].index

# Настоящий механизм утечки — не сдвиг медиан (он всего ~5 единиц), а то, что варианты
# внутри класса почти идентичны. Померим это напрямую: доля совпадающих позиций для
# случайных пар внутри класса против случайных пар между классами.
rng = np.random.default_rng(0)
def ident(a, b):
    L = min(len(a), len(b))
    return sum(x == y for x, y in zip(a[:L], b[:L])) / max(len(a), len(b))

seqs = inter.drop_duplicates("aptamer_id")[["aptamer_id","aptamer_rna","design_class"]]
within, between = [], []
for cls, sub in seqs[seqs.design_class.isin(big)].groupby("design_class"):
    v = sub.aptamer_rna.to_numpy()
    if len(v) < 2: continue
    for _ in range(min(300, len(v) * 3)):
        i, j = rng.choice(len(v), 2, replace=False)
        within.append(ident(v[i], v[j]))
allv = seqs.aptamer_rna.to_numpy()
allc = seqs.design_class.to_numpy()
while len(between) < len(within):
    i, j = rng.integers(0, len(allv), 2)
    if allc[i] != allc[j]:
        between.append(ident(allv[i], allv[j]))

ax[1].hist(between, bins=50, color=MUTED, alpha=0.55, label="пары из РАЗНЫХ классов")
ax[1].hist(within,  bins=50, color=CRIT,  alpha=0.75, label="пары ВНУТРИ класса")
ax[1].legend(loc="upper left")
tidy(ax[1], "Сходство последовательностей: вот где утечка", "доля совпадающих позиций", "пар")
plt.tight_layout(); plt.show()

print(f"медианное сходство внутри класса: {np.median(within):.3f}")
print(f"медианное сходство между классами: {np.median(between):.3f}")
print()
print("Вот это и есть утечка: при случайном разбиении почти-копия обучающей строки")
print("оказывается в тесте. Сдвиг медиан rscore по классам при этом всего ~5 единиц —")
print("опасен не он, а то, что модель может просто узнать соседа по библиотеке.")
print()
print("Удержание целых классов (ось unseen_design) стоит 0.167 Spearman — больше любой другой.")
""")

n.md(r"""
## 8. Вторичная структура — она **приложена**

`structure` и `mfe` лежат в файле. Katz et al. достигли ~0.5, используя извне **только**
предсказанную вторичную структуру. Значит, структурные признаки — это базовая линия, а не
ваш вклад.
""")

n.code(r"""
print("различных dot-bracket:", inter.structure.nunique(), "на", inter.aptamer_rna.nunique(), "последовательностей")
print("последовательностей с >1 структурой:", int((inter.groupby('aptamer_rna').structure.nunique()>1).sum()),
      "— структура детерминирована последовательностью")
print("различных MFE:", inter.mfe.nunique(), "| округлены до 0.1:", bool(np.allclose(inter.mfe, inter.mfe.round(1))))

wt_ss = dict(zip(rbps.wt_binding_site_structure, rbps.name))
top = inter.structure.value_counts().head(10)
fig, ax = plt.subplots(1, 2, figsize=(13, 3.6))
cols = [PROT.get(wt_ss.get(s, ""), MUTED) for s in top.index][::-1]
ax[0].barh(range(len(top)), top.values[::-1], color=cols, height=0.68)
ax[0].set_yticks(range(len(top)))
ax[0].set_yticklabels([s + ("  ← ДТ " + wt_ss[s] if s in wt_ss else "") for s in top.index][::-1],
                      fontfamily="monospace", fontsize=7.5)
tidy(ax[0], "10 самых частых укладок", "строк", "")

ax[1].hist(inter.mfe, bins=60, color=BLUE)
ax[1].axvline(0, color=CRIT, lw=1.4, ls="--")
ax[1].annotate(f"не сворачивается\n{(inter.mfe >= -0.01).sum()} строк",
               xy=(0, ax[1].get_ylim()[1]*0.55), xytext=(-95, 0), textcoords="offset points",
               fontsize=8, color=CRIT)
tidy(ax[1], "MFE: распределение", "MFE (ккал/моль)", "строк")
plt.tight_layout(); plt.show()

m = inter.structure.isin(wt_ss)
print(f"\nстрок, сворачивающихся в одну из трёх диких форм: {m.sum():,} ({m.mean():.1%})")
""")

n.md(r"""
## 9. Анатомия шпильки

Специфичность сидит в геометрии: **нижний стебель — балдж — верхний стебель — петля**.
Позиции, решающие исход, далеко друг от друга в последовательности и рядом в укладке —
поэтому k-мерная модель вынуждена это переоткрывать, а `arny.anatomy` читает прямо.
""")

n.code(r"""
uniq = inter[["aptamer_rna","structure"]].drop_duplicates()
an = pd.DataFrame([anatomy.features(s, ss) for s, ss in uniq.itertuples(index=False)],
                  index=pd.MultiIndex.from_frame(uniq))
print(f"посчитано {an.shape[1]} признаков анатомии на {an.shape[0]:,} уникальных укладках")
key = inter.aptamer_rna + "|" + inter.structure
an_rows = an.set_index(an.index.map(lambda t: f"{t[0]}|{t[1]}")).reindex(key.tolist()).reset_index(drop=True)
D = pd.concat([inter.reset_index(drop=True), an_rows], axis=1)

fig, ax = plt.subplots(1, 3, figsize=(13, 3.2))
for a, col, lab in [(ax[0], "an_upper_stem_bp", "верхний стебель, bp"),
                    (ax[1], "an_loop_len", "длина петли, нт"),
                    (ax[2], "an_bulge_total", "балдж, нт")]:
    v = D[col].value_counts().sort_index()
    v = v[v.index <= 12]
    a.bar(v.index, v.values, color=BLUE, width=0.65)
    for p in ["PP7","MS2","Qb"]:
        wtv = anatomy.WT_ANATOMY[p][{"an_upper_stem_bp":"upper_stem_bp","an_loop_len":"loop_len",
                                     "an_bulge_total":"bulge_total"}[col]]
        a.annotate(p, (wtv, v.get(wtv, 0)), textcoords="offset points",
                   xytext=(0, 6 + 11*["PP7","MS2","Qb"].index(p)), ha="center",
                   fontsize=8, color=PROT[p], fontweight="bold")
    tidy(a, lab, "", "строк")
plt.tight_layout(); plt.show()
print("Подписи — положение дикого типа каждого белка на этой шкале.")
""")

n.code(r"""
# Насколько «похожесть на консенсус белка X» связана с rscore против этого самого X?
fig, ax = plt.subplots(1, 3, figsize=(13, 3.3))
for a, p in zip(ax, ["PP7","MS2","Qb"]):
    s = D[D.rbp == p]
    col = f"an_wtshape_dist_{p}"
    b = s.groupby(pd.cut(s[col], [-.1,0,2,4,6,8,12,100])).rscore.agg(["median","size"])
    b = b[b["size"] >= 30]
    a.bar(range(len(b)), b["median"], color=PROT[p], width=0.62)
    a.set_xticks(range(len(b)))
    a.set_xticklabels([str(i) for i in b.index], rotation=35, ha="right", fontsize=7.5)
    a.axhline(3.5, color=CRIT, lw=1.1, ls="--")
    a.axhline(0, color=MUTED, lw=0.8)
    rho_p = spearmanr(s[col], s.rscore).statistic
    tidy(a, f"{p}:  spearman = {rho_p:+.3f}", "L1-расстояние до дикой анатомии", "медиана rscore")
plt.tight_layout(); plt.show()
print("Осторожно с выводом: связь есть НЕ везде и она не монотонна.")
print("  PP7  spearman -0.15 — есть, и в ожидаемую сторону")
print("  Qb   spearman -0.16 — есть, но медиана отскакивает на дальнем бине")
print("  MS2  spearman +0.01 — СВЯЗИ НЕТ ВООБЩЕ")
print()
print("MS2 читает шпильку строже всех (стебель ровно 2 bp, балдж обязателен), поэтому")
print("грубое L1-расстояние по четырём числам для него слишком тупой инструмент: почти")
print("все варианты от него далеко, и разрешение теряется.")
print()
print("Это согласуется с результатом пайплайна: перенос на MS2 — самый трудный из трёх")
print("(0.327 против 0.386 на PP7), хотя гомология предсказывала бы обратное.")
print("Шкалы y у панелей разные — сравнивать надо форму, а не высоту столбцов.")
""")

n.md(r"""
## 10. Расстояние до дикого типа — ось экстраполяции

«Расстояние от дикого типа» в README означает расстояние до того ДТ, **из которого вариант
был сконструирован**: семейство читается из `design_class`.
""")

n.code(r"""
famcol = {"pp7":"edit_dist_pp7","ms2":"edit_dist_ms2","qb":"edit_dist_qb"}
D["wt_family"] = D.design_class.str.split("_").str[0].str.lower().map(
    {"pp7":"PP7","ms2":"MS2","qb":"Qb"})
D["wt_dist"] = np.nan
for f, c in [("PP7","edit_dist_pp7"),("MS2","edit_dist_ms2"),("Qb","edit_dist_qb")]:
    D.loc[D.wt_family == f, "wt_dist"] = D.loc[D.wt_family == f, c]
D["min_wt_dist"] = D[["edit_dist_pp7","edit_dist_ms2","edit_dist_qb"]].min(axis=1)

print(f"wt_dist: медиана {D.wt_dist.median():.0f}, среднее {D.wt_dist.mean():.2f}, максимум {D.wt_dist.max():.0f}")
print(f"доля строк в пределах 4 мутаций от ЛЮБОГО дикого типа: {(D.min_wt_dist<=4).mean():.1%}")

fig, ax = plt.subplots(1, 2, figsize=(11, 3.2))
v = D.wt_dist.value_counts().sort_index()
ax[0].bar(v.index, v.values, color=BLUE, width=0.7)
ax[0].axvline(7.5, color=CRIT, lw=1.4, ls="--")
ax[0].annotate("порог оболочки\nunseen_wt_shell", xy=(8, v.max()*0.75), xytext=(6, 0),
               textcoords="offset points", fontsize=8, color=CRIT)
tidy(ax[0], "Расстояние до своего дикого типа", "правок", "строк")

b = D.groupby("wt_dist").rscore.agg(["median","size"])
b = b[b["size"] >= 50]
ax[1].plot(b.index, b["median"], color=BLUE, lw=2, marker="o", ms=5)
ax[1].axhline(3.5, color=CRIT, lw=1.1, ls="--"); ax[1].axhline(0, color=MUTED, lw=0.8)
tidy(ax[1], "Медианный rscore падает с удалением от дикого типа", "правок", "медиана rscore")
plt.tight_layout(); plt.show()
print("Внешняя оболочка — это и есть настоящая проверка обобщения: в ней сидит большинство")
print("библиотеки, и именно туда придётся экстраполировать при дизайне новых сайтов.")
""")

n.md(r"""
## 11. Ортогональность: матрица «семейство аптамера × белок»

README прямо говорит, что белки **не взаимно ортогональны**: QCP имеет измеримое сродство
к дикому сайту MS2, а MCP связывает дикий сайт Qβ. Ортогональность — цель дизайна, а не
данность.
""")

n.code(r"""
base = D.groupby("rbp").rscore.apply(lambda s: (s > 3.5).mean())
B = D.dropna(subset=["wt_family"]).pivot_table(
    index="wt_family", columns="rbp", values="rscore",
    aggfunc=lambda s: (s > 3.5).mean()).loc[["PP7","MS2","Qb"],["PP7","MS2","Qb"]]
E = B.div(base, axis=1)      # обогащение относительно собственной базовой ставки белка

fig, ax = plt.subplots(1, 2, figsize=(11, 3.9))
cmap = mpl.colors.LinearSegmentedColormap.from_list("seq", SEQ)

im0 = ax[0].imshow(B.values * 100, cmap=cmap)
im1 = ax[1].imshow(E.values, cmap=cmap)
for a, mat, title, fmt, mid in [
        (ax[0], B.values*100, "Сырая доля связывателей (>3.5), %", "{:.1f}", (B.values*100).mean()),
        (ax[1], E.values, "Обогащение к базовой ставке белка", "{:.2f}x", 1.0)]:
    a.set_xticks(range(3)); a.set_xticklabels(["PP7","MS2","Qb"])
    a.set_yticks(range(3)); a.set_yticklabels(["PP7","MS2","Qb"])
    a.set_xlabel("белок в опыте"); a.set_ylabel("семейство аптамера"); a.grid(False)
    for i in range(3):
        for j in range(3):
            v = mat[i, j]
            a.text(j, i, fmt.format(v), ha="center", va="center", fontsize=10.5,
                   color="white" if v > mid else INK,
                   fontweight="bold" if i == j else "normal")
    a.set_title(title, color=INK, pad=8); a.tick_params(length=0)
plt.tight_layout(); plt.show()

print("базовая доля связывателей по белкам:", {k: f"{v:.1%}" for k, v in base.items()})
print()
print("ЛЕВАЯ матрица обманчива: у неё диагональ НЕ максимум. Для аптамеров семейства PP7")
print(f"белок Qb даёт {B.loc['PP7','Qb']:.1%} связывателей против {B.loc['PP7','PP7']:.1%} у самого PP7.")
print("Причина не в специфичности, а в том, что Qb промискуитетен вообще: он связывает")
print(f"{base['Qb']:.1%} всего, что ему дают, против {base['MS2']:.1%} у MS2.")
print()
print("ПРАВАЯ матрица делит на эту базовую ставку, и тогда диагональ выходит наверх:")
for f in ["PP7","MS2","Qb"]:
    best = E.loc[f].idxmax()
    print(f"  семейство {f:3s}: максимум обогащения у {best}"
          f"  ({E.loc[f, best]:.2f}x){'  <- когнатный' if best == f else '  <- НЕ когнатный!'}")
print()
print("Вывод: перекрёстная реактивность реальна и не симметрична. Ортогональность —")
print("цель дизайна, а не данность, и мерить её надо с поправкой на базовую ставку белка.")
print("Но и правая матрица ещё обманывает: у семейств PP7 и MS2 максимум НЕ на диагонали.")
print("Причина — состав классов дизайна внутри семейства. Разделим по замыслу варианта.")
""")

n.md(r"""
### Разбивка по замыслу варианта

`_pre_*` — мутации в позициях, про которые ранее было показано, что они важны для связывания;
`_NOTpre_*` — в остальных. Это разные эксперименты, и смешивать их в одной матрице нельзя.
""")

n.code(r"""
D["kind"] = np.where(D.design_class.str.contains("_pre_"), "_pre_",
            np.where(D.design_class.str.contains("_NOTpre_"), "_NOTpre_", "прочее"))
fig, ax = plt.subplots(1, 2, figsize=(11, 3.9))
for a, kind in zip(ax, ["_pre_", "_NOTpre_"]):
    s = D[(D.kind == kind) & D.wt_family.notna()]
    Bk = s.pivot_table(index="wt_family", columns="rbp", values="rscore",
                       aggfunc=lambda x: (x > 3.5).mean())
    Ek = Bk.div(base, axis=1).loc[["PP7","MS2","Qb"], ["PP7","MS2","Qb"]]
    a.imshow(Ek.values, cmap=cmap, vmin=0.3, vmax=1.7)
    a.set_xticks(range(3)); a.set_xticklabels(["PP7","MS2","Qb"])
    a.set_yticks(range(3)); a.set_yticklabels(["PP7","MS2","Qb"])
    a.set_xlabel("белок в опыте"); a.set_ylabel("семейство аптамера"); a.grid(False)
    for i in range(3):
        for j in range(3):
            v = Ek.values[i, j]
            a.text(j, i, f"{v:.2f}x", ha="center", va="center", fontsize=10.5,
                   color="white" if v > 1.0 else INK, fontweight="bold" if i == j else "normal")
    diag_ok = sum(Ek.loc[f].idxmax() == f for f in ["PP7","MS2","Qb"])
    a.set_title(f"{kind}  (n={len(s):,})   диагональ максимальна в {diag_ok}/3 строках",
                color=INK, pad=8); a.tick_params(length=0)
plt.tight_layout(); plt.show()

print("В подмножестве _pre_ диагональ максимальна во ВСЕХ трёх строках — когнатная")
print("специфичность видна чисто. В _NOTpre_ матрица почти плоская (0.6-1.0).")
print()
print("Это и есть ответ: объединённая матрица врала не из-за биологии, а из-за того, что")
print("доли _pre_ и _NOTpre_ различаются между семействами. Любая сводка по семейству")
print("аптамера обязана контролировать класс дизайна — иначе она меряет состав библиотеки.")
""")

n.md(r"""
## 12. Что вообще коррелирует с меткой

Ранговые корреляции готовых колонок и признаков анатомии с `rscore`. Это «что можно выжать
даром» — базовая линия, которую обязана побить любая выученная модель.
""")

n.code(r"""
cands = ["mfe","site_length","edit_dist_pp7","edit_dist_ms2","edit_dist_qb","wt_dist","min_wt_dist"]
cands += [c for c in D.columns if c.startswith("an_") and D[c].std() > 0]

# Считаем корреляции ОТДЕЛЬНО по белкам. Общий пул смешивает три разных вопроса:
# an_consensus_MS2 на строках PP7 не значит ничего, а таких строк две трети.
res = {}
for prot in ["PP7","MS2","Qb"]:
    s = D[D.rbp == prot]
    col = {}
    for c in cands:
        v = s[c].astype(float)
        if v.notna().sum() < 500 or v.std() == 0:
            continue
        col[c] = spearmanr(v, s.rscore, nan_policy="omit").statistic
    res[prot] = pd.Series(col)
R = pd.DataFrame(res).dropna()
R["макс_abs"] = R.abs().max(axis=1)
top = R.sort_values("макс_abs", ascending=False).head(16).drop(columns="макс_abs")
top = top.iloc[::-1]

fig, ax = plt.subplots(figsize=(8.5, 6.5))
h = 0.26
for k, prot in enumerate(["PP7","MS2","Qb"]):
    ax.barh(np.arange(len(top)) + (k-1)*h, top[prot], height=h*0.92,
            color=PROT[prot], label=prot)
ax.set_yticks(range(len(top))); ax.set_yticklabels(top.index, fontsize=8.5)
ax.axvline(0, color=INK, lw=0.9)
lim = float(np.abs(top.values).max()) * 1.25
ax.set_xlim(-lim, lim)                      # симметричные пределы -> подписи не упираются в край
ax.legend(loc="lower right", ncol=3)
tidy(ax, "Ранговая корреляция с rscore, отдельно по белкам", "spearman", "")
plt.tight_layout(); plt.show()

print("Легенда + цвет закреплён за белком; знак читается по стороне от нуля.")
print()
best = R.drop(columns="макс_abs", errors="ignore").abs().max().max() if False else R["макс_abs"].max()
print(f"сильнейшая одиночная корреляция: {R['макс_abs'].idxmax()} ({best:.3f})")
print(f"против потолка ~0.79 и ~0.5 у опубликованных моделей.")
print()
print("Обратите внимание на an_consensus_* и an_wtshape_dist_*: они меняют знак и силу")
print("в зависимости от белка — это и есть специфичность, и в общем пуле она бы смазалась.")
for c in [x for x in top.index if "consensus" in x or "wtshape" in x][:4]:
    print(f"  {c:26s} " + "  ".join(f"{p}={R.loc[c,p]:+.3f}" for p in ["PP7","MS2","Qb"]))
""")

n.md(r"""
## 13. Аномалии и качество данных
""")

n.code(r"""
# 1. Единственная строка, ломающая рамку считывания.
odd = inter[(1 + inter.site_length + inter.suffix.str.len()) % 3 != 0]
print("Строк, ломающих рамку считывания:", len(odd))
display(odd[["aptamer_id","variant_id","rbp","site_length","suffix","design_class","rscore"]])
cls = inter[inter.design_class == "ms2_LitGreenleaf"]
print(f"её класс ms2_LitGreenleaf: {len(cls)} строк, rscore медиана {cls.rscore.median():.2f}, "
      f"минимум {cls.rscore.min():.2f}")
print(f"-> это МИНИМУМ собственного класса и нижние {(inter.rscore < odd.rscore.iloc[0]).mean()*100:.3f}% датасета.")
print("   Сдвиг рамки убил бы mCherry ровно так. Похоже на ошибку аннотации, а не на биологию.")

# 2. Контроли.
print("\nКонтрольные строки (design_class == 'Control'):", int((inter.design_class=='Control').sum()))
display(inter[inter.design_class=="Control"][["aptamer_rna","site_length","structure","mfe","rscore"]].head())

# 3. Константы, которые можно смело выкинуть.
const = [c for c in inter.columns if inter[c].nunique(dropna=False) == 1]
print("\nконстантные колонки:", const)
print("ddg в файле отсутствует:", "ddg" not in inter.columns,
      "— организаторы убрали её, она была аффинной функцией метки")
""")

n.md(r"""
## 14. Выводы для моделирования

1. **Spearman, а не Pearson.** Асимметрия −3.59: Pearson на сыром `rscore` определяется
   хвостом, а не сигналом.
2. **Обрезать снизу** (`y_clip = [-20, 50]`). Хвост — смесь реального эффекта и сбоя
   подгонки; без обрезки модель учится предсказывать качество измерения.
3. **Не сравнивать RMSE между белками** — шкалы различаются втрое.
4. **Разбиение решает всё.** 97% строк делят аптамер с другой строкой; `design_class` —
   почти ответ. Честная цифра получается на `unseen_design`, а не на `random`.
5. **Три белка — это не ось, а три поимённых переноса.** Доверительного интервала между
   белками не существует; любой признак белковой стороны — трёхуровневая категория.
6. **Структура не является внешней информацией** — она приложена к файлу, и Katz уже её
   использовал. Вклад должен прийти откуда-то ещё.
7. **Потолок ставить интервалом**, не числом: ρ = 0.79 при 95% ДИ [0.45, 0.86] на 55
   группах. Заявлять «0.787» как факт — необоснованная точность.
8. **Рассмотреть классификацию** вместо регрессии: если 11% повторов расходятся в
   бинарном вердикте, честная постановка — калиброванная вероятность с явной
   «неразрешённой» полосой вокруг порога 3.5.
""")

n.write("/home/ze0n/workspace/arny/notebooks/00-eda.ipynb")
