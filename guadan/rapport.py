"""Rapport à deux niveaux (D-02). Le niveau « prouvé » n'est rempli que par un échec de build ou un
test qui échoue : une alerte d'analyse statique ne peut pas y entrer, quoi qu'elle dise."""
import datetime
import html
import json
from pathlib import Path

from guadan import __version__, bac_a_sable, reparation


def _extrait(sortie: str, debut: str = "", n: int = 30) -> str:
    lignes = sortie.splitlines()
    if debut:
        for i, l in enumerate(lignes):
            if debut in l:
                return "\n".join(lignes[i:i + n])
    return "\n".join(lignes[-n:])


def _constat_test(t) -> dict:
    if t.rapports:
        r = t.rapports[0]
        titre = f"{r.type} dans {r.fonction or r.fichier}"
        repere = "AddressSanitizer" if r.outil == "ASan" else "runtime error"
        return {"type": r.type, "categorie": t.categorie, "titre": titre, "test": t.nom,
                "fichier": r.fichier, "ligne": r.ligne, "pile": r.pile,
                "preuve": _extrait(t.sortie, repere), "reproduction": t.reproduction}
    verbe = {"plantage": "plante", "délai dépassé": "dépasse le délai"}.get(t.categorie, "échoue")
    return {"type": t.categorie, "categorie": t.categorie, "titre": f"Le test {t.nom} {verbe}",
            "test": t.nom, "fichier": "", "ligne": 0, "pile": [],
            "preuve": _extrait(t.sortie), "reproduction": t.reproduction}


def construire(depot: str, build, tests: list, alertes: list, reparations=(), fuzz=(),
               tri=None, declencheurs=None) -> dict:
    prouves = []
    if not build.reussi:
        prouves.append({"type": f"échec de {build.etape}", "categorie": "build",
                        "titre": f"Le projet ne passe pas l'étape de {build.etape}", "test": "",
                        "fichier": "", "ligne": 0, "pile": [], "preuve": reparation.log_utile(build.sortie),
                        "reproduction": build.reproduction})
    prouves += [_constat_test(t) for t in [*tests, *fuzz] if t.statut == "échoué"]
    non_prouves = []
    for i, a in enumerate(alertes):
        d = a.__dict__.copy()
        if tri and i in tri:
            d["tri"] = tri[i]
        if declencheurs and (a.fichier, a.ligne, a.regle) in declencheurs:
            d["declencheur"] = declencheurs[(a.fichier, a.ligne, a.regle)]
        non_prouves.append(d)
    return {
        "outil": "guadan", "version": __version__, "image": bac_a_sable.IMAGE, "depot": depot,
        "date": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
        "build": {"reussi": build.reussi, "etape": build.etape, "commande": build.commande,
                  "reproduction": build.reproduction},
        "reparations": list(reparations),
        "prouves": prouves,
        "non_prouves": non_prouves,
        "resume": {"tests": len(tests), "tests_echoues": sum(t.statut == "échoué" for t in tests),
                   "plantages_fuzzing": len(fuzz),
                   "prouves": len(prouves), "non_prouves": len(non_prouves)},
    }


# Même palette que le site (tabac, os, ocre, olive). Police du système : un rapport local ne doit
# rien télécharger à l'ouverture.
STYLE = """
:root{--fond:#f3efe2;--texte:#2b170a;--doux:#6b5340;--surface:#e6dfcb;--code:#ebe4d1;--prouve:#a8661c;--olive:#525e1b}
@media (prefers-color-scheme:dark){:root{--fond:#472913;--texte:#e4e0cf;--doux:#c9b597;--surface:#55321a;--code:#2e1a0b;--prouve:#c79a3e;--olive:#8a9a3a}}
*{box-sizing:border-box}
body{margin:0;background:var(--fond);color:var(--texte);font:17px/1.5 system-ui,-apple-system,"Segoe UI",sans-serif}
main{max-width:960px;margin:0 auto;padding:40px 20px 80px}
h1{font-size:clamp(1.8rem,1.2rem + 2.4vw,2.8rem);font-weight:800;letter-spacing:-.03em;line-height:1.05;margin:0 0 8px}
h2{font-size:1.4rem;font-weight:800;letter-spacing:-.02em;margin:48px 0 8px}
.meta{color:var(--doux);font-size:.88rem;margin:0 0 12px}
.chiffres{display:flex;gap:40px;flex-wrap:wrap;margin:32px 0 8px}
.chiffres div{min-width:120px;font-weight:600}
.chiffres b{display:block;font-size:2.6rem;font-weight:800;letter-spacing:-.03em;line-height:1;font-variant-numeric:tabular-nums}
.constat{background:var(--surface);border-left:6px solid var(--prouve);padding:20px 22px;margin:14px 0}
.constat h3{margin:0 0 6px;font-size:1.15rem;font-weight:800;letter-spacing:-.01em;overflow-wrap:anywhere}
pre{background:var(--code);padding:14px;overflow-x:auto;font-size:.82rem;line-height:1.45;white-space:pre;margin:8px 0}
.tableau{overflow-x:auto}table{border-collapse:collapse;width:100%;font-size:.92rem}
td{overflow-wrap:anywhere}td,th{padding:10px 12px;text-align:left;vertical-align:top}
tr:nth-child(even) td{background:var(--surface)}th{font-weight:800}
td i{color:var(--doux)}
details summary{cursor:pointer;color:var(--doux);font-weight:600}
li{margin:6px 0}
"""


