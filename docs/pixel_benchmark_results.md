# Confronto dei metodi del corso e clip dei passaggi

- 8 metodi nel benchmark stradale, 2224 gap, 17792 valutazioni.
- Fallimenti numerici: 0; maschere salvate riutilizzate: False.
- 12 clip di passaggi, durata 6.40–8.01 s, codificate con libx264.
- Ogni clip: riferimento YOLO/ByteTrack rosso acceso, zoom fisso e un riquadro per interpolatore.
- Le clip sono illustrative e selezionate per movimento e distribuzione temporale, indipendentemente dagli errori. Le metriche coprono tutti i casi ammissibili dei video completi.

**[Apri l'indice delle clip](../reports/generated/course/clips/INDEX.md)**

## Metodi

Vandermonde (sistema monomiale), Lagrange (formula diretta), Newton (differenze divise e Horner), S1, S3 naturale e S3 vincolata costituiscono il nucleo trattato nelle slide.
La S3 vincolata stima le derivate ai bordi dai primi/ultimi tre campioni visibili. Non usa velocità ricavate dai punti nascosti.
S2 è un'estensione dalla definizione generale di spline. La famiglia razionale è introdotta nelle slide; la specifica costruzione Floater–Hormann, parametro d=3, è un'estensione esterna esplicitamente indicata.

## Risultati sui video, 8 nodi

| Metodo | Gap | ADE (px) | RMS (px) | Fit mediano (ms) | Fallimenti |
|---|---:|---:|---:|---:|---:|
| Lagrange | 3 | 0.4638 | 0.6992 | 0.0890 | 0 |
| Lagrange | 6 | 1.1704 | 2.0077 | 0.0892 | 0 |
| Lagrange | 12 | 3.9302 | 9.8680 | 0.0894 | 0 |
| Lagrange | 24 | 15.9562 | 27.6547 | 0.0900 | 0 |
| Lagrange | 48 | 100.6058 | 202.0586 | 0.0900 | 0 |
| Lagrange | 72 | 248.5746 | 527.7697 | 0.0907 | 0 |
| Lagrange | 120 | 975.9780 | 2145.4382 | 0.0909 | 0 |
| Lagrange | 240 | 5363.7152 | 9155.5031 | 0.0920 | 0 |
| Newton | 3 | 0.4638 | 0.6992 | 0.0411 | 0 |
| Newton | 6 | 1.1704 | 2.0077 | 0.0413 | 0 |
| Newton | 12 | 3.9302 | 9.8680 | 0.0414 | 0 |
| Newton | 24 | 15.9562 | 27.6547 | 0.0415 | 0 |
| Newton | 48 | 100.6058 | 202.0586 | 0.0419 | 0 |
| Newton | 72 | 248.5746 | 527.7697 | 0.0421 | 0 |
| Newton | 120 | 975.9780 | 2145.4382 | 0.0423 | 0 |
| Newton | 240 | 5363.7152 | 9155.5031 | 0.0434 | 0 |
| Razionale FH (est.) | 3 | 0.7388 | 1.1212 | 0.1491 | 0 |
| Razionale FH (est.) | 6 | 2.2158 | 3.6696 | 0.1490 | 0 |
| Razionale FH (est.) | 12 | 8.9385 | 25.5998 | 0.1493 | 0 |
| Razionale FH (est.) | 24 | 39.4006 | 72.3736 | 0.1499 | 0 |
| Razionale FH (est.) | 48 | 258.6886 | 547.9719 | 0.1510 | 0 |
| Razionale FH (est.) | 72 | 646.3614 | 1466.5718 | 0.1515 | 0 |
| Razionale FH (est.) | 120 | 2583.1154 | 5994.2933 | 0.1519 | 0 |
| Razionale FH (est.) | 240 | 14289.1627 | 25897.6324 | 0.1554 | 0 |
| S1 lineare | 3 | 0.3236 | 0.5857 | 0.0713 | 0 |
| S1 lineare | 6 | 0.5601 | 1.3679 | 0.0712 | 0 |
| S1 lineare | 12 | 0.7657 | 1.7336 | 0.0714 | 0 |
| S1 lineare | 24 | 1.4955 | 3.7971 | 0.0714 | 0 |
| S1 lineare | 48 | 3.5300 | 9.9167 | 0.0719 | 0 |
| S1 lineare | 72 | 3.5188 | 9.5432 | 0.0716 | 0 |
| S1 lineare | 120 | 6.6529 | 18.7976 | 0.0719 | 0 |
| S1 lineare | 240 | 8.5124 | 27.3515 | 0.0727 | 0 |
| S2 (estensione) | 3 | 0.8377 | 1.2640 | 0.0579 | 0 |
| S2 (estensione) | 6 | 1.4702 | 2.4958 | 0.0582 | 0 |
| S2 (estensione) | 12 | 2.2292 | 3.7126 | 0.0584 | 0 |
| S2 (estensione) | 24 | 3.7638 | 6.0420 | 0.0587 | 0 |
| S2 (estensione) | 48 | 8.3894 | 18.1186 | 0.0589 | 0 |
| S2 (estensione) | 72 | 9.4530 | 17.3675 | 0.0597 | 0 |
| S2 (estensione) | 120 | 15.2416 | 36.0548 | 0.0599 | 0 |
| S2 (estensione) | 240 | 19.7819 | 34.0351 | 0.0620 | 0 |
| S3 vincolata | 3 | 0.3510 | 0.5274 | 0.4570 | 0 |
| S3 vincolata | 6 | 0.6504 | 1.3194 | 0.4587 | 0 |
| S3 vincolata | 12 | 0.9728 | 1.5944 | 0.4604 | 0 |
| S3 vincolata | 24 | 1.5938 | 2.6949 | 0.4631 | 0 |
| S3 vincolata | 48 | 3.5879 | 8.5728 | 0.4652 | 0 |
| S3 vincolata | 72 | 3.5258 | 5.5766 | 0.4689 | 0 |
| S3 vincolata | 120 | 6.4438 | 15.7256 | 0.4746 | 0 |
| S3 vincolata | 240 | 7.5084 | 11.9057 | 0.4829 | 0 |
| S3 naturale | 3 | 0.3511 | 0.5274 | 0.2161 | 0 |
| S3 naturale | 6 | 0.6502 | 1.3195 | 0.2167 | 0 |
| S3 naturale | 12 | 0.9719 | 1.5925 | 0.2178 | 0 |
| S3 naturale | 24 | 1.5922 | 2.6930 | 0.2190 | 0 |
| S3 naturale | 48 | 3.5798 | 8.5506 | 0.2212 | 0 |
| S3 naturale | 72 | 3.5237 | 5.5750 | 0.2229 | 0 |
| S3 naturale | 120 | 6.4275 | 15.7011 | 0.2251 | 0 |
| S3 naturale | 240 | 7.4947 | 11.9022 | 0.2351 | 0 |
| Vandermonde | 3 | 0.4638 | 0.6992 | 0.0530 | 0 |
| Vandermonde | 6 | 1.1704 | 2.0077 | 0.0531 | 0 |
| Vandermonde | 12 | 3.9302 | 9.8680 | 0.0536 | 0 |
| Vandermonde | 24 | 15.9562 | 27.6547 | 0.0537 | 0 |
| Vandermonde | 48 | 100.6058 | 202.0586 | 0.0542 | 0 |
| Vandermonde | 72 | 248.5746 | 527.7697 | 0.0545 | 0 |
| Vandermonde | 120 | 975.9780 | 2145.4382 | 0.0548 | 0 |
| Vandermonde | 240 | 5363.7152 | 9155.5031 | 0.0578 | 0 |

I tempi sono misure descrittive di singoli fit, aggregate su molte prove; includono le due coordinate. Il calcolo del condizionamento è escluso dall'intervallo cronometrato.
Il condizionamento esportato si riferisce alla matrice monomiale sul tempo normalizzato. Si misura anche quanto le stime escono dal rettangolo dei nodi visibili.

![Confronto](assets/course_comparison.png)

## Equivalenza delle formulazioni polinomiali

- Vandermonde / lagrange: 70476 punti confrontati, differenza euclidea massima **4.081e-06 pixel**.
- Vandermonde / newton: 70476 punti confrontati, differenza euclidea massima **4.081e-06 pixel**.

Con gli stessi nodi i tre metodi rappresentano lo stesso polinomio. Le oscillazioni rispetto al riferimento non si risolvono semplicemente passando da una formulazione all'altra.

## Esperimenti dedicati

- **Chebyshev/Runge:** gradi 4, 8, 12, 16, 24 e 32; n+1 nodi equispaziati o radici esatte di Chebyshev. Valutazione matematica su [-1,1], comprese le piccole fasce esterne alle radici; nessun accesso ai dati video nascosti.
- **Periodicità:** traiettoria analitica chiusa con periodo noto; S3 periodica e interpolazione trigonometrica confrontate con S1 e S3 naturale. Per i campioni mancanti si risolve il sistema trigonometrico, non si applica direttamente una FFT alla griglia incompleta.
- **Supporto:** 4, 6 e 8 osservazioni visibili sugli stessi punti nascosti. Per i polinomi corrispondono a gradi massimi 3, 5 e 7. Le maschere derivate mantengono l'esclusione globale dei campioni nascosti.

![Chebyshev](assets/chebyshev_runge.png)

![Periodicità](assets/periodic.png)

La trigonometrica può riprodurre quasi esattamente il segnale sintetico perché questo appartiene alla base scelta. Ciò non dimostra superiorità sui video di traffico non periodici.
Gli errori confrontano le ricostruzioni con le traiettorie salvate di YOLO/ByteTrack prima della mascheratura.
