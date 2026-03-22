# -*- coding: utf-8 -*-
"""
Kelimelik Engine — Görselleştirici (Aşama 0)

Kullanım:
    from visualize import grafik_goster

    en_iyi_hamle, tum_skorlar = monte_carlo_en_iyi_hamle(...)
    grafik_goster(tum_skorlar)
"""

import matplotlib
import matplotlib.pyplot as plt
import matplotlib.colors as mcolors
import matplotlib.patheffects as pe
import numpy as np

matplotlib.rcParams["axes.unicode_minus"] = False


# ── Renk paleti ─────────────────────────────────────────────────────────────
_PALETTE = {
    "bizim":  ("#1565C0", "#42A5F5"),   # koyu → açık mavi
    "rakip":  ("#B71C1C", "#EF9A9A"),   # koyu → açık kırmızı
    "fark":   ("#1B5E20", "#A5D6A7"),   # koyu → açık yeşil
}
_EDGE   = "white"
_BG     = "#0D1117"          # koyu arka plan
_PANEL  = "#161B22"          # eksen alanı
_GRID   = "#30363D"
_TEXT   = "#E6EDF3"
_SUBTEXT= "#8B949E"


def _gradient_bar(ax, x_center, height, width, color_dark, color_light, zorder=3):
    """Gradient dolgulu tek çubuk çizer."""
    if abs(height) < 1e-9:
        return

    y0, y1 = (0, height) if height >= 0 else (height, 0)
    n_steps = 256

    # Her rengi RGBA dizisine çevir
    c_dark  = np.array(mcolors.to_rgba(color_dark))
    c_light = np.array(mcolors.to_rgba(color_light))

    # Gradient yönü: tabandan tepeye açılır
    if height >= 0:
        grad = np.linspace(0, 1, n_steps).reshape(n_steps, 1, 1)
        rgba = c_dark + (c_light - c_dark) * grad          # aşağı koyu → yukarı açık
    else:
        grad = np.linspace(1, 0, n_steps).reshape(n_steps, 1, 1)
        rgba = c_dark + (c_light - c_dark) * grad

    img = np.clip(rgba * np.ones((n_steps, 1, 4)), 0, 1)

    im = ax.imshow(
        img,
        aspect="auto",
        extent=[x_center - width / 2, x_center + width / 2, y0, y1],
        origin="lower",
        zorder=zorder,
        interpolation="bilinear",
    )
    # Parlak kenar çizgisi
    rect = plt.Rectangle(
        [x_center - width / 2, y0], width, y1 - y0,
        fill=False, edgecolor=_EDGE, linewidth=0.6, zorder=zorder + 1
    )
    ax.add_patch(rect)
    return im


def _value_label(ax, x_center, height, decimals=0, zorder=6):
    """Çubuk üstüne/altına değer yazar."""
    if abs(height) < 1e-9:
        return
    offset = 4 if height >= 0 else -4
    va     = "bottom" if height >= 0 else "top"
    fmt    = f"{{:.{decimals}f}}"
    ax.annotate(
        fmt.format(height),
        xy=(x_center, height),
        xytext=(0, offset),
        textcoords="offset points",
        ha="center", va=va,
        fontsize=8.5, fontweight="bold", color=_TEXT,
        zorder=zorder,
        path_effects=[pe.withStroke(linewidth=2, foreground=_PANEL)],
    )


_GOLD       = "#FFD700"
_GOLD_GLOW  = "#FFA000"
_SEL_BG     = "#2A2000"   # seçili sütun arka plan rengi


