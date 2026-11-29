"""Build readable report tables and conclusions from the saved position results."""

import argparse
import ast
from pathlib import Path

from .common import read_csv, read_json, sha256_file, write_json

ROOT = Path(__file__).resolve().parents[1]
LABELS = {"s1": "S1", "s3_natural": "S3 naturale", "s3_clamped": "S3 vincolata",
          "vandermonde": "Vandermonde / Lagrange / Newton", "s2": "S2", "rational_fh": "Floater--Hormann"}
ORDER = tuple(LABELS)


def collect(root=ROOT):
    root = Path(root)
    base = root / "data/urbantracker"
    run = read_json(base / "results/course/run.json")
    manifest = read_json(base / "masks/full_video.json")
    if sha256_file(base / "masks/full_video.json") != run["mask_sha256"]:
        raise ValueError("Published masks do not match the pixel run")
    for name, digest in run["source_sha256"].items():
        if sha256_file(root / name) != digest:
            raise ValueError(f"Changed benchmark input: {name}")
    for name, digest in run["code_sha256"].items():
        if sha256_file(root / "src" / name) != digest:
            raise ValueError(f"Changed interpolation code: {name}; rerun the benchmark")
    ground_run = read_json(base / "results/ground/run.json")
    metric_masks = read_json(base / "results/ground/metric_masks.json")
    if metric_masks["original_mask_sha256"] != run["mask_sha256"]:
        raise ValueError("Metric results refer to different masks")
    if ground_run["base_gap_count"] != len(manifest["masks"]):
        raise ValueError("Metric and pixel gap counts disagree")
    if ground_run["valid_gap_count"] != len(metric_masks["masks"]):
        raise ValueError("Metric subset count is inconsistent")
    scenes = []
    for p in sorted((base / "tracks").glob("*/tracking_metadata.json")):
        track = read_json(p)
        projection = read_json(base / "georeferenced" / p.parent.name / "projection.json")
        scenes.append({"id": p.parent.name, "frames": track["processed_frames"],
                       "observations": track["observations"], "valid_observations": projection["valid_observations"],
                       "device": track["device"], "half": track["half"]})
    clips = read_json(root / "reports/generated/course/clips/manifest.json")
    pixel = read_csv(base / "results/course/summary.csv")
    ground = read_csv(base / "results/ground/summary.csv")
    tests = sum(isinstance(n, ast.FunctionDef) and n.name.startswith("test_")
                for p in (root / "tests").glob("test_*.py") for n in ast.walk(ast.parse(p.read_text())))
    facts = {"pixel_gaps": len(manifest["masks"]),
             "hidden_points": sum(len(m["hidden_indices"]) for m in manifest["masks"]),
             "methods": len(run["config"]["methods"]), "evaluations": run["evaluations"],
             "failed_evaluations": run["failed_evaluations"], "metric_gaps": ground_run["valid_gap_count"],
             "excluded_metric_gaps": ground_run["excluded_gap_count"], "scenes": scenes,
             "clip_count": len(clips), "clip_frames": sum(c["encoded_frames"] for c in clips),
             "clip_encoders": sorted({c["encoder"] for c in clips}), "declared_tests": tests,
             "gap_sizes": run["config"]["gap_sizes"], "pixel_mask_sha256": run["mask_sha256"],
             "pixel_run_python": run["python"], "pixel_run_versions": run["versions"]}
    facts["predicted_positions"] = facts["hidden_points"] * facts["methods"]
    facts["gap_counts"] = {str(g): sum(m["gap_size"] == g for m in manifest["masks"]) for g in facts["gap_sizes"]}
    facts["metric_gap_counts"] = {str(g): sum(m["gap_size"] == g for m in metric_masks["masks"]) for g in facts["gap_sizes"]}
    return facts, pixel, ground


def table(caption, header, rows):
    return "\n".join([
        r"\begin{table}[htbp]\centering", "\\caption{" + caption + "}", r"\small",
        r"\sbox{\resulttable}{%", "\\begin{tabular}{l" + "r" * (len(header) - 1) + "}",
        r"\toprule", " & ".join(header) + r"\\", r"\midrule",
        *[" & ".join(str(v) for v in row) + r"\\" for row in rows],
        r"\bottomrule\end{tabular}}",
        r"\ifdim\wd\resulttable>\linewidth\resizebox{\linewidth}{!}{\usebox{\resulttable}}\else\usebox{\resulttable}\fi",
        r"\end{table}", "",
    ])


