# Scripts Volumi Pratiche

Raccolta di script Python per analisi e gestione dati relativi a pratiche CQS (Cessione del Quinto dello Stipendio).

## Moduli

| Modulo | Descrizione |
|--------|-------------|
| **db-growth-plotter** | Proiezione crescita database/vault su 30 anni con archiviazione automatica |
| **merge-xlsx** | Unione fogli "VOLUMI PRATICHE" da file Excel di diverse banche |

## Installazione

```bash
# Clona il repository
git clone https://github.com/BlockchainCC/scripts-volumi-pratiche.git
cd scripts-volumi-pratiche

# Crea e attiva virtual environment
python3 -m venv .venv
source .venv/bin/activate

# Installa dipendenze
pip install pandas plotly pyyaml openpyxl
```

## Utilizzo

### DB Growth Plotter

Simula la crescita di un database per pratiche CQS su un orizzonte temporale configurabile.

```bash
# Esegui con configurazione di default
python3 main.py

# Lista configurazioni disponibili
python3 main.py --list-configs

# Esegui con una configurazione specifica
python3 main.py --config default
python3 main.py --config high-volume
python3 main.py --config no-archive

# Usa un file di configurazione custom
python3 main.py --config /path/to/custom.yaml
```

#### Configurazioni incluse

| Config | Descrizione |
|--------|-------------|
| `default.yaml` | Scenario standard: 46k pratiche/anno, archiviazione attiva |
| `high-volume.yaml` | Scenario alto volume: 100k pratiche/anno |
| `no-archive.yaml` | Worst case: nessuna archiviazione |

#### Parametri configurabili (YAML)

```yaml
annual_new_pratiche: 46056        # Nuove pratiche per anno
state_size_kb: 0.175              # Dimensione media state (KB)
pre_vendita_txs: 6                # Transazioni pre-vendita (burst iniziale)
post_vendita_txs_per_year: 24     # Transazioni post-vendita annue (2/mese)
post_vendita_years: 13            # Durata post-vendita (anni)
horizon_years: 30                 # Orizzonte proiezione (anni)
include_pre_in_year0: true        # Includi burst pre-vendita nell'anno 0
onchain_fraction: 1.0             # Frazione dati on-chain (< 1.0 per riduzione)
archive_enabled: true             # Abilita archiviazione
archive_after_years: 13           # Anni dopo cui archiviare
```

#### Output

- `db_growth_<config>.csv` - Dati tabellari
- `db_growth_<config>.html` - Grafico interattivo (Plotly)

### Merge XLSX

Unisce i fogli "VOLUMI PRATICHE" da più file Excel in un unico file summary.

```bash
python3 main.py --merge-xlsx file1.xlsx file2.xlsx file3.xlsx
```

## Struttura progetto

```
scripts-volumi-pratiche/
├── main.py                 # Orchestratore principale
├── configs/                # Configurazioni YAML
│   ├── default.yaml
│   ├── high-volume.yaml
│   └── no-archive.yaml
├── db-growth-plotter/      # Modulo proiezione crescita
│   └── __init__.py
└── merge-xlsx/             # Modulo merge Excel
    ├── __init__.py
    └── run.sh
```

## Creare una nuova configurazione

1. Copia un file YAML esistente da `configs/`
2. Modifica i parametri secondo le tue esigenze
3. Esegui con `python3 main.py --config nome-config`

## Licenza

Uso interno.
