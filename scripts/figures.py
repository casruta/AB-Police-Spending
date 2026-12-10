"""Build the three README figures, white-background print copies and their plotted data."""

import numpy as np
import pandas as pd
import matplotlib

matplotlib.use("Agg")
from matplotlib import pyplot as plt

from analyse import BASE, OUT, ROOT, prep

FIG = ROOT / "figures"
STYLE = ROOT / "docs/styles/github-dark.mplstyle"
DARK = dict(background="#0D1117", text="#E6EDF3", muted="#8B949E", grid="#30363D",
            colors=("#58A6FF", "#E3B341", "#56D4DD"))
LIGHT = dict(background="#FFFFFF", text="#172332", muted="#4C5B68", grid="#DCE2E6",
             colors=("#075A9F", "#8A5400", "#00716F"))
# Type roles match the 640-pixel design canvas in the harness.
TITLE, SUBTITLE, LABEL, NOTE = 18.72, 11.52, 10.8, 9.36
MUNICIPAL_SOURCE = "Sources  ·  EPS financial records and Statistics Canada crime and price data"


def header(fig, title, subtitle, theme):
    # Use the same physical margins and type hierarchy for every chart.
    hf = fig.get_figheight() * 100
    fig.text(.035, 1-18/hf, title, size=TITLE, weight="bold", va="top", color=theme["text"])
    fig.text(.035, 1-56/hf, subtitle, size=SUBTITLE, va="top", color=theme["muted"])


def footer(fig, text, theme):
    fig.text(.035, 14/(fig.get_figheight()*100), text, size=NOTE, va="bottom", color=theme["muted"])


def axis(ax, theme):
    ax.set_facecolor(theme["background"])
    ax.tick_params(colors=theme["muted"], labelsize=LABEL, length=3)
    ax.grid(axis="y", color=theme["grid"])
    for spine in ax.spines.values():
        spine.set_edgecolor(theme["grid"])


def save(fig, out, filename, theme):
    fig.savefig(out / filename, dpi=200, facecolor=theme["background"],
                edgecolor=theme["background"], transparent=False)
    plt.close(fig)


def signed(value, decimals):
    return f"{value:+.{decimals}f}".replace("-", "−")


def trends(tr, theme):
    fig, ax = plt.subplots(figsize=(6.4, 4.2))
    fig.subplots_adjust(left=.125, right=.68, bottom=.22, top=.76)
    header(fig, "Spending and crime in Edmonton",
           "Recorded crime rates and inflation-adjusted spending, 2010–2025.", theme)
    axis(ax, theme)
    series = [
        ("violent_rate", "Violent crime rate", "-", "o"),
        ("real_pc", "Spending per resident", "--", "s"),
        ("nonviolent_rate", "Nonviolent crime rate", "-.", "^"),
    ]
    ax.axhline(100, color=theme["muted"], lw=.85, zorder=1)
    for j, (variable, label, style, marker) in enumerate(series):
        ax.plot(tr.index, tr[variable], color=theme["colors"][j], ls=style, marker=marker, zorder=2)
        end = tr[variable].iloc[-1]
        # Direct labels and distinct line/marker styles also work in grayscale.
        ax.annotate(f"{label}\n{end:.1f}", (tr.index[-1], end), xytext=(10, 0),
                    textcoords="offset points", va="center", color=theme["text"],
                    size=LABEL, linespacing=1.12, annotation_clip=False)
    ax.set(xlim=(2009.7, 2025.3), xticks=[2010, 2015, 2019, 2025],
           ylim=(58, 119), yticks=[60, 70, 80, 90, 100, 110],
           xlabel="Calendar year", ylabel="Index (2019 = 100)")
    footer(fig, MUNICIPAL_SOURCE, theme)
    return fig


def composition(bar, theme):
    fig, ax = plt.subplots(figsize=(6.4, 4.9))
    fig.subplots_adjust(left=.32, right=.965, bottom=.19, top=.815)
    header(fig, "Changes within violent crime", "Edmonton police-reported offences, 2019 to 2025.", theme)
    axis(ax, theme)
    ax.grid(False)
    ax.grid(axis="x", color=theme["grid"])
    ax.axvline(0, color=theme["muted"], lw=1.0)
    for i, row in enumerate(bar.itertuples()):
        positive = row.change >= 0
        ax.barh(i, row.change, color=theme["colors"][0 if positive else 1], height=.55)
        ax.annotate(signed(row.change, 1), (row.change, i),
                    xytext=(4 if positive else -4, 0), textcoords="offset points",
                    va="center", ha="left" if positive else "right", color=theme["text"], size=LABEL)
    ax.set_yticks(range(len(bar)), bar.group)
    ax.tick_params(axis="y", length=0, pad=5)
    ax.set(xlabel="Change in incidents per 100,000 residents",
           xlim=(-48, 85), xticks=[-40, -20, 0, 20, 40, 60, 80])
    footer(fig, "Source  ·  Statistics Canada, Uniform Crime Reporting Survey", theme)
    return fig


