# pip install pandas plotly pyyaml

import os
import yaml
import pandas as pd
import plotly.express as px

# ===============================
# Parametri di default (usati se non si passa un config)
# ===============================
DEFAULT_CONFIG = {
    "annual_new_pratiche": 46056,
    "state_size_kb": 0.175,
    "pre_vendita_txs": 6,
    "post_vendita_txs_per_year": 24,
    "post_vendita_years": 13,
    "horizon_years": 30,
    "include_pre_in_year0": True,
    "onchain_fraction": 1.0,
    "archive_enabled": True,
    "archive_after_years": 13,
}

# ===============================
# Utility
# ===============================
def kb_to_mb(x): return x / 1024.0
def kb_to_gb(x): return x / (1024.0**2)
def kb_to_tb(x): return x / (1024.0**3)


def load_config(config_path=None):
    """Carica configurazione da file YAML o usa i default."""
    config = DEFAULT_CONFIG.copy()

    if config_path and os.path.exists(config_path):
        with open(config_path, 'r') as f:
            yaml_config = yaml.safe_load(f)
            if yaml_config:
                config.update(yaml_config)
        print(f"Configurazione caricata: {config_path}")
    else:
        print("Usando configurazione di default")

    return config


def main(config_path=None):
    """
    Esegue la proiezione di crescita del database e genera output CSV e HTML.

    Args:
        config_path: Path al file YAML di configurazione (opzionale)
    """
    # Carica configurazione
    cfg = load_config(config_path)

    # Estrai parametri
    annual_new_pratiche = cfg["annual_new_pratiche"]
    state_size_kb = cfg["state_size_kb"]
    pre_vendita_txs = cfg["pre_vendita_txs"]
    post_vendita_txs_per_year = cfg["post_vendita_txs_per_year"]
    post_vendita_years = cfg["post_vendita_years"]
    horizon_years = cfg["horizon_years"]
    include_pre_in_year0 = cfg["include_pre_in_year0"]
    onchain_fraction = cfg["onchain_fraction"]
    archive_enabled = cfg["archive_enabled"]
    archive_after_years = cfg["archive_after_years"]

    # Stampa riepilogo configurazione
    print(f"Pratiche/anno: {annual_new_pratiche:,}")
    print(f"Orizzonte: {horizon_years} anni")
    print(f"Archiviazione: {'attiva' if archive_enabled else 'disattiva'}")
    print()

    effective_state_kb = state_size_kb * onchain_fraction
    years = list(range(1, horizon_years + 1))

    # -------------------------------
    # 1) Produzione dati per anno
    # -------------------------------
    yearly_txs = []
    yearly_kb = []

    for year in years:
        total_txs_this_year = 0
        for cohort_start in range(1, year + 1):
            age = year - cohort_start
            if 0 <= age < post_vendita_years:
                total_txs_this_year += annual_new_pratiche * post_vendita_txs_per_year
                if include_pre_in_year0 and age == 0:
                    total_txs_this_year += annual_new_pratiche * pre_vendita_txs
        yearly_txs.append(total_txs_this_year)
        yearly_kb.append(total_txs_this_year * effective_state_kb)

    # Storico totale prodotto
    total_produced_kb_cum = []
    running = 0
    for kb in yearly_kb:
        running += kb
        total_produced_kb_cum.append(running)

    # -------------------------------
    # 2) Archiviazione a fine vita coorte
    # -------------------------------
    per_cohort_lifetime_txs = (pre_vendita_txs if include_pre_in_year0 else 0) + post_vendita_years * post_vendita_txs_per_year
    per_cohort_lifetime_kb = annual_new_pratiche * per_cohort_lifetime_txs * effective_state_kb

    archived_kb_cum = []
    active_onledger_kb = []
    arch_running = 0
    active_running = 0

    for idx, y in enumerate(years, start=1):
        active_running += yearly_kb[idx-1]

        if archive_enabled and y > archive_after_years:
            arch_running += per_cohort_lifetime_kb
            active_running -= per_cohort_lifetime_kb

        archived_kb_cum.append(arch_running)
        active_onledger_kb.append(active_running)

    # -------------------------------
    # 3) Tabella finale
    # -------------------------------
    df = pd.DataFrame({
        "Year": years,
        "Yearly_Transactions": yearly_txs,
        "Produced_This_Year_MB": [kb_to_mb(x) for x in yearly_kb],
        "Total_Produced_GB": [kb_to_gb(x) for x in total_produced_kb_cum],
        "Total_Produced_TB": [kb_to_tb(x) for x in total_produced_kb_cum],
        "Archived_Cumulative_GB": [kb_to_gb(x) for x in archived_kb_cum],
        "Archived_Cumulative_TB": [kb_to_tb(x) for x in archived_kb_cum],
        "Active_OnLedger_GB": [kb_to_gb(x) for x in active_onledger_kb],
        "Active_OnLedger_TB": [kb_to_tb(x) for x in active_onledger_kb],
    })

    # Nome file basato sulla config
    config_name = "default"
    if config_path:
        config_name = os.path.splitext(os.path.basename(config_path))[0]

    csv_file = f"db_growth_{config_name}.csv"
    html_file = f"db_growth_{config_name}.html"

    df.to_csv(csv_file, index=False)
    print(f"Salvato: {csv_file}")

    # -------------------------------
    # 4) Grafico interattivo (3 curve)
    # -------------------------------
    df_long = pd.melt(
        df,
        id_vars=["Year"],
        value_vars=["Total_Produced_TB", "Active_OnLedger_TB", "Archived_Cumulative_TB"],
        var_name="Series",
        value_name="TiB"
    ).replace({
        "Total_Produced_TB": "Total Produced (TiB)",
        "Active_OnLedger_TB": "Active On-Ledger (TiB)",
        "Archived_Cumulative_TB": "Archived (cum) (TiB)"
    })

    title = f"Vault Growth ({horizon_years} Years) - {config_name}"
    fig = px.line(
        df_long, x="Year", y="TiB", color="Series", markers=True,
        title=title,
        labels={"Year": "Year", "TiB": "Size (TiB)"},
        hover_data={"TiB": ':.3f'}
    )
    fig.update_layout(hovermode="x unified")
    fig.write_html(html_file, include_plotlyjs="cdn", auto_open=False)
    print(f"Creato: {html_file}")

    return df


if __name__ == "__main__":
    import sys
    config_file = sys.argv[1] if len(sys.argv) > 1 else None
    main(config_file)
