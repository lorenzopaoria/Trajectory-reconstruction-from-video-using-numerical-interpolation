"""Keep the position-reconstruction documentation aligned with report tables."""

import shutil

from .common import read_json


def synchronize(root, facts, pixel):
    p = {(r["method"], int(r["gap_size"])): r for r in pixel}
    comparison = "\n".join(
        f"| {s} | {float(p['s1', s]['micro_ade']):.4f} | {float(p['s3_natural', s]['micro_ade']):.4f} | "
        f"{float(p['s1', s]['micro_rms_position']):.4f} | {float(p['s3_natural', s]['micro_rms_position']):.4f} |"
        for s in facts["gap_sizes"])
    files = {
        "README.md": f"""# Ricostruzione di traiettorie da video mediante interpolazione

**Lorenzo Maria Alberto Paoria — Matricola 1000016111**
Analisi Numerica — Prof. Sebastiano Boscarino.

Il progetto confronta otto algoritmi per ricostruire posizioni mancanti di
automobili in due video a telecamera fissa. Si nascondono tratti della
traiettoria e si usano quattro osservazioni prima e quattro dopo ogni gap.

## Risultati principali

Con otto nodi visibili, **S1 ha l'ADE più basso nei gap da 3 a 72 frame**.
**S3 naturale migliora l'ADE a 120 e 240 frame e l'RMS a tutte le lunghezze
provate**. S1 è quindi una scelta semplice per i gap brevi e medi; S3 è utile
per i tratti più lunghi e per una curva più regolare.

| Gap (frame) | S1 ADE | S3 naturale ADE | S1 RMS | S3 naturale RMS |
|---:|---:|---:|---:|---:|
{comparison}

Gli errori sono distanze in pixel rispetto alle posizioni salvate da
YOLO11n/ByteTrack. ADE descrive l'errore medio, RMS dà più peso agli scarti grandi.

Vandermonde, Lagrange e Newton rappresentano lo stesso polinomio. Lo studio
con 4/6/8 nodi mostra che aumentare il grado non migliora sempre il risultato.
Lagrange è calcolato con `BarycentricInterpolator` di SciPy, preferito alla
funzione `lagrange` per la maggiore stabilità della valutazione baricentrica.
Newton usa `KroghInterpolator`, Floater–Hormann la classe SciPy ufficiale;
anche le spline usano le funzioni di libreria con i vincoli dichiarati.
Runge/Chebyshev e il test periodico spiegano il ruolo dei nodi e della base scelta.

![Confronto degli interpolatori](docs/assets/course_comparison.png)

## Dimensioni dell'esperimento

- Due video completi: 12.501 frame.
- {facts['pixel_gaps']} gap e {facts['hidden_points']} posizioni nascoste.
- {facts['evaluations']} valutazioni gap/metodo, senza fallimenti numerici.
- {facts['metric_gaps']} gap anche nel confronto in metri.
- {facts['clip_count']} clip locali; nella consegna ne sono incluse due, una per scena.

## Materiale

- [Relazione con conclusioni separate](relazione_progetto.pdf)
- [Metodi e pagine delle dispense](docs/metodi_ed_esperimenti.md)
- [Risultati in pixel](docs/pixel_benchmark_results.md) e [in metri](docs/metric_benchmark_results.md)
- [Come eseguire il progetto](docs/esecuzione.md)
- [Calibrazione del piano stradale](docs/calibrazione.md)
- [Sorgenti della relazione](reports/latex/relazione_progetto.tex)
- [Codici Python mostrati sotto i singoli metodi](reports/latex/snippets/README.md)

## Riproduzione

Con Python 3.14, dalla radice:

```bash
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python -m src.reproduce_saved
```

Il comando ricalcola le posizioni e confronta i nuovi risultati con i CSV
inclusi, senza richiedere video originali o GPU. Scrive in `reports/reproduced/`.
Per questa riproduzione servono i dati salvati della consegna; il solo clone
Git non contiene i grandi file esclusi da `.gitignore`.

`consegna_prof/` è la copia selezionata da inviare. `studio.pdf` è la guida
personale per ripassare teoria, esempi e conclusioni.
""",
        "docs/metodi_ed_esperimenti.md": """# Metodi ed esperimenti

Riferimento: **Interpolazione.pdf**, Prof. Sebastiano Boscarino, 28 aprile 2025.
Nel progetto i nodi sono tempi e i valori sono coordinate della traiettoria.
Ogni nodo visibile è un istante del video accompagnato dalla posizione nota
dell'auto. I campioni nascosti nel gap sono i punti da ricostruire, non nodi
utilizzati nel fit. Gli otto nodi del confronto principale sono quattro
osservazioni prima e quattro dopo il gap.

| Argomento | Pagine delle dispense | Uso nel progetto |
|---|---|---|
| Interpolazione di dati discreti | 2–6 | Ricostruzione dei campioni nascosti |
| Vandermonde | 7–9 | Sistema nella base monomiale |
| Lagrange | 10–12 | Valutazione baricentrica SciPy dello stesso polinomio |
| Resto e convergenza | 13–17 | Interpretazione dell'errore |
| Newton, differenze divise, Horner | 18–27 | KroghInterpolator sui nodi distinti |
| Chebyshev | 28–32 | Test sulla funzione di Runge |
| S1 e S3 | 35–41 | Interpolazione a tratti e condizioni al bordo |
| Periodicità | 40 | Spline periodica su un segnale chiuso |
| Famiglie trigonometrica e razionale | 4–6 | Test periodico e approfondimento FH |

Vandermonde, Lagrange e Newton sono tre formulazioni dello stesso polinomio.
Con gli stessi n+1 nodi distinti e gli stessi valori esiste un unico polinomio
di grado al più n: cambiano basi e algoritmi, non la curva finale. Le piccole
differenze numeriche dipendono dagli arrotondamenti. Le curve coincidenti
possono comunque essere lontane dai campioni nascosti: interpolare i dati
noti non garantisce una buona ricostruzione all'interno di un gap ampio.
S2 è un'estensione della definizione generale di spline; l'algoritmo
Floater–Hormann è un approfondimento della famiglia razionale.

## Funzioni di libreria utilizzate

- Vandermonde: `numpy.vander`, `numpy.linalg.solve`, `Polynomial`.
- Lagrange: `scipy.interpolate.BarycentricInterpolator`, con `rng=0`.
  Si preferisce questa valutazione alla funzione `scipy.interpolate.lagrange`,
  che la documentazione segnala come meno stabile. È lo stesso polinomio.
- Newton: `scipy.interpolate.KroghInterpolator`, senza nodi ripetuti.
- Floater–Hormann: `scipy.interpolate.FloaterHormannInterpolator`, `d=3`.
- S1/S2: `make_interp_spline`, rispettivamente con `k=1` e `k=2`;
  per S2 si conserva la derivata seconda iniziale nulla.
- S3: `CubicSpline` con condizioni naturale, vincolata o periodica.
- Chebyshev: `numpy.polynomial.chebyshev.chebpts1(n+1)`.
- Trigonometrica: matrice seno/coseno e `numpy.linalg.solve`, adatti ai tempi incompleti.

## Esperimenti

1. **Video:** stessi campioni nascosti e stessi otto nodi per tutti i metodi.
2. **Supporti:** 4/6/8 nodi sugli stessi gap; grado massimo dei polinomi 3/5/7.
3. **Runge:** confronto tra nodi equispaziati e radici di Chebyshev sulla
   funzione 1/(1+25x²), nell'intervallo [-1,1].
4. **Periodicità:** traiettoria sintetica di periodo 6 s, con otto campioni nascosti.
5. **Metri:** stessi algoritmi dopo la trasformazione nel piano stradale.

Chebyshev è una scelta dei nodi, non un quarto polinomio sugli stessi tempi.
Per la trigonometrica si risolve il sistema sui tempi osservati, escludendo
l'estremo finale duplicato. I tempi del video non vengono modificati.
""",
        "docs/indice_progetto.md": """# Indice del progetto

**Lorenzo Maria Alberto Paoria — Matricola 1000016111**
Analisi Numerica, Prof. Sebastiano Boscarino.

- [Relazione PDF e conclusioni](../relazione_progetto.pdf)
- [Metodi e dispense](metodi_ed_esperimenti.md)
- [Risultati in pixel](pixel_benchmark_results.md)
- [Risultati in metri](metric_benchmark_results.md)
- [Comandi di esecuzione](esecuzione.md)
- [Calibrazione](calibrazione.md)
- [Sorgenti LaTeX](../reports/latex/relazione_progetto.tex)

Il lavoro riguarda soltanto la ricostruzione delle posizioni. Le conclusioni
della relazione confrontano S1 e S3 e spiegano l'effetto di grado, nodi e metrica.
""",
        "docs/video_camera_fissa.md": """# Clip dei passaggi

Il tracking copre i 4.000 frame di Sherbrooke e gli 8.501 di René-Lévesque.
Da ogni box si prende il centro del bordo inferiore come punto della traiettoria.

Le dodici clip locali mostrano nove pannelli sincronizzati: riferimento
rosso e otto algoritmi. Ritaglio e campioni nascosti sono uguali per tutti;
gli errori sono calcolati nelle coordinate originali. La selezione dei passaggi
usa movimento e distribuzione nel tempo, non l'errore degli interpolatori.

La consegna include una clip per scena. Le altre restano nella cartella
di lavoro, in `reports/generated/course/clips/`.

Fonte: [Urban Tracker](https://www.jpjodoin.com/urbantracker/dataset.html),
Jodoin, Bilodeau e Saunier, WACV 2014.
""",
        "reports/latex/README.md": """# Relazione

La relazione tratta obiettivo, interpolatori, confronto sui video, esperimenti
sui nodi, confronto in metri e una sezione autonoma **Conclusioni**.
Le tabelle sono generate dai CSV, non ricopiate a mano.
Ogni metodo è accompagnato dal proprio codice Python essenziale, disponibile
anche nei file di `snippets/` e verificato rispetto all'implementazione del progetto.
Lagrange è valutato in forma baricentrica con SciPy; non si usa la funzione
`scipy.interpolate.lagrange`, meno stabile numericamente.
Il testo chiarisce cosa sono i nodi e perché le tre formulazioni
polinomiali producono praticamente la stessa curva.

```bash
python reports/latex/build_report.py
```

Il comando aggiorna `relazione_progetto.pdf` nella radice e lo ZIP dei sorgenti.
Tectonic o pdfLaTeX sono necessari soltanto per compilare il PDF.
Lo ZIP contiene `generated/`, `figures/` e `snippets/` ed è autonomo per Overleaf.
`--output-directory` consente una compilazione separata.
""",
        "reports/generated/LOCAL_RUN.md": f"""# Esecuzione di riferimento

- Pixel: {facts['pixel_gaps']} gap, {facts['evaluations']} valutazioni.
- Campioni nascosti: {facts['hidden_points']}.
- Confronto in metri: {facts['metric_gaps']} gap.
- Clip: {facts['clip_count']}, {facts['clip_frames']} frame, codifica libx264.

Il progetto ricostruisce posizioni. `validation.json` registra le verifiche;
`snapshot.json` raccoglie i conteggi usati nella relazione.
Riproduzione: `python -m src.reproduce_saved`.
""",
    }
    for relative, text in files.items():
        path = root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text.strip() + "\n")
    for relative, source in {
        "docs/pixel_benchmark_results.md": root / "reports/generated/course/RESULTS.md",
        "docs/metric_benchmark_results.md": root / "reports/generated/ground/RESULTS.md",
    }.items():
        text = source.read_text().replace("(clips/INDEX.md)", "(../reports/generated/course/clips/INDEX.md)")
        for name in ("course_comparison.png", "chebyshev_runge.png", "periodic.png", "calibration_coverage.png", "metric_comparison.png"):
            text = text.replace(f"({name})", f"(assets/{name})").replace(f"(experiments/{name})", f"(assets/{name})")
        (root / relative).write_text(text)
    clips = read_json(root / "reports/generated/course/clips/manifest.json")
    preview = next(c for c in clips if c["video_id"] == "urban_rene")
    for name, source in {
        "course_comparison.png": "reports/generated/course/course_comparison.png",
        "metric_comparison.png": "reports/generated/ground/metric_comparison.png",
        "calibration_coverage.png": "reports/generated/ground/calibration_coverage.png",
        "multimethod_interpolation_clip.jpg": "reports/generated/course/clips/" + preview["clip_id"] + ".jpg",
    }.items():
        shutil.copy2(root / source, root / "docs/assets" / name)