def number(value, places=4):
    return r"\num{" + f"{float(value):.{places}f}" + "}"


def position_results(root, facts, pixel):
    p = {(r["method"], int(r["gap_size"])): r for r in pixel}
    sizes = facts["gap_sizes"]
    parts = [r"\section{Risultati sui video}",
             f"Il confronto comprende \\num{{{facts['pixel_gaps']}}} gap e \\num{{{facts['hidden_points']}}} "
             f"posizioni nascoste. Gli otto algoritmi producono \\num{{{facts['evaluations']}}} valutazioni "
             "senza fallimenti numerici. Le tabelle riportano gli errori in pixel: un valore più basso indica una ricostruzione migliore.",
             "Vandermonde, Lagrange e Newton occupano una sola riga perché rappresentano lo stesso polinomio. "
             "Le differenze fra le loro valutazioni sono dovute agli arrotondamenti."]
    for field, name in [("micro_ade", "ADE"), ("micro_rms_position", "RMS")]:
        parts.append(table(f"{name} in pixel con otto nodi visibili. Le colonne indicano i frame nascosti.",
                           ["Metodo"] + list(map(str, sizes)),
                           [[LABELS[m]] + [number(p[m, s][field]) for s in sizes] for m in ORDER]))
    parts += [r"\subsection{Come leggere il confronto fra S1 e S3}",
              "Con un gap di 24 frame, S1 ha ADE " + number(p["s1", 24]["micro_ade"])
              + " contro " + number(p["s3_natural", 24]["micro_ade"])
              + " di S3 naturale: S1 sbaglia meno in media. Per RMS la situazione si inverte: "
              + number(p["s1", 24]["micro_rms_position"]) + " per S1 e "
              + number(p["s3_natural", 24]["micro_rms_position"])
              + " per S3. La cubica gestisce meglio gli scarti grandi, ai quali RMS assegna più peso.",
              "S1 unisce direttamente le osservazioni ai due lati del gap. Questo evita le oscillazioni "
              "che possono nascere stimando una curvatura da pochi dati rumorosi. S3 usa anche gli altri "
              "nodi e costruisce una curva più regolare: nei gap lunghi questa informazione può essere utile.",
              r"\begin{figure}[htbp]\centering\includegraphics[width=\linewidth]{course_comparison.png}",
              r"\caption{A sinistra l'errore al crescere del gap; a destra l'effetto del numero di nodi. "
              r"La scala verticale logaritmica permette di distinguere errori di grandezze molto diverse.}\end{figure}",
              "I polinomi globali peggiorano molto sui gap estesi. I nodi sono raccolti in due gruppi, "
              "prima e dopo la parte mancante: il polinomio può oscillare nell'intervallo centrale. "
              "Passare da Vandermonde a Newton non elimina questo comportamento, perché il polinomio è lo stesso.",
              r"\FloatBarrier"]
    return "\n\n".join(parts)


