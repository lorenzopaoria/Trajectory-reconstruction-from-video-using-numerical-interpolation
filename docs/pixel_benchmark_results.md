# Confronto dei metodi del corso e clip dei passaggi

- 8 metodi nel benchmark stradale, 2224 gap, 17792 valutazioni.
- Fallimenti numerici: 0; maschere salvate riutilizzate: True.
- 12 clip di passaggi, durata 6.40–8.01 s, codificate con libx264.
- Ogni clip: riferimento YOLO/ByteTrack rosso acceso, zoom fisso e un riquadro per interpolatore.
- Le clip sono illustrative e selezionate per movimento e distribuzione temporale, indipendentemente dagli errori. Le metriche coprono tutti i casi ammissibili dei video completi.

**[Apri l'indice delle clip](../reports/generated/course/clips/INDEX.md)**

## Metodi

Vandermonde usa il sistema monomiale NumPy; Lagrange usa la forma baricentrica SciPy; Newton usa KroghInterpolator con nodi distinti. Le tre rappresentazioni descrivono lo stesso polinomio.
Per Lagrange si preferisce BarycentricInterpolator alla funzione scipy.interpolate.lagrange, che la documentazione segnala come meno stabile. Il parametro rng=0 rende riproducibile la costruzione dei pesi.
La S3 vincolata stima le derivate ai bordi dai primi/ultimi tre campioni visibili. Non usa velocità ricavate dai punti nascosti.
S1/S2 usano make_interp_spline, con il vincolo iniziale originale per S2; le cubiche usano CubicSpline. Floater–Hormann usa la classe SciPy ufficiale con parametro d=3.

## Risultati sui video, 8 nodi

| Metodo | Gap | ADE (px) | RMS (px) | Fit mediano (ms) | Fallimenti |
|---|---:|---:|---:|---:|---:|
| Lagrange baricentrico | 3 | 0.4638 | 0.6992 | 0.2656 | 0 |
| Lagrange baricentrico | 6 | 1.1704 | 2.0077 | 0.2668 | 0 |
| Lagrange baricentrico | 12 | 3.9302 | 9.8680 | 0.2682 | 0 |
| Lagrange baricentrico | 24 | 15.9562 | 27.6547 | 0.2687 | 0 |
| Lagrange baricentrico | 48 | 100.6058 | 202.0586 | 0.2726 | 0 |
| Lagrange baricentrico | 72 | 248.5746 | 527.7697 | 0.2717 | 0 |
| Lagrange baricentrico | 120 | 975.9780 | 2145.4382 | 0.2737 | 0 |
| Lagrange baricentrico | 240 | 5363.7152 | 9155.5031 | 0.2859 | 0 |
| Newton | 3 | 0.4638 | 0.6992 | 0.1959 | 0 |
| Newton | 6 | 1.1704 | 2.0077 | 0.1966 | 0 |
| Newton | 12 | 3.9302 | 9.8680 | 0.1959 | 0 |
| Newton | 24 | 15.9562 | 27.6547 | 0.1974 | 0 |
| Newton | 48 | 100.6058 | 202.0586 | 0.2000 | 0 |
| Newton | 72 | 248.5746 | 527.7697 | 0.2007 | 0 |
| Newton | 120 | 975.9780 | 2145.4382 | 0.2006 | 0 |
| Newton | 240 | 5363.7152 | 9155.5031 | 0.2013 | 0 |
| Razionale FH (est.) | 3 | 0.7388 | 1.1212 | 0.4365 | 0 |
| Razionale FH (est.) | 6 | 2.2158 | 3.6696 | 0.4365 | 0 |
| Razionale FH (est.) | 12 | 8.9385 | 25.5998 | 0.4384 | 0 |
| Razionale FH (est.) | 24 | 39.4006 | 72.3736 | 0.4389 | 0 |
| Razionale FH (est.) | 48 | 258.6886 | 547.9719 | 0.4426 | 0 |
| Razionale FH (est.) | 72 | 646.3614 | 1466.5718 | 0.4472 | 0 |
| Razionale FH (est.) | 120 | 2583.1154 | 5994.2933 | 0.4549 | 0 |
| Razionale FH (est.) | 240 | 14289.1627 | 25897.6324 | 0.4606 | 0 |
| S1 lineare | 3 | 0.3236 | 0.5857 | 0.1199 | 0 |
| S1 lineare | 6 | 0.5601 | 1.3679 | 0.1201 | 0 |
| S1 lineare | 12 | 0.7657 | 1.7336 | 0.1200 | 0 |
| S1 lineare | 24 | 1.4955 | 3.7971 | 0.1198 | 0 |
| S1 lineare | 48 | 3.5300 | 9.9167 | 0.1196 | 0 |
| S1 lineare | 72 | 3.5188 | 9.5432 | 0.1199 | 0 |
| S1 lineare | 120 | 6.6529 | 18.7976 | 0.1205 | 0 |
| S1 lineare | 240 | 8.5124 | 27.3515 | 0.1206 | 0 |
| S2 (estensione) | 3 | 0.8377 | 1.2640 | 0.2279 | 0 |
| S2 (estensione) | 6 | 1.4702 | 2.4958 | 0.2276 | 0 |
| S2 (estensione) | 12 | 2.2292 | 3.7126 | 0.2293 | 0 |
| S2 (estensione) | 24 | 3.7638 | 6.0420 | 0.2293 | 0 |
| S2 (estensione) | 48 | 8.3894 | 18.1186 | 0.2346 | 0 |
| S2 (estensione) | 72 | 9.4530 | 17.3675 | 0.2363 | 0 |
| S2 (estensione) | 120 | 15.2416 | 36.0548 | 0.2383 | 0 |
| S2 (estensione) | 240 | 19.7819 | 34.0351 | 0.2460 | 0 |
| S3 vincolata | 3 | 0.3510 | 0.5274 | 0.8045 | 0 |
| S3 vincolata | 6 | 0.6504 | 1.3194 | 0.8060 | 0 |
| S3 vincolata | 12 | 0.9728 | 1.5944 | 0.8084 | 0 |
| S3 vincolata | 24 | 1.5938 | 2.6949 | 0.8090 | 0 |
| S3 vincolata | 48 | 3.5879 | 8.5728 | 0.8151 | 0 |
| S3 vincolata | 72 | 3.5258 | 5.5766 | 0.8195 | 0 |
| S3 vincolata | 120 | 6.4438 | 15.7256 | 0.8229 | 0 |
| S3 vincolata | 240 | 7.5084 | 11.9057 | 0.8251 | 0 |
| S3 naturale | 3 | 0.3511 | 0.5274 | 0.3822 | 0 |
| S3 naturale | 6 | 0.6502 | 1.3195 | 0.3820 | 0 |
| S3 naturale | 12 | 0.9719 | 1.5925 | 0.3847 | 0 |
| S3 naturale | 24 | 1.5922 | 2.6930 | 0.3852 | 0 |
| S3 naturale | 48 | 3.5798 | 8.5506 | 0.3881 | 0 |
| S3 naturale | 72 | 3.5237 | 5.5750 | 0.3905 | 0 |
| S3 naturale | 120 | 6.4275 | 15.7011 | 0.3963 | 0 |
| S3 naturale | 240 | 7.4947 | 11.9022 | 0.4014 | 0 |
| Vandermonde | 3 | 0.4638 | 0.6992 | 0.0950 | 0 |
| Vandermonde | 6 | 1.1704 | 2.0077 | 0.0951 | 0 |
| Vandermonde | 12 | 3.9302 | 9.8680 | 0.0955 | 0 |
| Vandermonde | 24 | 15.9562 | 27.6547 | 0.0965 | 0 |
| Vandermonde | 48 | 100.6058 | 202.0586 | 0.0975 | 0 |
| Vandermonde | 72 | 248.5746 | 527.7697 | 0.0985 | 0 |
| Vandermonde | 120 | 975.9780 | 2145.4382 | 0.0985 | 0 |
| Vandermonde | 240 | 5363.7152 | 9155.5031 | 0.1011 | 0 |

I tempi sono misure descrittive di singoli fit, aggregate su molte prove; includono le due coordinate. Il calcolo del condizionamento è escluso dall'intervallo cronometrato.
Il condizionamento esportato si riferisce alla matrice monomiale sul tempo normalizzato. Si misura anche quanto le stime escono dal rettangolo dei nodi visibili.

![Confronto](assets/course_comparison.png)

## Equivalenza delle formulazioni polinomiali

- Vandermonde / lagrange: 70476 punti confrontati, differenza euclidea massima **4.076e-06 pixel**.
- Vandermonde / newton: 70476 punti confrontati, differenza euclidea massima **2.904e-05 pixel**.

Con gli stessi nodi i tre metodi rappresentano lo stesso polinomio. Le oscillazioni rispetto al riferimento non si risolvono semplicemente passando da una formulazione all'altra.

## Esperimenti dedicati

- **Chebyshev/Runge:** gradi 4, 8, 12, 16, 24 e 32; n+1 nodi equispaziati o radici esatte di Chebyshev. Valutazione matematica su [-1,1], comprese le piccole fasce esterne alle radici; nessun accesso ai dati video nascosti.
- **Periodicità:** traiettoria analitica chiusa con periodo noto; S3 periodica e interpolazione trigonometrica confrontate con S1 e S3 naturale. Per i campioni mancanti si risolve il sistema trigonometrico, non si applica direttamente una FFT alla griglia incompleta.
- **Supporto:** 4, 6 e 8 osservazioni visibili sugli stessi punti nascosti. Per i polinomi corrispondono a gradi massimi 3, 5 e 7. Le maschere derivate mantengono l'esclusione globale dei campioni nascosti.

![Chebyshev](assets/chebyshev_runge.png)

![Periodicità](assets/periodic.png)

La trigonometrica può riprodurre quasi esattamente il segnale sintetico perché questo appartiene alla base scelta. Ciò non dimostra superiorità sui video di traffico non periodici.
Gli errori confrontano le ricostruzioni con le traiettorie salvate di YOLO/ByteTrack prima della mascheratura.
