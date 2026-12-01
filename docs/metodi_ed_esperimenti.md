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
| S1 e S3 | 35–41 | Interpolazione a tratti e condizioni al bordo |
| Famiglia razionale | 4 | Approfondimento Floater–Hormann |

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
- S3: `CubicSpline` con condizioni naturale o vincolata.

## Esperimenti

1. **Video:** stessi campioni nascosti e stessi otto nodi per tutti i metodi.
2. **Supporti:** 4/6/8 nodi sugli stessi gap; grado massimo dei polinomi 3/5/7.
3. **Metri:** stessi algoritmi dopo la trasformazione nel piano stradale.

I tempi del video non vengono modificati.
