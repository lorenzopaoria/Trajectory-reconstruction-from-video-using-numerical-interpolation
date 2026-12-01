# Relazione

La relazione presenta obiettivo, interpolatori, confronto sui video, studio
del numero di nodi, confronto in metri e conclusioni.
Le tabelle sono generate dai CSV del benchmark.
Ogni metodo è accompagnato dal proprio codice Python essenziale, disponibile
anche nei file di `snippets/` e verificato rispetto all'implementazione del progetto.
Lagrange è valutato in forma baricentrica con SciPy; non si usa la funzione
`scipy.interpolate.lagrange`, meno stabile numericamente.
Il testo chiarisce cosa sono i nodi e perché le tre formulazioni
polinomiali producono praticamente la stessa curva.

```bash
python reports/latex/build_report.py
```

Il comando aggiorna `relazione_progetto.pdf` nella radice e prepara i sorgenti.
Tectonic o pdfLaTeX sono necessari soltanto per compilare il PDF.
Le cartelle `generated/`, `figures/` e `snippets/`, insieme al file `.tex`,
contengono i sorgenti della relazione, compilabili anche su Overleaf.
`--output-directory` consente una compilazione separata.
