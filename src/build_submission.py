"""Create a selected academic submission directory, without creating archives."""

import argparse
import csv
from pathlib import Path
import shutil

from .common import read_json, sha256_file, write_json
from .publication import collect

ROOT = Path(__file__).resolve().parents[1]


def build(destination):
    destination = Path(destination).resolve()
    if destination.exists():
        raise FileExistsError(f"Output directory already exists: {destination}")
    facts, _, _ = collect(ROOT)
    destination.mkdir(parents=True)

    def copy(relative):
        source, target = ROOT / relative, destination / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, target)

    for relative in ("relazione_progetto.pdf", "requirements.txt"):
        copy(relative)
    for folder, pattern in (("src", "*.py"), ("tests", "test_*.py"), ("configs", "*"), ("calibration", "*")):
        for p in sorted((ROOT / folder).glob(pattern)):
            if p.is_file():
                copy(p.relative_to(ROOT))
    for p in sorted((ROOT / "docs").glob("*.md")):
        copy(p.relative_to(ROOT))
    for p in sorted((ROOT / "reports/latex/snippets").glob("*")):
        if p.suffix in (".py", ".md"):
            copy(p.relative_to(ROOT))
    index_path = destination / "docs/indice_progetto.md"
    index_path.write_text(index_path.read_text().replace(
        "- [Sorgenti LaTeX](../reports/latex/relazione_progetto.tex)",
        "- [Codici Python della relazione](../reports/latex/snippets/README.md)"))
    for name in ("course_comparison.png", "metric_comparison.png", "calibration_coverage.png",
                  "multimethod_interpolation_clip.jpg"):
        copy(Path("docs/assets") / name)
    copy("docs/requirements.txt")
    base = Path("data/urbantracker")
    for video in (s["id"] for s in facts["scenes"]):
        for folder, names in (("tracks", ("tracks.csv", "tracking_metadata.json")),
                              ("prepared", ("frames.csv", "metadata.json")),
                              ("georeferenced", ("projection.json", "calibration_snapshot.json"))):
            for name in names:
                copy(base / folder / video / name)
    copy(base / "masks/full_video.json")
    for p in sorted((ROOT / base / "local_calibration").glob("*.json")):
        copy(p.relative_to(ROOT))
    for folder, names in {
        "course": ("summary.csv", "run.json", "track_selection.csv"),
        "ground": ("summary.csv", "run.json", "metric_masks.json", "RESULTS.md"),
    }.items():
        for name in names:
            copy(base / "results" / folder / name)

    # Missing projection rows are already interpreted as invalid by calibrated_cases.
    # Export every valid observed position unchanged.
    compaction = []
    for video in (s["id"] for s in facts["scenes"]):
        relative = base / "georeferenced" / video / "tracks_ground.csv"
        target = destination / relative
        rows_in = rows_out = 0
        with (ROOT / relative).open(newline="") as source, target.open("w", newline="") as output:
            reader = csv.DictReader(source)
            writer = csv.DictWriter(output, fieldnames=reader.fieldnames)
            writer.writeheader()
            for row in reader:
                rows_in += 1
                if row["projection_valid"].lower() == "true":
                    writer.writerow(row)
                    rows_out += 1
        projection_path = target.with_name("projection.json")
        provenance = read_json(projection_path)
        original = provenance["output_tracks_sha256"]
        provenance.update(output_tracks_sha256=sha256_file(target), exported_rows=rows_out,
                          original_output_tracks_sha256=original,
                          storage_policy="valid rows only; omitted rows are invalid, never filled or used as support")
        write_json(projection_path, provenance)
        compaction.append({"file": str(relative), "original_rows": rows_in, "exported_valid_rows": rows_out,
                           "original_sha256": original, "delivered_sha256": sha256_file(target)})

    clips_root = ROOT / "reports/generated/course/clips"
    clips = read_json(clips_root / "manifest.json")
    selected = [next(c for c in clips if c["video_id"] == s["id"]) for s in facts["scenes"]]
    (destination / "video").mkdir()
    for clip in selected:
        shutil.copy2(clips_root / clip["filename"], destination / "video" / clip["filename"])
        shutil.copy2(clips_root / (clip["clip_id"] + ".jpg"), destination / "video" / (clip["clip_id"] + ".jpg"))
    write_json(destination / "video/manifest.json", selected)
    index = "# Clip dimostrative\n\nIl benchmark comprende dodici clip; la consegna include una clip per scena.\n\n"
    for clip in selected:
        index += f"- [{clip['video_id']}]({clip['filename']}) — {clip['duration_s']:.2f} s, {clip['encoded_frames']} frame.\n"
    (destination / "video/README.md").write_text(index)
    clip_index = destination / "reports/generated/course/clips/INDEX.md"
    clip_index.parent.mkdir(parents=True)
    clip_index.write_text(index.replace("](", "](../../../../video/"))
    for relative in ("reports/generated/snapshot.json", "reports/generated/validation.json",
                     "reports/generated/geometry_validation.json", "reports/generated/library_migration_validation.json",
                     "reports/generated/course/clip_validation.json",
                     "reports/reproduced/verification.json"):
        copy(relative)
    (destination / "README.md").write_text(f"""# Consegna — Ricostruzione di traiettorie mediante interpolazione

Lorenzo Maria Alberto Paoria — Matricola 1000016111  
Analisi Numerica — Prof. Sebastiano Boscarino

## Contenuto

1. `relazione_progetto.pdf`: teoria, protocollo, risultati e limiti.
2. `video/README.md`: due clip dimostrative, una per scena.
3. `docs/`: metodi, tabelle e spiegazioni operative.
4. `src/` e `tests/`: implementazione e verifiche.
5. `reports/latex/snippets/`: codici Python essenziali mostrati per ogni metodo.

## Risultati inclusi

{facts['pixel_gaps']} gap pixel, {facts['evaluations']} valutazioni, {facts['hidden_points']} campioni nascosti;
{facts['metric_gaps']} gap metrici. I CSV di riferimento sono in
`data/urbantracker/results/`; `snapshot.json` e `validation.json` in
`reports/generated/` documentano conteggi e verifiche dell'esecuzione completa.
Gli errori confrontano le ricostruzioni con le posizioni salvate di YOLO/ByteTrack.

## Riproduzione numerica

Con Python 3.14, dalla radice di questa cartella:

```bash
python3.14 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python -m src.reproduce_saved
```

Il comando scrive nuovi risultati in `reports/reproduced/` e verifica
numericamente le tabelle rispetto ai valori di riferimento. Il calcolo
utilizza le osservazioni e le proiezioni salvate, su CPU, con verifica degli hash.
Il test di codifica delle clip richiede FFmpeg/ffprobe e libx264; viene saltato
se queste dipendenze non sono disponibili.

## Dati e dipendenze

Le proiezioni in `data/urbantracker/georeferenced/` contengono le osservazioni
valide nel piano stradale. I file `projection.json` registrano gli hash dei
dati. Le righe mancanti corrispondono a proiezioni invalide, escluse dal confronto.

I comandi di tracking e compilazione descritti in `docs/esecuzione.md`
riguardano la directory di lavoro del progetto: il tracking richiede i video
e le dipendenze YOLO/PyTorch; la compilazione richiede i sorgenti LaTeX.
La consegna contiene il PDF della relazione, il codice Python e i dati
per la riproduzione numerica.

Fonte video: Urban Tracker, Jodoin/Bilodeau/Saunier, WACV 2014.
Calibrazione e proiezione del piano stradale sono implementate in `src/calibration.py`.
""")
    checksums = {str(p.relative_to(destination)): sha256_file(p)
                 for p in sorted(destination.rglob("*")) if p.is_file()}
    # Keep the verification ledger in the work directory, not in the delivery.
    write_json(ROOT / "reports/generated/submission_files.json", {
        "generated_by": "src.build_submission", "directory": str(destination), "facts": facts,
        "projection_exports": compaction, "included_clips": [c["filename"] for c in selected], "sha256": checksums})
    print(f"Submission directory: {destination}; {len(checksums)} files; no archive created")
    return destination


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "consegna_prof")
    args = parser.parse_args()
    build(args.output)


if __name__ == "__main__":
    main()