def complementary_experiments(root):
    folder = root / "reports/generated/course/experiments"
    support = read_csv(folder / "support_study.csv")
    rows = []
    for count in (4, 6, 8):
        rows.append([str(count)] + [number(next(r["micro_ade"] for r in support if r["method"] == m
                         and int(r["gap_size"]) == 24 and int(r["support_nodes"]) == count))
                         for m in ("s1", "newton", "s3_natural")])
    runge = read_csv(folder / "chebyshev_runge.csv")
    errors = {r["distribution"]: r["max_error"] for r in runge if r["degree"] == "32"}
    periodic = read_csv(folder / "periodic.csv")
    labels = {"s1": "S1", "s3_natural": "S3 naturale", "s3_periodic": "S3 periodica", "trigonometric": "Trigonometrica"}
    return "\n\n".join([
        r"\section{Esperimenti complementari}", r"\subsection{Quanti nodi conviene usare?}",
        "Il confronto viene ripetuto con 4, 6 e 8 osservazioni visibili, mantenendo gli stessi campioni nascosti. "
        "Per i polinomi il grado massimo passa rispettivamente da 3 a 5 e 7.",
        table("ADE in pixel sugli stessi gap di 24 frame, variando il numero di nodi.",
              ["Nodi", "S1", "Newton", "S3 naturale"], rows),
        "Il polinomio peggiora aumentando i nodi: interpolare più osservazioni rumorose non significa "
        "ricostruire meglio la parte mancante. S1 non cambia, perché nel gap usa soltanto le due "
        "osservazioni che lo delimitano. Con quattro nodi Newton è competitivo: il risultato negativo "
        "dei polinomi con otto nodi non vale per ogni scelta del supporto.",
        r"\subsection{Funzione di Runge e nodi di Chebyshev}",
        r"Si interpola $f(x)=1/(1+25x^2)$ su $[-1,1]$, usando prima nodi equispaziati e poi "
        r"le radici di Chebyshev $x_j=\cos((2j+1)\pi/(2(n+1)))$, con $j=0,\ldots,n$.",
        r"Il codice seguente genera i nodi e valuta il polinomio di Newton, usando la classe "
        r"\texttt{NewtonPolynomial} del progetto. \texttt{grid} è la griglia su $[-1,1]$ e \texttt{n} il grado.",
        r"\methodcode{4}{chebyshev}",
        "A grado 32, l'errore massimo sulla griglia di controllo vale circa "
        + number(errors["equispaced"], 2) + " sui nodi equispaziati e " + number(errors["chebyshev_roots"], 6)
        + " sui nodi di Chebyshev. La distribuzione dei nodi può quindi contare più dell'aumento del grado. "
        "Nel video, invece, i tempi sono fissati dai frame: questo esperimento serve a capire il fenomeno, non a spostare i dati delle auto.",
        r"\begin{figure}[htbp]\centering\includegraphics[width=.95\linewidth]{chebyshev_runge.png}",
        r"\caption{Con nodi equispaziati aumentare il grado può produrre oscillazioni; i nodi di Chebyshev le riducono.}\end{figure}",
        r"\subsection{Dati periodici}",
        r"Un ultimo test usa la traiettoria chiusa "
        r"$P(t)=(12\cos(2\pi t/T)+1.5\cos(4\pi t/T),8\sin(2\pi t/T))$, con $T=6$ s. "
        r"Si nascondono otto campioni e si confrontano spline e interpolazione trigonometrica.",
        table("Esempio periodico: ADE sui primi otto campioni nascosti, in unità del segnale sintetico.",
              ["Metodo", "ADE"], [[labels[r["method"]], r"\num{" + f"{float(r['ade']):.4g}" + "}"]
              for r in periodic if r["gap_start"] == "4"]),
        "La trigonometrica riproduce quasi esattamente questo segnale perché contiene proprio le armoniche "
        "della base scelta. La spline periodica impone invece una chiusura regolare. Il test mostra che "
        "il metodo deve essere adatto al tipo di dati: la periodicità non viene imposta ai passaggi stradali.",
        r"\FloatBarrier",
    ])


def metric_results(facts, ground):
    values = {(r["method"], int(r["gap_size"])): r for r in ground if r["kind"] == "object_ground"}
    cases = facts["metric_gap_counts"]["24"]
    return "\n\n".join([
        r"\clearpage\section{Confronto in metri}",
        "Per esprimere gli errori in metri, i punti dell'immagine vengono trasformati nel piano stradale "
        "con un'omografia. La trasformazione è ricavata da corrispondenze manuali tra immagine e strada, "
        "usando DLT normalizzato e SVD. Le coordinate ottenute sono Est e Nord.",
        "Si trasformano prima le osservazioni e poi si applicano gli stessi interpolatori. "
        f"Il confronto comprende {facts['metric_gaps']} gap per i quali tutti i punti necessari "
        "sono dentro la zona calibrata, mostrata in verde nella figura.",
        r"\begin{figure}[htbp]\centering\includegraphics[width=\linewidth]{calibration_coverage.png}",
        r"\caption{Le zone del piano stradale utilizzate per il confronto in metri.}\end{figure}",
        table(f"Errori in metri sui {cases} gap di 24 frame della zona calibrata.",
              ["Metodo", "ADE (m)", "RMS (m)"],
              [[LABELS[m], number(values[m, 24]["micro_ade"]), number(values[m, 24]["micro_rms_position"])] for m in ORDER]),
        "Anche in questo sottoinsieme S1 ricostruisce bene le posizioni. Gli errori in pixel e in metri "
        "non si convertono con un unico fattore: la prospettiva cambia la scala nell'immagine. "
        "Le tabelle complete per tutte le lunghezze sono nei CSV allegati.",
        r"\FloatBarrier",
    ])


