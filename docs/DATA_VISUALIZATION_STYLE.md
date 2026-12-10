# Data visualization style guide

Use this style for every final figure published in a harness project’s GitHub README, its supporting material, or a dark-themed site. Apply it across plotting tools. The chart type, scales, and marks should fit the research question and the data. The font, palette, layout, and export settings stay consistent across the report.

## GitHub Dark palette

Use an opaque `#0D1117` background for both the canvas and plot area. These are fixed chart colours aligned with GitHub Dark, with a shared palette for data series. Static exports use the same colours in any GitHub viewing theme. [GitHub Primer theme reference](https://primer.style/product/getting-started/react/theme-reference/)

| Role | Colour | Use |
| --- | --- | --- |
| Canvas and plot area | `#0D1117` | Figure, axes, and legend background |
| Primary text | `#E6EDF3` | Titles, axis labels, data labels, legend text |
| Secondary text | `#8B949E` | Ticks, subtitles, source notes |
| Grid and frame | `#30363D` | Thin guides and borders |
| Essential reference | `#8B949E` | Zero lines, index baselines, comparators |
| Series 1 | `#58A6FF` | Default data series |
| Series 2 | `#E3B341` | Second series |
| Series 3 | `#56D4DD` | Third series |
| Series 4 | `#BC8CFF` | Fourth series |
| Series 5 | `#FF7B72` | Fifth series |

- Assign each recurring measure the same colour and visual encoding throughout a report. Start a new comparison in palette order. Use blue and gold for a signed comparison when direction matters, with the zero line and signed labels making the direction explicit.
- Distinguish lines through stroke styles or markers. Start with solid and dashed, then use dash-dot or dotted as needed. Pair colours on bars or points with labels, hatch patterns, or shapes. Separate adjacent fills with a contrasting boundary where the separation conveys information.
- Use primary-colour text for labels even when the marks use different colours. Measure at least **4.5:1** for text and **3:1** for essential marks against adjacent colours in the rendered figure, including any opacity. Keep the muted grid colour for nonessential guides and use the essential reference colour for a meaningful baseline. [W3C guidance on text contrast](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html) · [W3C guidance on graphical contrast](https://www.w3.org/WAI/WCAG22/Understanding/non-text-contrast.html)

## Typography

Use **DejaVu Sans** throughout each figure, in regular and bold weights. Verify that the renderer resolves the named font. Load the same font in another renderer before exporting. The sizes below use a 640-pixel design canvas. The Matplotlib values assume a 100 DPI design figure.

| Text role | Design size | Matplotlib | Weight and colour |
| --- | ---: | ---: | --- |
| Title | 26 px | 18.72 pt | Bold, primary |
| Subtitle | 16 px | 11.52 pt | Regular, secondary |
| Axis titles | 16 px | 11.52 pt | Regular, primary |
| Tick labels | 15 px | 10.8 pt | Regular, secondary |
| Legend and data labels | 15 px | 10.8 pt | Regular, primary |
| Figure notes | 13 px | 9.36 pt | Regular, secondary |

Left-align the title and any subtitle. Use sentence case. Wrap long titles or move supporting details to a subtitle or caption. Put the measure and unit on the relevant axis and show the period, geography, comparison year, or index reference wherever needed to read the chart. Use consistent number formatting within each measure. Round labels from the underlying values.

## Layout and chart marks

- Design at **640 × 420 px** for a single panel, with about 20 px of outer padding. Add height for long category names, additional rows, or panels. Keep chart alignment, label hierarchy, and padding consistent across the report.
- Use 2 px data lines at the design size, approximated by 1.6 pt in the preset. Use thin gridlines on the quantitative axis, horizontal guides for a vertical scale and vertical guides for a horizontal scale. Keep top and right borders hidden by default. Place a necessary legend consistently above the plot or label the data directly with space for the labels.
- Start bar lengths at zero and include zero in signed-change charts. Share axis ranges across panels intended for direct comparison. State when panels need separate ranges. Leave gaps where observations are missing. Distinguish observed values and forecasts with a stroke or marker change and a label. Identify uncertainty bands or intervals in the caption.
- Increase height, use fewer columns, or split dense panels to preserve readable labels at smaller widths. Keep source citations and detailed interpretation in the README caption, with a short source line on the figure when it needs to stand alone.

## Export and publication

Export the standard GitHub figure as an opaque **2× PNG**, 1280 × 840 px at the default size. For taller figures, retain the 1280 px export width. Use the shared canvas colour, give the figure meaningful alt text, and link its exact plotted data and source beside it in the README. Keep the plot and data generated from the same inputs.

Inspect the image inside the README at normal width and at roughly **375 px**. Check that the meaning is clear from the labels or captions and the marks still differ without colour. Review titles, units, axis ranges, label clipping, and the linked data. Provide the exact values in a linked accessible table or CSV and link the full-size figure when detail requires it.

## Matplotlib preset

Use the [GitHub Dark preset](styles/github-dark.mplstyle) after any library theme setup. In an adopting repository, run the following from the repository root after copying the bundle to `docs/`. The preset sets the canvas, default sizes, palette, typography, and 2× export. The plotting code chooses series encodings and scales. Set the subtitle, data annotations, and figure notes to the sizes and colours in the typography table.

```python
from pathlib import Path

import matplotlib.pyplot as plt

style = Path("docs/styles/github-dark.mplstyle")
with plt.style.context(style):
    fig, ax = plt.subplots()
    ax.plot(years, values, linestyle="-", marker="o")
    ax.set_title(title, wrap=True)
    ax.set(xlabel="Year", ylabel=unit)
    fig.savefig(output_path)
    plt.close(fig)
```

For other renderers, use the same palette, role sizes, and typeface in their equivalent theme settings. Compare the exported chart with this guide before publishing.