def grafik_goster(tum_skorlar, en_iyi_hamle=None, top_n=None, kaydet=None):
    """
    Monte Carlo sonuçlarından görsel grouped bar chart oluşturur.

    Parameters
    ----------
    tum_skorlar : list[dict]
        monte_carlo_en_iyi_hamle() fonksiyonunun döndürdüğü aday listesi.
        Anahtarlar: kelime, x, y, orient, bizim_puan, rakip_ortalama_puan, fark

    en_iyi_hamle : dict, optional
        Seçilen en iyi hamle dict'i. Verilmezse tum_skorlar[0] seçili sayılır.

    top_n : int, optional
        Gösterilecek aday sayısı. None ise tüm adaylar.

    kaydet : str, optional
        Dosya yoluna kaydeder; None ise ekranda gösterir.
    """
    if not tum_skorlar:
        print("[visualize] Gösterilecek skor verisi yok.")
        return

    adaylar = tum_skorlar[:top_n] if top_n else tum_skorlar

    # Seçili kelimeyi belirle
    if en_iyi_hamle is not None:
        secili_kelime = str(en_iyi_hamle.get("kelime", "")).upper()
    else:
        secili_kelime = str(adaylar[0].get("kelime", "")).upper() if adaylar else ""

    # ── Veri çekimi ─────────────────────────────────────────────────────────
    kelimeler        = []
    x_koordlar       = []
    y_koordlar       = []
    orientasyonlar   = []
    bizim_puanlar    = []
    rakip_ortalamalari = []
    farklar          = []

    for a in adaylar:
        kelimeler.append(str(a.get("kelime", "?")))
        x_koordlar.append(a.get("x", "?"))
        y_koordlar.append(a.get("y", "?"))
        yon_raw = str(a.get("orient", "?")).upper()
        orientasyonlar.append("Yatay" if yon_raw in ("H", "YATAY") else
                               "Dikey" if yon_raw in ("V", "DIKEY") else yon_raw)
        bizim_puanlar.append(float(a.get("bizim_puan", 0)))
        rakip_ortalamalari.append(float(a.get("rakip_ortalama_puan", 0)))
        farklar.append(float(a.get("fark", 0)))

    n       = len(kelimeler)
    xi      = np.arange(n)
    W       = 0.24   # tek çubuk genişliği
    gap     = 0.04   # çubuklar arası boşluk
    offsets = [-W - gap, 0, W + gap]   # 3 grubun merkez kaymaları

    # ── Figür & stil ────────────────────────────────────────────────────────
    fig_w = max(9, n * 2.0)
    fig, ax = plt.subplots(figsize=(fig_w, 6.5))
    fig.patch.set_facecolor(_BG)
    ax.set_facecolor(_PANEL)

    # Izgara
    ax.yaxis.grid(True, color=_GRID, linewidth=0.7, linestyle="--", zorder=0)
    ax.set_axisbelow(True)

    # Sıfır çizgisi
    ax.axhline(0, color="#58A6FF", linewidth=1.0, linestyle="-", alpha=0.6, zorder=2)

    # Seçili index
    secili_idx = next(
        (i for i, k in enumerate(kelimeler) if k.upper() == secili_kelime), 0
    )

    # Sütun grup arka planları (alternatif şerit; seçili sütun altın arka plan)
    ymin_pad = min(0, min(farklar)) * 1.25 - 3
    ymax_pad = max(max(bizim_puanlar), max(rakip_ortalamalari)) * 1.20 + 3
    for i in range(n):
        if i == secili_idx:
            color = _SEL_BG
        else:
            color = "#1C2128" if i % 2 == 0 else "#161B22"
        ax.axvspan(i - 0.5, i + 0.5, facecolor=color, zorder=1)

    # ── Gradient çubuklar ───────────────────────────────────────────────────
    series = [
        (offsets[0], bizim_puanlar,      *_PALETTE["bizim"], "Bizim Puan",        0),
        (offsets[1], rakip_ortalamalari, *_PALETTE["rakip"], "Rakip Ort. Puan",   0),
        (offsets[2], farklar,            *_PALETTE["fark"],  "Net Avantaj (Fark)", 1),
    ]

    legend_patches = []
    for off, vals, c_dark, c_light, label, dec in series:
        for i, v in enumerate(vals):
            _gradient_bar(ax, xi[i] + off, v, W, c_dark, c_light)
            _value_label(ax, xi[i] + off, v, decimals=dec)
            # Seçili grubun barlarına altın çerçeve
            if i == secili_idx and abs(v) > 1e-9:
                y0, y1 = (0, v) if v >= 0 else (v, 0)
                border = plt.Rectangle(
                    [xi[i] + off - W / 2, y0], W, y1 - y0,
                    fill=False, edgecolor=_GOLD, linewidth=2.2,
                    zorder=8, linestyle="-",
                )
                ax.add_patch(border)
        legend_patches.append(
            matplotlib.patches.Patch(
                facecolor=c_light, edgecolor=c_dark, linewidth=1.2, label=label
            )
        )

    # "★ En İyi" etiketi — seçili grubun üstüne
    top_val = max(
        bizim_puanlar[secili_idx],
        rakip_ortalamalari[secili_idx],
        farklar[secili_idx],
    )
    ax.annotate(
        "★ En İyi",
        xy=(xi[secili_idx], top_val),
        xytext=(0, 22),
        textcoords="offset points",
        ha="center", va="bottom",
        fontsize=9.5, fontweight="bold", color=_GOLD,
        zorder=10,
        path_effects=[pe.withStroke(linewidth=2.5, foreground=_SEL_BG)],
    )

    # ── X ekseni: 3 satır etiket ────────────────────────────────────────────
    x_labels = [
        f"{kel}\n({xk}, {yk})\n{yon}"
        for kel, xk, yk, yon in zip(kelimeler, x_koordlar, y_koordlar, orientasyonlar)
    ]
    ax.set_xticks(xi)
    ax.set_xticklabels(
        x_labels,
        fontsize=9.5,
        color=_TEXT,
        linespacing=1.6,
        multialignment="center",
    )
    # Koordinat ve yön satırlarını daha soluk renkte göster
    for tick in ax.get_xticklabels():
        tick.set_color(_TEXT)

    # ── Y ekseni & kenarlıklar ───────────────────────────────────────────────
    ax.set_xlim(-0.6, n - 0.4)
    ax.set_ylim(ymin_pad, ymax_pad)
    ax.set_ylabel("Puan", fontsize=11, color=_TEXT, labelpad=8)
    ax.set_xlabel("Aday Kelimeler", fontsize=11, color=_SUBTEXT, labelpad=14)
    ax.tick_params(colors=_TEXT, which="both")
    for spine in ax.spines.values():
        spine.set_edgecolor(_GRID)

    # ── Başlık ──────────────────────────────────────────────────────────────
    ax.set_title(
        "Kelimelik  ·  Monte Carlo Hamle Analizi",
        fontsize=14, fontweight="bold", color=_TEXT,
        pad=16,
        path_effects=[pe.withStroke(linewidth=3, foreground=_BG)],
    )

    # ── Legend (grafik altında, tek satır) ──────────────────────────────────
    fig.legend(
        handles=legend_patches,
        fontsize=9.5,
        facecolor="#1C2128",
        edgecolor=_GRID,
        labelcolor=_TEXT,
        framealpha=0.9,
        loc="lower center",
        ncols=3,
        bbox_to_anchor=(0.5, 0.0),
    )

    plt.tight_layout(pad=1.6)
    fig.subplots_adjust(bottom=0.22)

    if kaydet:
        plt.savefig(kaydet, dpi=150, facecolor=_BG)
        print(f"[visualize] Grafik kaydedildi: {kaydet}")
    else:
        plt.show()

    plt.close(fig)
