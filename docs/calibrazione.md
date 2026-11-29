# Calibrazione autonoma del piano stradale

La geometria del progetto è implementata interamente in `src/calibration.py`:
DLT normalizzato, SVD, selezione robusta delle corrispondenze, conversioni
locali WGS84 e proiezione nel poligono valido. Non richiede altri progetti,
servizi o interfacce grafiche di calibrazione.

Le corrispondenze manuali già misurate e le omografie salvate sono state
conservate, senza stimare nuovi punti o ampliare artificialmente il dominio.
Il formato del progetto è `trajectory.road-plane`, versione 1. Tutte le
coordinate locali e le righe della matrice usano **Est/Nord in metri**.

## Dati e limiti

Le camere sono Sherbrooke/Atateken e René-Lévesque, a Montréal. I centri
approssimativi sono rispettivamente `(45.521379, -73.565683)` e
`(45.494921, -73.574007)`: servono per orientarsi sulla mappa, non sono
posizioni misurate delle telecamere né punti da inserire automaticamente nel fit.

Sherbrooke ha 7 corrispondenze, 6 inlier e RMS del fit circa 0,280 m;
René-Lévesque ha 4 corrispondenze e residuo quasi nullo. Il residuo misura
l'accordo della trasformazione con i punti usati nel fit. Il confronto metrico aggiornato è
nel [report dei risultati](metric_benchmark_results.md).

## Verificare le calibrazioni salvate

```bash
python -m src.calibrate_ground --status
python -m src.project_ground
python -m src.metric_benchmark
python -m src.ground_report
```

Le corrispondenze sono in `calibration/`; le copie di esecuzione in
`data/urbantracker/local_calibration/`. Nella modalità con video originale
si controllano SHA-256 del contenuto del video, rapporto d'aspetto,
preprocessing e identità della camera. Copiare lo stesso video in un percorso
diverso non ne cambia l'identità. Un video modificato viene invece rifiutato.

## Stimare una nuova calibrazione

1. Individuare punti **sul piano stradale** riconoscibili sia nell'immagine
   sia in una fonte geografica attendibile.
2. Registrare almeno quattro coppie non degeneri; preferire 6–10 punti ben
   distribuiti, senza attribuire precisione centimetrica a click approssimativi.
3. Preparare un file JSON con `image_points_px` (coppie pixel u/v) e
   `world_points_lat_lon` (coppie latitudine/longitudine), nello stesso ordine.
   I valori devono essere realmente misurati: non sono forniti esempi fittizi
   che possano essere scambiati per punti delle scene.
4. Eseguire il fit, quindi controllare residui, inlier e dominio risultante.

```bash
python -m src.calibrate_ground --scene urban_sherbrooke --points punti_misurati.json
```

Se esiste già un documento, il programma non lo sovrascrive senza
`--overwrite`. La soglia del consenso robusto è configurabile con
`--threshold`, espressa in metri. Il codice usa sottoinsiemi di quattro
punti e un nuovo DLT sugli inlier selezionati. L'origine locale è dichiarata
nel documento; la conversione geografica è una carta locale di primo ordine,
non una trasformazione geodetica globale.

## Proiezione e confronto numerico

Il flusso è **bottom center in pixel → omografia → Est/Nord → interpolazione
in metri → latitudine/longitudine**. Una singola omografia non descrive tetti,
facciate o strade a quote diverse. I punti esterni al poligono valido vengono
marcati invalidi, senza inventare coordinate sostitutive.

Il benchmark accetta soltanto gap con tutti i supporti e i riferimenti
nascosti nel dominio valido. La baseline pixel usa gli stessi casi. Il
riferimento metrico è la traiettoria salvata, trasformata nello stesso piano.

Per riprodurre la proiezione salvata senza aprire i video:

```bash
python -m src.metric_benchmark --saved-projections --output reports/reproduced/ground
```

Si verificano hash dei file e uguaglianza dello snapshot della calibrazione;
non si esegue una nuova stima. `src/coordinates.py` offre separatamente una
conversione ECEF/ENU: non viene sostituita implicitamente alla carta locale
usata nella pipeline calibrata.

## Checkpoint indipendenti

`calibration/checkpoints_template.csv` contiene soltanto l'intestazione.
Compilare `calibration/checkpoints.csv` con punti **non usati nel fit** e
coordinate attendibili, poi eseguire:

```bash
python -m src.project_ground --checkpoints calibration/checkpoints.csv
```

Un fit a quattro punti può avere residuo quasi nullo senza essere accurato
altrove. Per questo residuo di calibrazione e verifica indipendente restano distinti.
