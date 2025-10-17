#!/bin/bash
# run_all.sh
#
# Deterministically reproduce the microbox analysis and certificate
# generation.  This script assumes it is executed from the project root
# (where microbox_builder.py lives) and that the proof_bundle directory
# exists.  All generated artefacts are written into proof_bundle/ or
# its subdirectories.

set -euo pipefail

start_ts=$(date +%s)
echo "[run_all] Starting reproducible build at $(date)" >&2

# Ensure output directories exist
mkdir -p proof_bundle/certificates proof_bundle/spotchecks proof_bundle/tests

# 1. (Optional) Rebuild the microbox tables.
#
# Rebuilding the tables from scratch can be expensive because the
# synchrony solver considers many primes and prime‑power lifts.  In this
# bundle the latest tables are already provided as Table_S1_mod120.csv
# and Table_S2_mod120.csv.  If you wish to regenerate them, uncomment
# the following line.  Otherwise the existing CSV files will be used.
#
# python3 microbox_builder.py

# 2. Generate contradiction certificates from the tables
python3 proof_bundle/generate_certificates.py \
    --s1_table Table_S1_mod120.csv \
    --s2_table Table_S2_mod120.csv \
    --s3_table Table_S3_mod120.csv \
    --out_csv proof_bundle/certificates/microboxes.csv \
    --out_jsonl proof_bundle/certificates/microboxes.jsonl
echo "[run_all] Certificates generated." >&2

# 3. Compute coverage summary and rule histogram
python3 proof_bundle/coverage_summary.py \
    --s1_table Table_S1_mod120.csv \
    --s2_table Table_S2_mod120.csv \
    --s3_table Table_S3_mod120.csv \
    --out_summary proof_bundle/coverage_summary.txt \
    --out_histogram proof_bundle/rule_histogram.txt
echo "[run_all] Coverage summary computed." >&2

# 4. Run unit tests using the standard unittest runner.  The tests
# exercise the core modular arithmetic primitives and check that no
# floating‑point arithmetic is used.
python3 -m unittest discover -s proof_bundle/tests -v || {
  echo "[run_all] Unit tests failed." >&2
  exit 1
}
echo "[run_all] Unit tests passed." >&2

# 5. Validate certificates using an independent checker.
python3 proof_bundle/validate_certificates.py \
    --cert_csv proof_bundle/certificates/microboxes.csv || {
  echo "[run_all] Certificate validation failed." >&2
  exit 1
}
echo "[run_all] Certificates validated." >&2

end_ts=$(date +%s)
elapsed=$((end_ts - start_ts))
echo "[run_all] Finished reproducible build at $(date) (elapsed: ${elapsed}s)" >&2