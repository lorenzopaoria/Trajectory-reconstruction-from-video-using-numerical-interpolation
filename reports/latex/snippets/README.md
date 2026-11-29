# Codici Python riportati nella relazione

Ogni file contiene la funzione essenziale mostrata sotto il rispettivo metodo.
Le funzioni chiamano le stesse API NumPy/SciPy di `src/interpolation.py`;
il test di Chebyshev riprende `src/course_experiments.py`.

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

La trigonometrica usa invece tempi fisici, periodo `T` e origine `t0`;
non riceve l'estremo finale duplicato. La spline periodica richiede valori
uguali ai due estremi di un periodo. Chebyshev è uno studio sintetico sulla
funzione di Runge e non modifica i tempi osservati nei video.

I file sono verificati da `tests/test_report_snippets.py` contro le
implementazioni del progetto. I controlli generali degli input restano
nel modulo principale, per mantenere brevi gli estratti didattici.
