# Codici Python riportati nella relazione

Ogni file contiene la funzione essenziale mostrata sotto il rispettivo metodo.
Le otto funzioni chiamano le stesse API NumPy/SciPy di `src/interpolation.py`.

Lagrange usa `BarycentricInterpolator` (lo stesso polinomio, valutato in
forma più stabile), Newton `KroghInterpolator` con nodi distinti e
Floater–Hormann la classe SciPy ufficiale. S2 conserva il vincolo
iniziale tramite `bc_type=([(2, 0.0)], None)`. Non sono copie manuali
dei relativi algoritmi di libreria.

Per i metodi video, `x` contiene i tempi visibili normalizzati, `y` una
coordinata delle osservazioni e `xq` i tempi da ricostruire, normalizzati
nello stesso intervallo. Tutti sono array NumPy monodimensionali; i nodi
sono ordinati, distinti e i tempi da ricostruire sono interni al supporto.
Ogni funzione restituisce la coordinata ricostruita.

I file sono verificati da `tests/test_report_snippets.py` contro le
implementazioni del progetto. I controlli generali degli input restano
nel modulo principale, per mantenere brevi gli estratti didattici.
