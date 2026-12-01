# Esecuzione del progetto

## Riproduzione numerica della consegna (senza video o GPU)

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
contro i CSV inclusi: tolleranza relativa 1e-8, assoluta 1e-9. Non riesegue
YOLO, non modifica le maschere ufficiali e non sovrascrive i risultati di
riferimento. I tempi di esecuzione non devono coincidere fra computer.

La modalità `src.metric_benchmark --saved-projections` verifica hash di
osservazioni, tempi, proiezioni e calibrazioni salvate senza richiedere il
percorso originale del video. Non costituisce una nuova calibrazione o una
validazione indipendente del piano fisico. I percorsi video eventualmente
assoluti nei manifest sono metadati dell'esecuzione originale, non vengono
aperti nella riproduzione numerica.

## Ripartire dai video (opzionale)

Servono anche `docs/requirements.txt`, FFmpeg/ffprobe e i video. CUDA/NVENC
sono facoltativi: il riferimento attuale è CPU/FP32. Una nuova inferenza può
produrre tracce e maschere diverse; non va mescolata con i risultati salvati.

```bash
# Download e preparazione dei due filmati a telecamera fissa.
python3 -m src.prepare_urbantracker

# Le impostazioni dei riferimenti già prodotti sono registrate nei metadati.
python3 -m src.detect_and_track --sequences urban_sherbrooke --classes 2 --imgsz 960 --device cpu
python3 -m src.detect_and_track --sequences urban_rene --classes 2 --imgsz 960 --device cpu

# Confronto sui riferimenti salvati: non richiede una nuova inferenza YOLO.
python3 -m src.benchmark
python3 -m src.course_experiments
python3 -m src.passage_clips --encoder libx264
python3 -m src.course_report --verify-clips

# Test.
python3 -m unittest discover -s tests -v
```

Il tracking esporta le bounding box osservate per ricavare le posizioni e
selezionare i passaggi. La ricostruzione riguarda queste posizioni.

Senza GPU NVIDIA, usa `python3 -m src.detect_and_track --device cpu` per il
tracking e `python3 -m src.passage_clips --encoder libx264` per le clip.
FFmpeg resta necessario. Il report richiede il manifest delle clip anche senza
`--verify-clips`: genera prima le clip, poi esegui `src.course_report`.
Per installare PyTorch senza le librerie CUDA, installa prima `torch==2.12.0`
e `torchvision==0.27.0` dall'indice `https://download.pytorch.org/whl/cpu`,
quindi installa `docs/requirements.txt` nello stesso ambiente virtuale.

Alcune distribuzioni forniscono FFmpeg senza `libx264`. Controlla con
`ffmpeg -hide_banner -encoders`. In alternativa, senza cambiare i pacchetti di
sistema, `pip install imageio-ffmpeg` installa un binario completo: il percorso
è restituito da `python3 -c 'import imageio_ffmpeg; print(imageio_ffmpeg.get_ffmpeg_exe())'`.
Gli script cercano `ffmpeg` nel `PATH`; `ffprobe` resta necessario per verificare
le clip.

Per compilare una copia della relazione senza sovrascrivere il PDF pubblicato:

```bash
python3 reports/latex/build_report.py --output-directory reports/generated/latex \
  --clip-preview reports/generated/course/clips/<anteprima-generata>.jpg
```

La compilazione ora genera anche conteggi e tabelle dai CSV con
`src.publication`: non lascia numeri del vecchio run accanto a figure nuove.
`reports/latex/generated/` fa parte dei sorgenti da caricare anche su Overleaf. Il PDF ufficiale
è `relazione_progetto.pdf` nella radice.

## Calibrazione e confronto in metri

```bash
# Controlla la disponibilità delle calibrazioni, senza aprire finestre.
python3 -m src.calibrate_ground --status

# Solo per un nuovo fit da corrispondenze realmente misurate:
# python3 -m src.calibrate_ground --scene urban_sherbrooke --points punti_misurati.json

# Dopo la pubblicazione dei due documenti JSON:
python3 -m src.project_ground
python3 -m src.metric_benchmark
python3 -m src.ground_report
```

Le istruzioni per scegliere i punti e la descrizione delle unità sono in
[calibrazione.md](calibrazione.md). Il nucleo numerico è autonomo e si trova
in `src/calibration.py`; non servono GUI o progetti esterni. Gli script
non sostituiscono coordinate mancanti con valori fittizi. Le calibrazioni
manuali restano in `calibration/`; le copie della corrente esecuzione
sono in `data/urbantracker/local_calibration/`, con provenienza registrata.

Il confronto sulle due calibrazioni già pubblicate è disponibile nel
[report metrico tracciato](metric_benchmark_results.md).

## Cartelle

| Percorso | Contenuto |
|---|---|
| `data/urbantracker/raw/` | Video originali e annotazioni originali conservate |
| `data/urbantracker/prepared/` | Timestamp, manifest e anteprime |
| `data/urbantracker/tracks/` | Riferimenti YOLO/ByteTrack |
| `data/urbantracker/masks/full_video.json` | Maschere condivise |
| `data/urbantracker/results/course/` | Confronto degli interpolatori in pixel |
| `calibration/` | Calibrazioni manuali originali e template per checkpoint, non ancora forniti |
| `data/urbantracker/local_calibration/` | Copie di esecuzione: geometria invariata, schema del progetto e SHA-256 del video |
| `data/urbantracker/georeferenced/` | Coordinate metriche/geografiche, validità e griglia calibrata |
| `data/urbantracker/results/ground/` | Confronto metrico e baseline in pixel sugli stessi casi validi |
| `reports/generated/course/` | Grafici, confronto tra 4/6/8 nodi e dodici clip |
| `reports/latex/` | Relazione sintetica, PDF e pacchetto autonomo |

La fonte dei video è [Urban Tracker](https://www.jpjodoin.com/urbantracker/dataset.html): Jodoin, Bilodeau e Saunier, WACV 2014.