def _html(r: dict) -> str:
    e = html.escape
    res = r["resume"]
    constats = "".join(
        f"<article class='constat'><h3>{e(p['titre'])}</h3>"
        f"<p class='meta'>{e(p['categorie'])}"
        f"{' · ' + e(p['fichier']) + ':' + str(p['ligne']) if p['fichier'] else ''}"
        f"{' · test ' + e(p['test']) if p['test'] else ''}</p>"
        f"<p>Pour le reproduire :</p><pre>{e(p['reproduction'])}</pre>"
        f"<details><summary>Preuve observée</summary><pre>{e(p['preuve'])}</pre></details></article>"
        for p in r["prouves"]) or "<p>Aucun constat prouvé.</p>"
    lignes = "".join(
        f"<tr><td>{e(a['fichier'])}:{a['ligne']}</td><td>{e(a['outil'])}<br>{e(a['regle'])}</td>"
        f"<td>{e(a['message'])}"
        f"{'<br><i>' + e(a['tri']['etiquette']) + ' : ' + e(a['tri']['raison']) + '</i>' if a.get('tri') else ''}"
        f"{'<br>Test déclencheur : ' + e(a['declencheur']) if a.get('declencheur') else ''}</td></tr>"
        for a in r["non_prouves"])
    alertes = (f"<div class='tableau'><table><tr><th>Emplacement</th><th>Outil</th><th>Message</th></tr>{lignes}</table></div>"
               if lignes else "<p>Aucune alerte.</p>")
    reps = "".join(
        f"<li>{'Réussie' if x['reussi'] else 'Sans effet'} : "
        f"{e(' '.join(x['paquets_apt'] + x['options_cmake'] + (x.get('drapeaux') or []))) or 'rien'} ({e(x['explication'])})</li>"
        for x in r.get("reparations", []))
    bloc_reps = (f"<h2>Réparations du build</h2><p class='meta'>Proposées par le LLM, validées puis "
                 f"essayées ; elles ne prouvent rien.</p><ul>{reps}</ul>" if reps else "")
    tests = (f"<b>{res['tests_echoues']} / {res['tests']}</b>tests échoués" if r["build"]["reussi"]
             else "<b>—</b>tests non lancés (build en échec)")
    return f"""<!doctype html><html lang="fr"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Rapport guadan</title>
<style>{STYLE}</style></head><body><main>
<h1>Rapport guadan : {e(r['depot'])}</h1>
<p class="meta">{e(r['date'])} · guadan {e(r['version'])} · image {e(r['image'])}</p>
<div class="chiffres"><div><b>{res['prouves']}</b>constats prouvés</div>
<div>{tests}</div>
<div><b>{res['non_prouves']}</b>alertes non prouvées</div></div>
{bloc_reps}<h2>Prouvé</h2><p class="meta">Observé à l'exécution, avec la commande pour le revoir.</p>{constats}
<h2>Non prouvé</h2><p class="meta">Alertes d'analyse statique qu'aucune exécution n'a confirmées.</p>{alertes}
</main></body></html>"""


def ecrire(r: dict, sortie: Path) -> None:
    sortie = Path(sortie)
    sortie.mkdir(parents=True, exist_ok=True)
    (sortie / "rapport.json").write_text(json.dumps(r, ensure_ascii=False, indent=2), encoding="utf-8")
    (sortie / "rapport.html").write_text(_html(r), encoding="utf-8")
