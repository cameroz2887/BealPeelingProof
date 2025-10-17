#!/usr/bin/env python3
"""
generate_certificates.py
========================

This script reads the S1 and S2 microbox tables (CSV format) produced by
``microbox_builder.py`` and emits a unified set of contradiction certificates.
Each certificate records the key identifying fields for the row, the
``killer`` rule that eliminated that residue box, and a minimal witness
payload containing the modular residues and parities necessary to
re‑verify that kill independently of the solver.  The certificates are
written to two files under ``proof_bundle/certificates``:

* ``microboxes.csv`` – a comma‑separated file with one certificate per
  line.  The ``witness`` column stores a JSON representation of the
  payload.
* ``microboxes.jsonl`` – a JSONL file containing one JSON object per
  certificate.

Usage::

    python3 generate_certificates.py \
        --s1_table path/to/Table_S1_mod120.csv \
        --s2_table path/to/Table_S2_mod120.csv \
        --out_csv path/to/certificates/microboxes.csv \
        --out_jsonl path/to/certificates/microboxes.jsonl

If the output directory does not exist it will be created.
"""
import argparse
import json
import os
import pandas as pd


def compute_witness_s1(row):
    """Compute a witness payload for an S1 row.

    The witness includes residues of A and C modulo 3, 5, 7, and 8, and
    the parity of k.  These quantities are sufficient for an independent
    verifier to check the rule that killed this box.
    """
    A = int(row["A_mod120"])
    C = int(row["C_mod120"])
    k_parity = row["k_parity"]
    witness = {
        "A_mod3": A % 3,
        "C_mod3": C % 3,
        "A_mod5": A % 5,
        "C_mod5": C % 5,
        "A_mod7": A % 7,
        "C_mod7": C % 7,
        "A_mod8": A % 8,
        "C_mod8": C % 8,
        "k_parity": k_parity,
    }
    return witness


def compute_witness_s2(row):
    """Compute a witness payload for an S2 row.

    The witness includes residues of B and C modulo 3, 5, 7, and 8, and
    the parities of y and m.  These quantities are sufficient for an
    independent verifier to check the rule that killed this box.
    """
    B = int(row["B_mod120"])
    C = int(row["C_mod120"])
    y_parity = row["y_parity"]
    m_parity = row["m_parity"]
    witness = {
        "B_mod3": B % 3,
        "C_mod3": C % 3,
        "B_mod5": B % 5,
        "C_mod5": C % 5,
        "B_mod7": B % 7,
        "C_mod7": C % 7,
        "B_mod8": B % 8,
        "C_mod8": C % 8,
        "y_parity": y_parity,
        "m_parity": m_parity,
    }
    # Include primes used by synchrony solver if available
    primes_str = row.get("primes_used", "")
    if isinstance(primes_str, float):
        # NaN or missing
        primes_str = ''
    if primes_str:
        witness["primes_used"] = [int(p) for p in primes_str.split(',') if p]
    return witness


