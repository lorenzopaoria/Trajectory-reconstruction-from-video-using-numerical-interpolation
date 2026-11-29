# Calibrazioni del piano stradale

Questa cartella conserva le corrispondenze manuali nel formato del progetto:

- `UrbanSherbrooke.json`
- `UrbanRene.json`

I due documenti sono stati pubblicati dall'utente: 7 punti per Sherbrooke
(6 inlier) e 4 per René-Lévesque. Non contengono coordinate simulate o
calibrazioni copiate da altre telecamere. Le copie dell'esecuzione corrente
sono in `data/urbantracker/local_calibration/`: geometria invariata,
schema autonomo del progetto e provenienza registrata. Le omografie usano
Est/Nord in metri e sono associate al contenuto del video con SHA-256.
Il nucleo numerico è `src/calibration.py`: DLT normalizzato, SVD, consenso
robusto, conversione locale WGS84 e controlli del dominio. Nuove corrispondenze
misurate si forniscono a `python -m src.calibrate_ground --scene ... --points ...`.

`checkpoints_template.csv` contiene soltanto l'intestazione per punti di verifica indipendenti. Copiarlo in `checkpoints.csv` e inserire punti diversi da quelli usati per il fit. Vedere [calibrazione.md](../docs/calibrazione.md).
