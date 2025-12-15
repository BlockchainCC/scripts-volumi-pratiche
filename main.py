#!/usr/bin/env python3
"""Orchestratore per i moduli di scripts-volumi-pratiche."""

import sys
import os
import argparse
import importlib.util

# Aggiungi la directory corrente al path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Directory base del progetto
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CONFIGS_DIR = os.path.join(BASE_DIR, "configs")


def load_module(module_path, module_name):
    """Carica un modulo Python da un path con trattini nel nome."""
    spec = importlib.util.spec_from_file_location(module_name, module_path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def get_module_path(module_dir):
    """Restituisce il path completo al __init__.py di un modulo."""
    return os.path.join(BASE_DIR, module_dir, "__init__.py")


def resolve_config_path(config_arg):
    """
    Risolve il path della configurazione.
    Accetta: nome file (cerca in configs/), path relativo, path assoluto.
    """
    if not config_arg:
        return None

    # Se è un path assoluto o relativo esistente, usalo
    if os.path.exists(config_arg):
        return os.path.abspath(config_arg)

    # Prova ad aggiungere .yaml se manca
    if not config_arg.endswith(('.yaml', '.yml')):
        config_arg_yaml = config_arg + '.yaml'
    else:
        config_arg_yaml = config_arg

    # Cerca nella directory configs/
    config_in_dir = os.path.join(CONFIGS_DIR, config_arg_yaml)
    if os.path.exists(config_in_dir):
        return config_in_dir

    # Cerca anche senza estensione aggiunta
    config_in_dir = os.path.join(CONFIGS_DIR, config_arg)
    if os.path.exists(config_in_dir):
        return config_in_dir

    print(f"Configurazione non trovata: {config_arg}")
    print(f"Cercato in: {CONFIGS_DIR}")
    return None


def list_configs():
    """Elenca le configurazioni disponibili."""
    if not os.path.exists(CONFIGS_DIR):
        print("Nessuna directory configs/ trovata")
        return

    configs = [f for f in os.listdir(CONFIGS_DIR) if f.endswith(('.yaml', '.yml'))]
    if configs:
        print("Configurazioni disponibili:")
        for c in sorted(configs):
            print(f"  - {c}")
    else:
        print("Nessuna configurazione trovata in configs/")


def run_db_growth_plotter(config_path=None):
    """Esegue il modulo db-growth-plotter."""
    module_path = get_module_path("db-growth-plotter")

    # Cambia directory per output nella cartella del modulo
    original_dir = os.getcwd()
    os.chdir(os.path.dirname(module_path))

    try:
        print("Esecuzione db-growth-plotter...")
        print("-" * 40)
        db_growth = load_module(module_path, "db_growth_plotter")
        df = db_growth.main(config_path)
        print("-" * 40)
        print(f"Completato. Righe generate: {len(df)}")
        return True
    except Exception as e:
        print(f"Errore: {e}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        os.chdir(original_dir)


def run_merge_xlsx(input_files):
    """Esegue il modulo merge-xlsx."""
    module_path = get_module_path("merge-xlsx")

    # Cambia directory per output nella cartella del modulo
    original_dir = os.getcwd()
    os.chdir(os.path.dirname(module_path))

    try:
        print("Esecuzione merge-xlsx...")
        print("-" * 40)
        merge_xlsx = load_module(module_path, "merge_xlsx")
        output_path = merge_xlsx.main(input_files)
        print("-" * 40)
        if output_path:
            print(f"Completato. File generato: {output_path}")
        return True
    except Exception as e:
        print(f"Errore: {e}")
        return False
    finally:
        os.chdir(original_dir)


def main():
    parser = argparse.ArgumentParser(
        description="Orchestratore scripts-volumi-pratiche",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Esempi:
  python main.py                                # Esegue db-growth con config default
  python main.py --config default               # Esegue con configs/default.yaml
  python main.py --config high-volume           # Esegue con configs/high-volume.yaml
  python main.py --config /path/to/custom.yaml  # Esegue con config custom
  python main.py --list-configs                 # Elenca configurazioni disponibili
  python main.py --merge-xlsx f1.xlsx f2.xlsx   # Unisce file Excel
        """
    )

    parser.add_argument(
        "--config", "-c",
        metavar="CONFIG",
        help="File di configurazione YAML (nome in configs/ o path completo)"
    )

    parser.add_argument(
        "--list-configs", "-l",
        action="store_true",
        help="Elenca le configurazioni disponibili"
    )

    parser.add_argument(
        "--merge-xlsx",
        nargs="+",
        metavar="FILE",
        help="Unisce fogli 'VOLUMI PRATICHE' dai file Excel specificati"
    )

    args = parser.parse_args()

    if args.list_configs:
        list_configs()
        return

    if args.merge_xlsx:
        run_merge_xlsx(args.merge_xlsx)
    else:
        # Risolvi il path della config
        config_path = resolve_config_path(args.config)
        run_db_growth_plotter(config_path)


if __name__ == "__main__":
    main()
