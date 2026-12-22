"""Buat grafik jaringan 10 aturan teratas non-dx_250 (dpi 200) tanpa mengubah tabel lama."""

from pathlib import Path
import textwrap
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

BASE_DIR = Path(__file__).resolve().parent.parent
RULES_PATH = BASE_DIR / "outputs" / "tables" / "03_aturan_lift_gt_1_2.csv"
OUT_FIG = BASE_DIR / "outputs" / "figures" / "03_jaringan_top10_non_dx250.png"

# Kamus label (sama dengan 03_arm.ipynb; kode di luar kamus tetap bertanda '(perlu verifikasi)')
ICD_KAMUS = {
    "250": "diabetes mellitus",
    "428": "gagal jantung",
    "401": "hipertensi esensial",
    "414": "penyakit jantung iskemik kronis lainnya",
    "276": "gangguan cairan, elektrolit, dan asam-basa",
    "427": "aritmia jantung",
    "599": "gangguan saluran kemih lainnya",
    "496": "obstruksi saluran napas kronis (PPOK)",
    "403": "penyakit ginjal kronis hipertensi",
    "486": "pneumonia",
    "786": "gejala sistem pernapasan dan dada",
    "780": "gejala umum",
    "491": "bronkitis kronis",
    "410": "infark miokard akut",
    "682": "selulitis dan abses lainnya",
}
ICD_TAMBAHAN = {
    "411": "bentuk akut/subakut lain penyakit jantung iskemik",
    "413": "angina pektoris",
    "425": "kardiomiopati",
    "584": "gagal ginjal akut",
    "715": "osteoartrosis dan gangguan terkait",
}


def format_node_label(item: str) -> str:
    if item.startswith("med_"):
        nama = item[4:]
        return f"{item}\n(obat {nama})"
    kode = item[3:]
    if kode in ICD_KAMUS:
        desc = ICD_KAMUS[kode]
    elif kode in ICD_TAMBAHAN:
        desc = f"{ICD_TAMBAHAN[kode]} (perlu verifikasi)"
    else:
        desc = "(nama belum tersedia - perlu verifikasi)"
    wrapped = textwrap.fill(desc, width=26)
    return f"{item}\n{wrapped}"


def main():
    df = pd.read_csv(RULES_PATH)
    top10 = df[~df["melibatkan_dx_250"]].head(10).reset_index(drop=True)

    # Susun node antecedent, rule, consequent secara terstruktur (3 kolom) agar label kode+nama terbaca jelas
    ant_order = [
        "dx_411",
        "dx_413",
        "dx_410",
        "med_insulin",
        "med_glyburide",
        "med_rosiglitazone",
        "dx_715",
        "dx_425",
        "dx_584",
    ]
    con_order = ["dx_414", "med_metformin", "dx_428", "dx_276"]

    # Verifikasi semua item di top10 tercakup
    all_ants = {x.strip() for s in top10["antecedent_item"] for x in s.split("+")}
    all_cons = {x.strip() for s in top10["consequent_item"] for x in s.split("+")}
    assert all_ants == set(ant_order), f"Antecedent mismatch: {all_ants}"
    assert all_cons == set(con_order), f"Consequent mismatch: {all_cons}"

    y_ants = {n: 9.0 - i * 1.05 for i, n in enumerate(ant_order)}
    y_cons = {"dx_414": 8.0, "med_metformin": 4.2, "dx_428": 1.6, "dx_276": 0.4}
    y_rules = [9.0 - i * 0.96 for i in range(len(top10))]

    x_ant, x_rule, x_con = 0.0, 4.2, 8.0

    fig, ax = plt.subplots(figsize=(15, 10))
    ax.set_xlim(-2.2, 10.5)
    ax.set_ylim(-0.4, 9.9)
    ax.axis("off")

    # Gambar panah dari antecedent -> node aturan -> consequent
    for idx, row in top10.iterrows():
        yr = y_rules[idx]
        ants = [x.strip() for x in row["antecedent_item"].split("+")]
        cons = [x.strip() for x in row["consequent_item"].split("+")]
        for a in ants:
            ax.annotate(
                "",
                xy=(x_rule - 0.55, yr),
                xytext=(x_ant + 1.55, y_ants[a]),
                arrowprops=dict(arrowstyle="-|>", color="#6c757d", lw=1.2, alpha=0.75, shrinkA=2, shrinkB=2),
                zorder=1,
            )
        for c in cons:
            ax.annotate(
                "",
                xy=(x_con - 1.55, y_cons[c]),
                xytext=(x_rule + 0.55, yr),
                arrowprops=dict(arrowstyle="-|>", color="#2b5876", lw=1.5, alpha=0.85, shrinkA=2, shrinkB=2),
                zorder=1,
            )

    # Gambar kotak node antecedent & consequent
    def draw_item_box(x, y, item):
        is_med = item.startswith("med_")
        fc = "#ffe8a1" if is_med else "#cdebf9"
        ec = "#e09f00" if is_med else "#219ebc"
        ax.text(
            x, y, format_node_label(item),
            ha="center", va="center", fontsize=8.2, fontweight="medium",
            bbox=dict(boxstyle="round,pad=0.38", facecolor=fc, edgecolor=ec, linewidth=1.3),
            zorder=3,
        )

    for a in ant_order:
        draw_item_box(x_ant, y_ants[a], a)
    for c in con_order:
        draw_item_box(x_con, y_cons[c], c)

    # Gambar node aturan (R1..R10 dengan lift & confidence)
    for idx, row in top10.iterrows():
        yr = y_rules[idx]
        lbl = f"R{idx+1}\nlift {row['lift']:.2f} | conf {row['confidence']*100:.0f}%"
        ax.text(
            x_rule, yr, lbl,
            ha="center", va="center", fontsize=7.6, fontweight="bold", color="#212529",
            bbox=dict(boxstyle="square,pad=0.32", facecolor="#e9ecef", edgecolor="#495057", linewidth=1.0),
            zorder=4,
        )

    # Header kolom & judul
    ax.text(x_ant, 9.65, "Antecedent (Sisi Kiri)", ha="center", va="center", fontsize=10.5, fontweight="bold", color="#343a40")
    ax.text(x_rule, 9.65, "Aturan (Lift & Conf)", ha="center", va="center", fontsize=10.5, fontweight="bold", color="#343a40")
    ax.text(x_con, 9.65, "Consequent (Sisi Kanan)", ha="center", va="center", fontsize=10.5, fontweight="bold", color="#343a40")

    p_dx = mpatches.Patch(facecolor="#cdebf9", edgecolor="#219ebc", label="Diagnosis (dx_)")
    p_med = mpatches.Patch(facecolor="#ffe8a1", edgecolor="#e09f00", label="Obat (med_)")
    p_rule = mpatches.Patch(facecolor="#e9ecef", edgecolor="#495057", label="Aturan R1–R10")
    ax.legend(handles=[p_dx, p_med, p_rule], loc="lower center", ncol=3, frameon=True, fontsize=9)

    ax.set_title(
        "Jaringan 10 Aturan Teratas Menurut Lift Tanpa Melibatkan dx_250\n"
        "(minSupport 1%, minConfidence 30%, lift > 1,2 — label node: kode + nama)",
        fontsize=12.5, fontweight="bold", pad=12,
    )
    fig.tight_layout()
    OUT_FIG.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT_FIG, dpi=200)
    plt.close(fig)
    print("Saved:", OUT_FIG)


if __name__ == "__main__":
    main()