def timing(dots, theme):
    fig, axes = plt.subplots(1, 2, figsize=(6.4, 4.4), sharex=True, sharey=True)
    fig.subplots_adjust(left=.13, right=.965, bottom=.22, top=.67, wspace=.13)
    header(fig, "Spending growth and violent crime",
           "Edmonton, 2010–2025. Both axes use 100 × log change (≈ % growth).", theme)
    panels = [
        ("Same year", "same_year_violent_log_change_100", "o"),
        ("Following year", "next_year_violent_log_change_100", "D"),
    ]
    for ax, (label, variable, marker) in zip(axes, panels):
        axis(ax, theme)
        pairs = dots.dropna(subset=[variable])
        x, y = pairs.spending_log_change_100, pairs[variable]
        for ref in (ax.axhline, ax.axvline):
            ref(0, c=theme["muted"], lw=.8, zorder=1)
        # Both panels measure violent crime. Panel position and shape identify timing.
        ax.scatter(x, y, color=theme["colors"][0], marker=marker, s=30, zorder=3)
        ends = np.array([x.min(), x.max()])
        ax.plot(ends, np.polyval(np.polyfit(x, y, 1), ends), color=theme["colors"][0], ls="--")
        ax.text(.5, 1.19, label, transform=ax.transAxes, ha="center", va="center",
                size=SUBTITLE, weight="bold", color=theme["text"])
        ax.text(.5, 1.066, f"r = {signed(np.corrcoef(x, y)[0, 1], 2)}  ·  {len(pairs)} pairs",
                transform=ax.transAxes, ha="center", va="center", size=LABEL, color=theme["text"])
        pt = pairs[pairs.end_year_spending == 2022].iloc[0]
        ax.annotate("2022", (pt.spending_log_change_100, pt[variable]), xytext=(7, 4),
                    textcoords="offset points", color=theme["text"], size=LABEL)
        ax.set(xlim=(-11, 7), ylim=(-8, 18), xticks=[-10, -5, 0, 5], yticks=[-5, 0, 5, 10, 15])
    axes[0].set_ylabel("Growth in violent crime rate")
    fig.text(.54, .115, "Growth in real spending per resident",
             ha="center", size=SUBTITLE, color=theme["text"])
    footer(fig, MUNICIPAL_SOURCE, theme)
    return fig


def render():
    # Keep these unrounded rows as the common inputs for both themes and CSV exports.
    panel = pd.read_csv(ROOT / "data/clean/matched_annual_panel.csv")
    edmonton = panel[panel.series == BASE].sort_values("year")
    annual = edmonton.set_index("year")
    rates = pd.read_csv(ROOT / "data/clean/crime_selected_offences.csv")
    rates = rates[(rates.city == "Edmonton") & rates.year.isin([2019, 2025])].pivot(
        index="ucr_code", columns="year", values="rate_per_100k")
    keys = [("Assault, level 1", 1430), ("Assault, level 2", 1420), ("Robbery", 160),
            ("Assault, level 3", 1410), ("Uttering threats", 1627),
            ("Sexual assault, level 1", 1330), ("Homicide", 110)]
    items = [(s, float(rates.loc[k, 2019]), float(rates.loc[k, 2025])) for s, k in keys]
    remainder = (float(annual.loc[2019, "violent_rate"]) - sum(x[1] for x in items),
                 float(annual.loc[2025, "violent_rate"]) - sum(x[2] for x in items))
    items.append(("All remaining categories", *remainder))
    bar = pd.DataFrame(items, columns=["group", "rate_2019", "rate_2025"]).assign(
        change=lambda x: x.rate_2025-x.rate_2019).sort_values("change")
    assert np.isclose(sum(bar.change), annual.loc[2025, "violent_rate"] - annual.loc[2019, "violent_rate"])
    tr = annual[["real_pc", "violent_rate", "nonviolent_rate"]]
    tr = 100*tr/tr.loc[2019]
    z = prep(edmonton, "violent")
    dots = pd.DataFrame({"end_year_spending": z.index, "spending_log_change_100": 100*z.dx,
                         "same_year_violent_log_change_100": 100*z.dy,
                         "next_year_violent_log_change_100": 100*z.dy.shift(-1)}).dropna(
                             subset=["spending_log_change_100"])
    tr.to_csv(OUT / "fig1_trends.csv", float_format="%.8f")
    bar.to_csv(OUT / "fig2_violence_mix.csv", index=False, float_format="%.8f")
    dots.to_csv(OUT / "fig3_pairs.csv", index=False, float_format="%.8f")
    for out, theme in ((FIG, DARK), (FIG / "print", LIGHT)):
        out.mkdir(parents=True, exist_ok=True)
        with plt.style.context(STYLE), plt.rc_context({
            "figure.constrained_layout.use": False,
            "text.color": theme["text"], "axes.labelcolor": theme["text"],
        }):
            save(trends(tr, theme), out, "01-edmonton-trends.png", theme)
            save(composition(bar, theme), out, "02-violence-mix.png", theme)
            save(timing(dots, theme), out, "03-violence-timing.png", theme)


if __name__ == "__main__":
    render()
