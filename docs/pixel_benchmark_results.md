# Confronto dei metodi del corso e clip dei passaggi

- 8 metodi nel benchmark stradale, 2224 gap, 17792 valutazioni.
- Fallimenti numerici: 0; maschere salvate riutilizzate: True.
- 12 clip di passaggi, durata 6.40–8.01 s, codificate con libx264.
- Ogni clip: riferimento YOLO/ByteTrack rosso acceso, zoom fisso e un riquadro per interpolatore.
- Le clip sono illustrative e selezionate per movimento e distribuzione temporale, indipendentemente dagli errori. Le metriche coprono tutti i casi ammissibili dei video completi.

**[Indice delle clip](../reports/generated/course/clips/INDEX.md)**

## Metodi

Vandermonde usa il sistema monomiale NumPy; Lagrange usa la forma baricentrica SciPy; Newton usa KroghInterpolator con nodi distinti. Le tre rappresentazioni descrivono lo stesso polinomio.
Per Lagrange si preferisce BarycentricInterpolator alla funzione scipy.interpolate.lagrange, che la documentazione segnala come meno stabile. Il parametro rng=0 rende riproducibile la costruzione dei pesi.
La S3 vincolata stima le derivate ai bordi dai primi/ultimi tre campioni visibili.
S1/S2 usano make_interp_spline, con derivata seconda iniziale nulla per S2; le cubiche usano CubicSpline. Floater–Hormann usa la classe SciPy ufficiale con parametro d=3.

## Risultati sui video, 8 nodi

