# Calibrazioni del piano stradale

La cartella contiene le calibrazioni del piano stradale delle due scene:

- `UrbanSherbrooke.json`
- `UrbanRene.json`

I file JSON raccolgono le corrispondenze tra punti dell'immagine e coordinate
geografiche, utilizzate per calcolare l'omografia del piano stradale.
La calibrazione di Sherbrooke comprende 7 punti, di cui 6 inlier;
quella di René-Lévesque comprende 4 punti.

Le copie utilizzate dal confronto numerico sono in
`data/urbantracker/local_calibration/`. Il modulo `src/calibration.py`
gestisce la stima dell'omografia e la conversione in coordinate Est/Nord.

`checkpoints_template.csv` definisce le colonne del file `checkpoints.csv`
per la verifica con punti distinti da quelli del fit. La procedura è descritta
in [calibrazione.md](../docs/calibrazione.md).
