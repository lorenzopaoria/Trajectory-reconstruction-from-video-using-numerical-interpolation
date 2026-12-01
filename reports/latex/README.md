# Relazione

La relazione tratta obiettivo, interpolatori, confronto sui video, esperimenti
sui nodi, confronto in metri e una sezione autonoma **Conclusioni**.
Le tabelle sono generate dai CSV, non ricopiate a mano.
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
costituiscono i sorgenti autonomi da caricare anche su Overleaf. Non vengono creati archivi.
`--output-directory` consente una compilazione separata.
