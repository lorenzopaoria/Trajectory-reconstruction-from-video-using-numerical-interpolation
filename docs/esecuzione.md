# Esecuzione del progetto

## Riproduzione numerica dai dati salvati

Dalla directory principale, con Python 3.14 e i dati salvati:

```bash
python3.14 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python -m src.reproduce_saved
```

Il comando rigenera le posizioni in pixel e metri e lo studio sui supporti in
`reports/reproduced/`. Verifica numericamente ADE, RMS, copertura e conteggi
contro i CSV inclusi: tolleranza relativa 1e-8, assoluta 1e-9. Il calcolo
utilizza le osservazioni e le maschere salvate, su CPU. I risultati di
riferimento restano separati dagli output della riproduzione. I tempi di
esecuzione dipendono dall'ambiente di calcolo.

La modalità `src.metric_benchmark --saved-projections` verifica hash di
osservazioni, tempi, proiezioni e calibrazioni salvate. La modalità riutilizza
la trasformazione del piano stradale e richiede soltanto i dati numerici
inclusi. La validazione fisica della calibrazione richiede punti di verifica
indipendenti, descritti in [calibrazione.md](calibrazione.md).

## Elaborazione dei video

Servono anche `docs/requirements.txt`, FFmpeg/ffprobe e i video. CUDA/NVENC
sono facoltativi: il riferimento attuale è CPU/FP32. Una nuova inferenza può
produrre tracce e maschere diverse; non va mescolata con i risultati salvati.

```bash
# Download e preparazione dei due filmati a telecamera fissa.
python3 -m src.prepare_urbantracker

# Tracking delle automobili nelle due scene.
python3 -m src.detect_and_track --sequences urban_sherbrooke --classes 2 --imgsz 960 --device cpu
python3 -m src.detect_and_track --sequences urban_rene --classes 2 --imgsz 960 --device cpu

# Confronto degli interpolatori sulle traiettorie salvate.
python3 -m src.benchmark
python3 -m src.course_experiments
python3 -m src.passage_clips --encoder libx264
python3 -m src.course_report --verify-clips

# Test.
python3 -m unittest discover -s tests -v
```

Il tracking esporta le bounding box osservate per ricavare le posizioni e
selezionare i passaggi. La ricostruzione riguarda queste posizioni.

Il tracking su CPU utilizza `python3 -m src.detect_and_track --device cpu`;
la codifica delle clip utilizza `python3 -m src.passage_clips --encoder libx264`.
FFmpeg è necessario per la codifica. La generazione delle clip precede
`src.course_report`, che legge il relativo manifest.
L'installazione di PyTorch per CPU comprende `torch==2.12.0` e
`torchvision==0.27.0` dall'indice `https://download.pytorch.org/whl/cpu`,
seguiti dalle dipendenze in `docs/requirements.txt`, nello stesso ambiente virtuale.

Gli encoder disponibili sono elencati da `ffmpeg -hide_banner -encoders`.
Il pacchetto `imageio-ffmpeg` include un binario FFmpeg con `libx264`: il percorso
è restituito da `python3 -c 'import imageio_ffmpeg; print(imageio_ffmpeg.get_ffmpeg_exe())'`.
Gli script cercano `ffmpeg` nel `PATH`; `ffprobe` resta necessario per verificare
le clip.

## Compilazione della relazione

La compilazione in una directory separata utilizza il comando:

```bash
python3 reports/latex/build_report.py --output-directory reports/generated/latex \
  --clip-preview reports/generated/course/clips/<anteprima-generata>.jpg
```

Il modulo `src.publication` genera conteggi e tabelle dai CSV del benchmark.
La cartella `reports/latex/` contiene il testo LaTeX, le figure e le tabelle.
Il PDF della relazione è `relazione_progetto.pdf` nella radice.

## Calibrazione e confronto in metri

```bash
# Stato delle calibrazioni.
python3 -m src.calibrate_ground --status

# Stima dell'omografia da corrispondenze misurate:
# python3 -m src.calibrate_ground --scene urban_sherbrooke --points punti_misurati.json

# Proiezione delle traiettorie e confronto metrico.
python3 -m src.project_ground
python3 -m src.metric_benchmark
python3 -m src.ground_report
```

La procedura di calibrazione e la descrizione delle unità sono in
[calibrazione.md](calibrazione.md). Il modulo `src/calibration.py` calcola
l'omografia e gestisce le coordinate del piano stradale. I file delle
calibrazioni sono in `calibration/`; le copie utilizzate dal confronto
numerico sono in `data/urbantracker/local_calibration/`.

Il confronto sulle due scene è disponibile nel
[report metrico](metric_benchmark_results.md).

## Cartelle

| Percorso | Contenuto |
|---|---|
| `data/urbantracker/raw/` | Video e annotazioni del dataset |
| `data/urbantracker/prepared/` | Timestamp, manifest e anteprime |
| `data/urbantracker/tracks/` | Riferimenti YOLO/ByteTrack |
| `data/urbantracker/masks/full_video.json` | Maschere condivise |
| `data/urbantracker/results/course/` | Confronto degli interpolatori in pixel |
| `calibration/` | Calibrazioni delle scene e template dei punti di verifica |
| `data/urbantracker/local_calibration/` | Calibrazioni utilizzate dal confronto numerico |
| `data/urbantracker/georeferenced/` | Coordinate metriche/geografiche, validità e griglia calibrata |
| `data/urbantracker/results/ground/` | Confronto metrico e baseline in pixel sugli stessi casi validi |
| `reports/generated/course/` | Grafici, confronto tra 4/6/8 nodi e dodici clip |
| `reports/latex/` | Testo LaTeX, figure, tabelle e PDF della relazione |

La fonte dei video è [Urban Tracker](https://www.jpjodoin.com/urbantracker/dataset.html): Jodoin, Bilodeau e Saunier, WACV 2014.
