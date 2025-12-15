"""Modulo per unire fogli 'VOLUMI PRATICHE' da file Excel multipli."""

import sys
import os
from openpyxl import load_workbook, Workbook
from datetime import datetime


def merge_xlsx_files(input_files, output_dir=None):
    """
    Unisce i fogli 'VOLUMI PRATICHE' da più file Excel in un unico file.

    Args:
        input_files: Lista di path ai file Excel da unire
        output_dir: Directory di output (default: directory corrente)

    Returns:
        str: Path del file generato
    """
    wb_out = Workbook()
    # Rimuovi il foglio di default
    default_sheet = wb_out.active
    wb_out.remove(default_sheet)

    sheets_added = 0
    for file_path in input_files:
        if not os.path.exists(file_path):
            print(f"File non trovato: {file_path}")
            continue

        file_name = os.path.basename(file_path)
        sheet_name = file_name.split('_')[0]

        wb_in = load_workbook(file_path)
        if "VOLUMI PRATICHE" not in wb_in.sheetnames:
            print(f"Foglio 'VOLUMI PRATICHE' non trovato in {file_path}, salto il file.")
            continue

        ws_in = wb_in["VOLUMI PRATICHE"]
        ws_out = wb_out.create_sheet(title=sheet_name)

        for row in ws_in.iter_rows():
            ws_out.append([cell.value for cell in row])

        # Copia larghezza colonne (opzionale)
        for idx, col in enumerate(ws_in.columns, 1):
            col_letter = chr(64 + idx)
            if col_letter in ws_in.column_dimensions:
                ws_out.column_dimensions[col_letter].width = ws_in.column_dimensions[col_letter].width

        sheets_added += 1
        print(f"Aggiunto foglio: {sheet_name}")

    # Crea nome file output
    timestamp = datetime.now().strftime("%Y_%m_%d_%H_%M_%S")
    output_file = f"summary_{timestamp}.xlsx"

    if output_dir:
        output_path = os.path.join(output_dir, output_file)
    else:
        output_path = os.path.join(os.getcwd(), output_file)

    wb_out.save(output_path)
    print(f"File '{output_file}' generato con {sheets_added} fogli.")

    return output_path


def main(input_files=None):
    """
    Entry point del modulo.

    Args:
        input_files: Lista di file da processare. Se None, usa sys.argv.
    """
    if input_files is None:
        if len(sys.argv) < 2:
            print("Uso: python -m merge-xlsx input1.xlsx input2.xlsx ...")
            print("     oppure da main.py con lista di file")
            return None
        input_files = sys.argv[1:]

    return merge_xlsx_files(input_files)


if __name__ == "__main__":
    main()