| Metodo | Gap | ADE (px) | RMS (px) | Fit mediano (ms) | Fallimenti |
|---|---:|---:|---:|---:|---:|
| Lagrange baricentrico | 3 | 0.4638 | 0.6992 | 0.2518 | 0 |
| Lagrange baricentrico | 6 | 1.1704 | 2.0077 | 0.2538 | 0 |
| Lagrange baricentrico | 12 | 3.9302 | 9.8680 | 0.2541 | 0 |
| Lagrange baricentrico | 24 | 15.9562 | 27.6547 | 0.2554 | 0 |
| Lagrange baricentrico | 48 | 100.6058 | 202.0586 | 0.2571 | 0 |
| Lagrange baricentrico | 72 | 248.5746 | 527.7697 | 0.2568 | 0 |
| Lagrange baricentrico | 120 | 975.9780 | 2145.4382 | 0.2631 | 0 |
| Lagrange baricentrico | 240 | 5363.7152 | 9155.5031 | 0.2660 | 0 |
| Newton | 3 | 0.4638 | 0.6992 | 0.1929 | 0 |
| Newton | 6 | 1.1704 | 2.0077 | 0.1936 | 0 |
| Newton | 12 | 3.9302 | 9.8680 | 0.1945 | 0 |
| Newton | 24 | 15.9562 | 27.6547 | 0.1945 | 0 |
| Newton | 48 | 100.6058 | 202.0586 | 0.1951 | 0 |
| Newton | 72 | 248.5746 | 527.7697 | 0.1955 | 0 |
| Newton | 120 | 975.9780 | 2145.4382 | 0.1985 | 0 |
| Newton | 240 | 5363.7152 | 9155.5031 | 0.1990 | 0 |
| Razionale FH (est.) | 3 | 0.7388 | 1.1212 | 0.4277 | 0 |
| Razionale FH (est.) | 6 | 2.2158 | 3.6696 | 0.4282 | 0 |
| Razionale FH (est.) | 12 | 8.9385 | 25.5998 | 0.4298 | 0 |
| Razionale FH (est.) | 24 | 39.4006 | 72.3736 | 0.4310 | 0 |
| Razionale FH (est.) | 48 | 258.6886 | 547.9719 | 0.4339 | 0 |
| Razionale FH (est.) | 72 | 646.3614 | 1466.5718 | 0.4339 | 0 |
| Razionale FH (est.) | 120 | 2583.1154 | 5994.2933 | 0.4387 | 0 |
| Razionale FH (est.) | 240 | 14289.1627 | 25897.6324 | 0.4461 | 0 |
| S1 lineare | 3 | 0.3236 | 0.5857 | 0.1164 | 0 |
| S1 lineare | 6 | 0.5601 | 1.3679 | 0.1168 | 0 |
| S1 lineare | 12 | 0.7657 | 1.7336 | 0.1168 | 0 |
| S1 lineare | 24 | 1.4955 | 3.7971 | 0.1168 | 0 |
| S1 lineare | 48 | 3.5300 | 9.9167 | 0.1168 | 0 |
| S1 lineare | 72 | 3.5188 | 9.5432 | 0.1167 | 0 |
| S1 lineare | 120 | 6.6529 | 18.7976 | 0.1174 | 0 |
| S1 lineare | 240 | 8.5124 | 27.3515 | 0.1165 | 0 |
| S2 (estensione) | 3 | 0.8377 | 1.2640 | 0.2212 | 0 |
| S2 (estensione) | 6 | 1.4702 | 2.4958 | 0.2219 | 0 |
| S2 (estensione) | 12 | 2.2292 | 3.7126 | 0.2224 | 0 |
| S2 (estensione) | 24 | 3.7638 | 6.0420 | 0.2245 | 0 |
| S2 (estensione) | 48 | 8.3894 | 18.1186 | 0.2249 | 0 |
| S2 (estensione) | 72 | 9.4530 | 17.3675 | 0.2257 | 0 |
| S2 (estensione) | 120 | 15.2416 | 36.0548 | 0.2290 | 0 |
| S2 (estensione) | 240 | 19.7819 | 34.0351 | 0.2364 | 0 |
| S3 vincolata | 3 | 0.3510 | 0.5274 | 0.7906 | 0 |
| S3 vincolata | 6 | 0.6504 | 1.3194 | 0.7926 | 0 |
| S3 vincolata | 12 | 0.9728 | 1.5944 | 0.7980 | 0 |
| S3 vincolata | 24 | 1.5938 | 2.6949 | 0.7972 | 0 |
| S3 vincolata | 48 | 3.5879 | 8.5728 | 0.8012 | 0 |
| S3 vincolata | 72 | 3.5258 | 5.5766 | 0.8032 | 0 |
| S3 vincolata | 120 | 6.4438 | 15.7256 | 0.8095 | 0 |
| S3 vincolata | 240 | 7.5084 | 11.9057 | 0.8203 | 0 |
| S3 naturale | 3 | 0.3511 | 0.5274 | 0.3744 | 0 |
| S3 naturale | 6 | 0.6502 | 1.3195 | 0.3751 | 0 |
| S3 naturale | 12 | 0.9719 | 1.5925 | 0.3758 | 0 |
| S3 naturale | 24 | 1.5922 | 2.6930 | 0.3778 | 0 |
| S3 naturale | 48 | 3.5798 | 8.5506 | 0.3787 | 0 |
| S3 naturale | 72 | 3.5237 | 5.5750 | 0.3805 | 0 |
| S3 naturale | 120 | 6.4275 | 15.7011 | 0.3852 | 0 |
| S3 naturale | 240 | 7.4947 | 11.9022 | 0.3887 | 0 |
| Vandermonde | 3 | 0.4638 | 0.6992 | 0.0923 | 0 |
| Vandermonde | 6 | 1.1704 | 2.0077 | 0.0931 | 0 |
| Vandermonde | 12 | 3.9302 | 9.8680 | 0.0931 | 0 |
| Vandermonde | 24 | 15.9562 | 27.6547 | 0.0937 | 0 |
| Vandermonde | 48 | 100.6058 | 202.0586 | 0.0943 | 0 |
| Vandermonde | 72 | 248.5746 | 527.7697 | 0.0953 | 0 |
| Vandermonde | 120 | 975.9780 | 2145.4382 | 0.0963 | 0 |
| Vandermonde | 240 | 5363.7152 | 9155.5031 | 0.0976 | 0 |

I tempi sono misure descrittive di singoli fit, aggregate su molte prove; includono le due coordinate. Il calcolo del condizionamento è escluso dall'intervallo cronometrato.
Il condizionamento esportato si riferisce alla matrice monomiale sul tempo normalizzato. Si misura anche quanto le stime escono dal rettangolo dei nodi visibili.

![Confronto](assets/course_comparison.png)

## Equivalenza delle formulazioni polinomiali

- Vandermonde / lagrange: 70476 punti confrontati, differenza euclidea massima **4.076e-06 pixel**.
- Vandermonde / newton: 70476 punti confrontati, differenza euclidea massima **2.904e-05 pixel**.

Con gli stessi nodi i tre metodi rappresentano lo stesso polinomio. Le oscillazioni rispetto al riferimento non si risolvono semplicemente passando da una formulazione all'altra.

## Studio del numero di nodi

- **Supporto:** 4, 6 e 8 osservazioni visibili sugli stessi punti nascosti. Per i polinomi corrispondono a gradi massimi 3, 5 e 7. Le maschere derivate mantengono l'esclusione globale dei campioni nascosti.

Gli errori confrontano le ricostruzioni con le traiettorie salvate di YOLO/ByteTrack prima della mascheratura.
