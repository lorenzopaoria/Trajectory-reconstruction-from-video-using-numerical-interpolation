# Calibrazione del piano stradale

La calibrazione associa i punti dell'immagine alle coordinate del piano
stradale mediante un'omografia. Il modulo `src/calibration.py` calcola la
trasformazione con DLT normalizzato, SVD e selezione robusta delle corrispondenze.
Le coordinate locali sono espresse in **Est/Nord in metri** e possono essere
convertite in latitudine e longitudine WGS84.

I file JSON usano il formato `trajectory.road-plane`, versione 1, e contengono
le corrispondenze, la matrice dell'omografia e il poligono di validità.

## Dati e limiti

Le camere sono Sherbrooke/Atateken e René-Lévesque, a Montréal. I centri
approssimativi sono rispettivamente `(45.521379, -73.565683)` e
`(45.494921, -73.574007)`: servono per orientarsi sulla mappa, non sono
posizioni misurate delle telecamere né punti da inserire automaticamente nel fit.

Sherbrooke ha 7 corrispondenze, 6 inlier e RMS del fit circa 0,280 m;
René-Lévesque ha 4 corrispondenze e residuo quasi nullo. Il residuo misura
l'accordo della trasformazione con i punti usati nel fit. Il confronto metrico è
nel [report dei risultati](metric_benchmark_results.md).

## Verifica delle calibrazioni

```bash
python -m src.calibrate_ground --status
python -m src.project_ground
python -m src.metric_benchmark
python -m src.ground_report
```

Le corrispondenze sono in `calibration/`; le copie di esecuzione in
`data/urbantracker/local_calibration/`. Nella modalità con video originale
si controllano SHA-256 del contenuto del video, rapporto d'aspetto,
preprocessing e identità della camera. L'identificazione tramite contenuto
rimane valida anche quando cambia il percorso del file.

## Stima di una calibrazione

La stima richiede almeno quattro corrispondenze non degeneri fra punti
**sul piano stradale** dell'immagine e coordinate geografiche misurate.
Una distribuzione di 6–10 punti su tutta la zona di interesse permette
di controllare meglio il fit. La precisione dipende dalle misure dei punti.

Il file di ingresso contiene `image_points_px` (coppie pixel u/v) e
`world_points_lat_lon` (coppie latitudine/longitudine), nello stesso ordine.
Il comando restituisce la calibrazione e i relativi residui:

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
marcati invalidi ed esclusi dal confronto metrico.

Il benchmark accetta soltanto gap con tutti i supporti e i riferimenti
nascosti nel dominio valido. La baseline pixel usa gli stessi casi. Il
riferimento metrico è la traiettoria salvata, trasformata nello stesso piano.

La modalità seguente riutilizza le proiezioni salvate:

```bash
python -m src.metric_benchmark --saved-projections --output reports/reproduced/ground
```

La modalità verifica gli hash dei file e lo snapshot della calibrazione.
La trasformazione utilizzata resta quella salvata. Il modulo
`src/coordinates.py` contiene anche una conversione ECEF/ENU, distinta dalla
carta locale adottata per il piano stradale.

## Checkpoint indipendenti

`calibration/checkpoints_template.csv` definisce le colonne dei punti di
verifica. Il file `calibration/checkpoints.csv` raccoglie punti **non usati
nel fit** e le relative coordinate di riferimento. Il confronto si esegue con:

```bash
python -m src.project_ground --checkpoints calibration/checkpoints.csv
```

Un fit a quattro punti può avere residuo quasi nullo senza essere accurato
altrove. Per questo residuo di calibrazione e verifica indipendente restano distinti.