def generate_certificates(s1_table: str, s2_table: str, s3_table: str, out_csv: str, out_jsonl: str) -> None:
    """Generate certificates for S1, S2 and S3 tables.

    Parameters
    ----------
    s1_table, s2_table, s3_table : str
        Paths to the S1, S2 and S3 CSV tables.
    out_csv, out_jsonl : str
        Output file paths for the CSV and JSONL certificates.
    """
    # Read tables
    df_s1 = pd.read_csv(s1_table)
    df_s2 = pd.read_csv(s2_table)
    # S3 table may be empty
    df_s3 = pd.read_csv(s3_table) if os.path.exists(s3_table) else pd.DataFrame()
    certificates: list = []
    # Process S1 rows
    for _, row in df_s1.iterrows():
        cert = {
            "branch": "S1",
            "A_mod120": int(row["A_mod120"]),
            "C_mod120": int(row["C_mod120"]),
            "k_parity": row["k_parity"],
            "killer_rule": row["killer"],
        }
        cert["witness"] = compute_witness_s1(row)
        certificates.append(cert)
    # Process S2 rows
    for _, row in df_s2.iterrows():
        cert = {
            "branch": "S2",
            "B_mod120": int(row["B_mod120"]),
            "C_mod120": int(row["C_mod120"]),
            "y_parity": row["y_parity"],
            "m_parity": row["m_parity"],
            "killer_rule": row["killer"],
        }
        cert["witness"] = compute_witness_s2(row)
        certificates.append(cert)
    # Process S3 rows if any
    if not df_s3.empty:
        for _, row in df_s3.iterrows():
            cert = {
                "branch": "S3",
                "A_mod120": int(row["A_mod120"]),
                "B_mod120": int(row["B_mod120"]),
                "C_mod120": int(row["C_mod120"]),
                "subcase": row.get("subcase", ''),
                "y_parity": row.get("y_parity", ''),
                "m_parity": row.get("m_parity", ''),
                "killer_rule": row.get("killer", ''),
            }
            # For S3 witness include moduli_used and moduli_skipped if available
            witness = {
                "A_mod8": int(row.get("A_mod8", 0)),
                "B_mod8": int(row.get("B_mod8", 0)),
                "C_mod8": int(row.get("C_mod8", 0)),
                "y_parity": row.get("y_parity", ''),
                "m_parity": row.get("m_parity", ''),
            }
            # Convert comma-separated prime/moduli lists into integer lists.
            # Row values may be NaN (as floats) if not present; guard against that.
            primes_val = row.get("primes_used")
            if isinstance(primes_val, str) and primes_val and primes_val.lower() != "nan":
                witness["primes_used"] = [int(p) for p in primes_val.split(',') if p]
            moduli_used_val = row.get("moduli_used")
            if isinstance(moduli_used_val, str) and moduli_used_val and moduli_used_val.lower() != "nan":
                witness["moduli_used"] = [int(p) for p in moduli_used_val.split(',') if p]
            moduli_skipped_val = row.get("moduli_skipped")
            if isinstance(moduli_skipped_val, str) and moduli_skipped_val and moduli_skipped_val.lower() != "nan":
                witness["moduli_skipped"] = [int(p) for p in moduli_skipped_val.split(',') if p]
            cert["witness"] = witness
            certificates.append(cert)
    # Ensure output directory exists
    out_dir = os.path.dirname(out_csv)
    if out_dir and not os.path.isdir(out_dir):
        os.makedirs(out_dir, exist_ok=True)
    # Determine fieldnames
    import csv
    fieldnames = []
    for cert in certificates:
        fieldnames = sorted(set(fieldnames).union(cert.keys()))
    if "witness" in fieldnames:
        fieldnames.remove("witness")
    fieldnames.append("witness")
    # Write CSV
    with open(out_csv, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for cert in certificates:
            row_out = {k: cert.get(k, '') for k in fieldnames}
            row_out["witness"] = json.dumps(cert["witness"], separators=(",", ":"))
            writer.writerow(row_out)
    # Write JSONL
    with open(out_jsonl, "w", encoding="utf-8") as f:
        for cert in certificates:
            f.write(json.dumps(cert, separators=(",", ":")) + "\n")


def main():
    parser = argparse.ArgumentParser(description="Generate contradiction certificates for S1 and S2 tables.")
    parser.add_argument("--s1_table", required=True, help="Path to Table_S1_mod120.csv")
    parser.add_argument("--s2_table", required=True, help="Path to Table_S2_mod120.csv")
    parser.add_argument("--s3_table", required=False, default="", help="Path to Table_S3_mod120.csv")
    parser.add_argument("--out_csv", required=True, help="Output path for CSV certificates file")
    parser.add_argument("--out_jsonl", required=True, help="Output path for JSONL certificates file")
    args = parser.parse_args()
    generate_certificates(args.s1_table, args.s2_table, args.s3_table, args.out_csv, args.out_jsonl)


if __name__ == "__main__":
    main()