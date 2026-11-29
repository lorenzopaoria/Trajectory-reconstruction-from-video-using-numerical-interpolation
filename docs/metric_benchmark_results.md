# Piano stradale calibrato: primo confronto metrico

Gap validi: **140/2224**; esclusi: 2084.
Il dominio valido copre una parte dei filmati, non tutta l'immagine. Le osservazioni esterne sono escluse.
La baseline in pixel usa gli stessi gap ammessi dal confronto in metri.

## Calibrazioni

| Scena | Punti | Inlier | RMS del fit (m) | Osservazioni valide |
|---|---:|---:|---:|---:|
| urban_sherbrooke | 7 | 6 | 0.280155 | 2185 / 40274 |
| urban_rene | 4 | 4 | 1.58276e-14 | 7356 / 220970 |

La trasformazione è utilizzata soltanto all'interno della zona calibrata.

![Copertura](assets/calibration_coverage.png)

![Confronto](assets/metric_comparison.png)

## Risultati metrici

| Metodo | Gap | ADE (m) | RMS (m) |
|---|---:|---:|---:|
| Lagrange baricentrico | 3 | 0.06739 | 0.09273 |
| Lagrange baricentrico | 6 | 0.19534 | 0.29439 |
| Lagrange baricentrico | 12 | 0.41659 | 0.59979 |
| Lagrange baricentrico | 24 | 2.60157 | 4.41926 |
| Lagrange baricentrico | 48 | 16.76787 | 29.26999 |
| Lagrange baricentrico | 72 | 25.01192 | 39.19827 |
| Lagrange baricentrico | 120 | 41.30099 | 63.70208 |
| Lagrange baricentrico | 240 | 130.04610 | 165.56652 |
| Newton | 3 | 0.06739 | 0.09273 |
| Newton | 6 | 0.19534 | 0.29439 |
| Newton | 12 | 0.41659 | 0.59979 |
| Newton | 24 | 2.60157 | 4.41926 |
| Newton | 48 | 16.76787 | 29.26999 |
| Newton | 72 | 25.01192 | 39.19827 |
| Newton | 120 | 41.30099 | 63.70208 |
| Newton | 240 | 130.04610 | 165.56652 |
| Razionale FH (est.) | 3 | 0.10605 | 0.14282 |
| Razionale FH (est.) | 6 | 0.37774 | 0.55974 |
| Razionale FH (est.) | 12 | 0.91949 | 1.41899 |
| Razionale FH (est.) | 24 | 6.07667 | 11.25311 |
| Razionale FH (est.) | 48 | 44.19940 | 83.81875 |
| Razionale FH (est.) | 72 | 64.15334 | 108.11966 |
| Razionale FH (est.) | 120 | 111.10566 | 181.30037 |
| Razionale FH (est.) | 240 | 333.85517 | 449.59994 |
| S1 lineare | 3 | 0.04187 | 0.06392 |
| S1 lineare | 6 | 0.08137 | 0.13557 |
| S1 lineare | 12 | 0.10723 | 0.16550 |
| S1 lineare | 24 | 0.13861 | 0.20720 |
| S1 lineare | 48 | 0.14587 | 0.23392 |
| S1 lineare | 72 | 0.33296 | 0.71474 |
| S1 lineare | 120 | 0.10971 | 0.17648 |
| S1 lineare | 240 | 0.16815 | 0.24816 |
| S2 (estensione) | 3 | 0.12554 | 0.16389 |
| S2 (estensione) | 6 | 0.25500 | 0.38607 |
| S2 (estensione) | 12 | 0.23548 | 0.29678 |
| S2 (estensione) | 24 | 0.55918 | 0.79088 |
| S2 (estensione) | 48 | 0.95389 | 1.48295 |
| S2 (estensione) | 72 | 0.69744 | 0.91095 |
| S2 (estensione) | 120 | 0.52943 | 0.92379 |
| S2 (estensione) | 240 | 1.13412 | 1.26306 |
| S3 vincolata | 3 | 0.05169 | 0.07592 |
| S3 vincolata | 6 | 0.10451 | 0.15839 |
| S3 vincolata | 12 | 0.12323 | 0.15522 |
| S3 vincolata | 24 | 0.27614 | 0.44935 |
| S3 vincolata | 48 | 0.28956 | 0.44148 |
| S3 vincolata | 72 | 0.41720 | 0.55621 |
| S3 vincolata | 120 | 0.25860 | 0.36912 |
| S3 vincolata | 240 | 0.36380 | 0.41535 |
| S3 naturale | 3 | 0.05165 | 0.07582 |
| S3 naturale | 6 | 0.10441 | 0.15823 |
| S3 naturale | 12 | 0.12305 | 0.15502 |
| S3 naturale | 24 | 0.27601 | 0.44980 |
| S3 naturale | 48 | 0.29044 | 0.44422 |
| S3 naturale | 72 | 0.41630 | 0.55517 |
| S3 naturale | 120 | 0.25782 | 0.36705 |
| S3 naturale | 240 | 0.36159 | 0.41257 |
| Vandermonde | 3 | 0.06739 | 0.09273 |
| Vandermonde | 6 | 0.19534 | 0.29439 |
| Vandermonde | 12 | 0.41659 | 0.59979 |
| Vandermonde | 24 | 2.60157 | 4.41926 |
| Vandermonde | 48 | 16.76787 | 29.26999 |
| Vandermonde | 72 | 25.01192 | 39.19827 |
| Vandermonde | 120 | 41.30099 | 63.70208 |
| Vandermonde | 240 | 130.04610 | 165.56652 |

Gli errori confrontano le posizioni ricostruite con le osservazioni salvate sul piano stradale.
