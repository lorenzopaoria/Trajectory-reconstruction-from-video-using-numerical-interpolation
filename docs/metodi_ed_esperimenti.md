# Metodi ed esperimenti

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
