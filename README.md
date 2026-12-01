# Ricostruzione di traiettorie da video mediante interpolazione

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
| 3 | 0.3236 | 0.3511 | 0.5857 | 0.5274 |
| 6 | 0.5601 | 0.6502 | 1.3679 | 1.3195 |
| 12 | 0.7657 | 0.9719 | 1.7336 | 1.5925 |
| 24 | 1.4955 | 1.5922 | 3.7971 | 2.6930 |
| 48 | 3.5300 | 3.5798 | 9.9167 | 8.5506 |
| 72 | 3.5188 | 3.5237 | 9.5432 | 5.5750 |
| 120 | 6.6529 | 6.4275 | 18.7976 | 15.7011 |
| 240 | 8.5124 | 7.4947 | 27.3515 | 11.9022 |

Gli errori sono distanze in pixel rispetto alle posizioni salvate da
YOLO11n/ByteTrack. ADE descrive l'errore medio, RMS dà più peso agli scarti grandi.

Vandermonde, Lagrange e Newton rappresentano lo stesso polinomio. Lo studio
con 4/6/8 nodi mostra che aumentare il grado non migliora sempre il risultato.
Lagrange è calcolato con `BarycentricInterpolator` di SciPy, preferito alla
funzione `lagrange` per la maggiore stabilità della valutazione baricentrica.
Newton usa `KroghInterpolator`, Floater–Hormann la classe SciPy ufficiale.
Le spline usano le funzioni di libreria con i vincoli dichiarati.

![Confronto degli interpolatori](docs/assets/course_comparison.png)

## Dimensioni dell'esperimento

- Due video completi: 12.501 frame.
- 2224 gap e 70476 posizioni nascoste.
- 17792 valutazioni gap/metodo, senza fallimenti numerici.
- 140 gap anche nel confronto in metri.
- 12 clip locali; nella consegna ne sono incluse due, una per scena.

## Materiale

- [Relazione del progetto](relazione_progetto.pdf)
- [Metodi e pagine delle dispense](docs/metodi_ed_esperimenti.md)
- [Risultati in pixel](docs/pixel_benchmark_results.md) e [in metri](docs/metric_benchmark_results.md)
- [Esecuzione del progetto](docs/esecuzione.md)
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

Il comando ricalcola le posizioni su CPU a partire dalle osservazioni salvate
e confronta i risultati con i CSV di riferimento. Gli output sono scritti in
`reports/reproduced/`. I dati numerici necessari sono inclusi nella consegna;
i file di grandi dimensioni sono esclusi dal repository tramite `.gitignore`.

`consegna_prof/` contiene il materiale della consegna. `studio.pdf` raccoglie
la teoria, gli esempi e l'interpretazione dei risultati.
