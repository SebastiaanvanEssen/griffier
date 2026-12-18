#!/bin/sh
# Verwacht: rabobank_A slaagt, de zes neg_* bestanden worden afgekeurd (exit 1).
cd "$(dirname "$0")/.." || exit 1
python3 -I checks.py tests/rabobank_A.md tests/bron_GHDHA_2026_3451.json >/dev/null || { echo "FOUT: rabobank_A moet slagen"; exit 1; }
python3 -I checks.py tests/pos_benadering.md tests/bron_GHDHA_2026_3451.json >/dev/null || { echo "FOUT: pos_benadering moet slagen"; exit 1; }
python3 -I checks.py tests/pos_datum.md tests/bron_GHDHA_2026_3451.json >/dev/null || { echo "FOUT: pos_datum moet slagen"; exit 1; }
for f in neg_datum neg_benadering neg_B neg_num neg_name neg_kg neg_rond neg_oud neg_geslacht; do
  python3 -I checks.py tests/$f.md tests/bron_GHDHA_2026_3451.json >/dev/null && { echo "FOUT: $f had afgekeurd moeten worden"; exit 1; }
done
echo "alle poorttests in orde"