def conclusions(pixel):
    p = {(r["method"], int(r["gap_size"])): r for r in pixel}
    return "\n\n".join([
        r"\clearpage\section{Conclusioni}\label{sec:conclusioni}",
        "Il progetto mostra che la ricostruzione di una traiettoria non migliora automaticamente "
        "scegliendo un interpolante più complesso. Contano il numero e la posizione dei nodi, "
        "il rumore dei dati e il criterio con cui si misura l'errore.",
        r"\subsection*{S1: una scelta semplice per gap brevi e medi}",
        "Con otto osservazioni visibili, S1 ottiene l'ADE più basso nei gap da 3 a 72 frame. "
        "La retta tra i due estremi del gap evita oscillazioni e funziona bene quando il tratto "
        "mancante è quasi lineare. È quindi la scelta più semplice e conveniente per questi casi.",
        r"\subsection*{S3: utile sui gap lunghi e per una curva più regolare}",
        "S3 naturale ottiene un ADE minore di S1 a 120 e 240 frame e un RMS minore a tutte le "
        "lunghezze provate. Per esempio, a 240 frame l'ADE scende da "
        + number(p["s1", 240]["micro_ade"]) + " a " + number(p["s3_natural", 240]["micro_ade"])
        + " pixel. La maggiore regolarità della cubica può quindi essere utile quando manca un tratto più esteso.",
        r"\subsection*{I tre polinomi sono la stessa curva}",
        "Vandermonde, Lagrange e Newton sono formulazioni diverse dello stesso polinomio interpolante. "
        "Cambiare formula non elimina le oscillazioni. Lo studio con 4, 6 e 8 nodi mostra invece "
        "che ridurre il grado può migliorare nettamente il risultato su dati rumorosi.",
        r"\subsection*{Che cosa insegnano gli esperimenti sintetici}",
        "Runge e Chebyshev mostrano il ruolo della distribuzione dei nodi; il test periodico mostra "
        "il vantaggio di una base adatta al segnale. Non esiste quindi una sola scelta migliore in ogni situazione.",
        r"\subsection*{Scelta finale}",
        r"Per questo progetto sceglierei \textbf{S1 per semplicità e basso errore medio sui gap brevi e medi}, "
        r"e \textbf{S3 naturale per i gap lunghi o quando si vuole una traiettoria più regolare}. "
        "La scelta deve considerare sia ADE sia RMS: la prima descrive l'errore medio, "
        "la seconda mette maggiormente in evidenza gli scarti grandi.",
    ])


def generate(output, root=ROOT):
    root, output = Path(root), Path(output)
    facts, pixel, ground = collect(root)
    output.mkdir(parents=True, exist_ok=True)
    macros = {"PixelGapCount": facts["pixel_gaps"], "MetricGapCount": facts["metric_gaps"],
              "EvaluationCount": facts["evaluations"], "HiddenPointCount": facts["hidden_points"]}
    for scene in facts["scenes"]:
        macros[("Rene" if scene["id"] == "urban_rene" else "Sherbrooke") + "ObservationCount"] = scene["observations"]
    (output / "numbers.tex").write_text("\n".join("\\newcommand{\\" + k + "}{\\num{" + str(v) + "}}" for k, v in macros.items()) + "\n")
    for name, text in {"results.tex": position_results(root, facts, pixel),
                       "experiments.tex": complementary_experiments(root),
                       "metric_results.tex": metric_results(facts, ground),
                       "conclusions.tex": conclusions(pixel)}.items():
        (output / name).write_text(text + "\n")
    write_json(output / "snapshot.json", facts)
    write_json(root / "reports/generated/snapshot.json", facts)
    from .documentation import synchronize
    synchronize(root, facts, pixel)
    return facts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "reports/latex/generated")
    args = parser.parse_args()
    facts = generate(args.output)
    print(f"Publication: {facts['pixel_gaps']} pixel gaps, {facts['metric_gaps']} metric gaps")


if __name__ == "__main__":
    main()
