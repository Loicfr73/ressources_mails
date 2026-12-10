#!/usr/bin/env python3
"""Mail « Point du matin » (charte Sentier balisé) à partir d'un JSON.

Usage : python3 -I point_du_matin.py donnees.json DOSSIER_SORTIE
Produit DOSSIER_SORTIE/mail.html et DOSSIER_SORTIE/pieces.json
(liste des pictos à joindre, dans l'ordre cid:att0, att1…, au format
attendu par Gmail send_message : inline, mimeType, content = sha256:…:chemin).
Les pictos sont téléchargés depuis le dépôt dans DOSSIER_SORTIE/pictos.
Rien n'est envoyé : la tâche envoie le mail elle-même.

Format du JSON : voir EXEMPLE en bas du fichier (python3 point_du_matin.py --exemple).
"""
import hashlib, html, json, os, subprocess, sys

DEPOT = "https://raw.githubusercontent.com/Loicfr73/ressources_mails/main/pictos/"
SAPIN, FONCE, BALISE, BRULE, SAUGE, GRIS, CLAIR, PECHE_CL, PECHE = (
    "#2E4A3F", "#1F2D28", "#E07A3F", "#B5551F", "#8FAE9C", "#5E6B66", "#EEF3F0", "#FBE6D8", "#F6C9A8")
SANS = "font-family:Calibri,Carlito,Arial,sans-serif"
SERIF = "font-family:Cambria,Georgia,serif;font-weight:bold"
T = 'role="presentation" cellpadding="0" cellspacing="0" border="0"'

e = lambda s: html.escape(str(s or ""), quote=True)


class Pictos:
    """Attribue cid:attN dans l'ordre d'apparition ; 10 au plus (limite Gmail)."""
    def __init__(self, dossier):
        self.dossier, self.ordre = dossier, []

    def img(self, nom, taille, seul=False):
        if nom not in self.ordre:
            if len(self.ordre) >= 10:
                return ""
            self.ordre.append(nom)
        style = "display:block;border:0" if seul else "display:inline-block;vertical-align:middle;border:0;margin-right:6px"
        return f'<img src="cid:att{self.ordre.index(nom)}" width="{taille}" height="{taille}" alt="" style="{style}">'

    def pieces(self):
        os.makedirs(self.dossier, exist_ok=True)
        out = []
        for nom in self.ordre:
            chemin = os.path.join(self.dossier, nom + ".png")
            if not os.path.exists(chemin):
                subprocess.run(["curl", "-sfL", DEPOT + nom + ".png", "-o", chemin], check=True)
            h = hashlib.sha256(open(chemin, "rb").read()).hexdigest()
            out.append({"filename": nom + ".png", "inline": True, "mimeType": "image/png",
                        "content": f"sha256:{h}:{os.path.abspath(chemin)}"})
        return out


def fond(c):
    return f'bgcolor="{c}" style="background-color:{c};'


def lien(texte, url, couleur=FONCE, taille=15):
    if not url:
        return e(texte)
    return f'<a href="{e(url)}" style="color:{couleur};font-size:{taille}px;text-decoration:underline">{e(texte)}</a>'


def etiquette(texte, chaud=False):
    bg, fg = (PECHE_CL, BRULE) if chaud else (CLAIR, SAPIN)
    return (f'<span style="background-color:{bg};color:{fg};font-size:12px;font-weight:bold;'
            f'padding:1px 6px;white-space:nowrap;margin-left:4px">{e(texte)}</span>')


def sert(texte):
    return f'<div style="font-size:13px;color:{GRIS};margin:2px 0 8px">À quoi ça sert : {e(texte)}</div>'


def titre_encadre(p, picto, texte, couleur=SAPIN):
    return (f'<div style="{SERIF};font-size:20px;color:{couleur}">{p.img(picto, 32)}{e(texte)}</div>')


def encadre(contenu, bordure=None, gauche=None, bg="#FFFFFF"):
    style = f"padding:14px 16px;background-color:{bg};"
    if bordure:
        style += f"border:1px solid {bordure};"
    if gauche:
        style += f"border-left:5px solid {gauche};"
    return (f'<table {T} width="100%" style="margin:0 0 12px"><tr><td bgcolor="{bg}" style="{style}">'
            f'{contenu}</td></tr></table>')


def sous_titre(texte, explication=None):
    s = f'<div style="font-size:14px;font-weight:bold;color:{SAPIN};text-transform:uppercase;margin:10px 0 2px">{e(texte)}</div>'
    if explication:
        s += f'<div style="font-size:12px;color:{GRIS};margin-bottom:4px">{e(explication)}</div>'
    return s


def ligne(haut, bas="", sep=CLAIR):
    b = f'<div style="font-size:13px;color:{GRIS}">{bas}</div>' if bas else ""
    return f'<div style="padding:6px 0;border-bottom:1px solid {sep};font-size:15px;color:{FONCE}">{haut}{b}</div>'


def carte(p, picto, libelle, nombre, couleur_nb, detail, explication, bg, bordure, jauge=None):
    j = ""
    if jauge is not None:
        pct, coul = jauge
        j = (f'<table {T} width="100%" style="margin:4px 0"><tr>'
             f'<td width="{pct}%" height="8" {fond(coul)}font-size:1px;line-height:8px">&nbsp;</td>'
             + (f'<td height="8" {fond("#FFFFFF")}font-size:1px;line-height:8px">&nbsp;</td>' if pct < 100 else "")
             + '</tr></table>')
    return (f'<td width="50%" valign="top" {fond(bg)}border-left:5px solid {bordure};padding:12px 14px">'
            f'<div style="font-size:13px;font-weight:bold;color:{FONCE}">{p.img(picto, 24)}{e(libelle)}</div>'
            f'<div style="{SERIF};font-size:30px;color:{couleur_nb}">{e(nombre)}</div>'
            f'<div style="font-size:14px;color:{GRIS}">{detail}</div>{j}'
            f'<div style="font-size:12px;color:{GRIS};margin-top:4px">{e(explication)}</div></td>')


def hmin(m):
    m = int(round(m))
    return f"{m // 60} h {m % 60:02d}" if m >= 60 else f"{m} min"


def construire(d, p):
    h = []
    # 1. Bandeau
    h.append(f'<table {T} width="100%" style="margin:0 0 12px"><tr><td {fond(SAPIN)}padding:20px 22px">'
             f'<table {T}><tr><td valign="top" style="padding-right:14px">{p.img("soleil", 40, True)}</td><td>'
             f'<div style="font-size:13px;font-weight:bold;color:{PECHE};letter-spacing:1px">POINT DU MATIN</div>'
             f'<div style="{SERIF};font-size:24px;color:#FFFFFF">{e(d["date_titre"])}</div>'
             f'<div style="font-size:15px;color:{PECHE};margin-top:4px">{e(d["verdict"])}</div>'
             '</td></tr></table></td></tr></table>')
    # 2. Cartes
    c = d["cartes"]
    charge = c["charge"]["min"]
    trop = charge > 390
    pct = 100 if trop else max(2, min(100, round(charge / 390 * 100)))
    det_charge = f"dépasse de {hmin(charge - 390)}" if trop else "sur 6 h 30 max"
    suivis = c["suivis"]
    h.append(f'<table {T} width="100%" cellspacing="6" style="border-collapse:separate;margin:0 0 6px"><tr>'
             + carte(p, "calendrier", "RENDEZ-VOUS", c["rdv"]["n"], SAPIN, e(c["rdv"]["detail"]),
                     "= agendas Loïc et La Famille", CLAIR, SAUGE)
             + carte(p, "jauge", "CHARGE", hmin(charge) if charge >= 60 else f"0 h {charge:02d}",
                     BRULE if trop else SAPIN, e(det_charge),
                     "= RDV + trajets + tâches prévus aujourd'hui", CLAIR, SAPIN,
                     jauge=(pct, BRULE if trop else BALISE))
             + '</tr><tr>'
             + carte(p, "reprendre", "À REPRENDRE", c["reprendre"]["n"], BRULE, e(c["reprendre"]["detail"]),
                     "= tâches prévues qui n'ont pas trouvé de place", PECHE_CL, BRULE)
             + carte(p, "trier", "SUIVIS À TRIER", suivis["n"], BRULE, suivis.get("detail_html") or e(suivis["detail"]),
                     "= mails, RDV et notes en attente : à trancher", PECHE_CL, BALISE)
             + '</tr></table>')
    # 4. Journée trop chargée
    if d.get("trop_charge"):
        h.append(encadre(titre_encadre(p, "jauge", "Journée trop chargée", BRULE)
                         + sert("te prévenir quand tu as planifié plus que ce que tu peux faire ; tu choisis quoi décaler, rien n'a été modifié.")
                         + f'<div style="font-size:15px;color:{FONCE}">{d["trop_charge"]}</div>',
                         gauche=BRULE, bg=PECHE_CL))
    # 5. Planning
    corps = titre_encadre(p, "horloge", "Planning du jour") + sert(
        "ta journée heure par heure ; sauge = rendez-vous, gris = trajet, orange = tâche Notion.")
    if d.get("toute_journee"):
        corps += f'<div style="font-size:13px;color:{GRIS};margin-bottom:6px">Toute la journée : {e(" · ".join(d["toute_journee"]))}</div>'
    if not d.get("planning"):
        corps += f'<div style="font-size:15px;color:{FONCE}">Journée libre.</div>'
    else:
        corps += f'<table {T} width="100%">'
        for x in d["planning"]:
            coul = {"rdv": SAUGE, "trajet": GRIS}.get(x["type"], BALISE)
            etq = ""
            for t in x.get("etiquettes", []):
                if t.get("domaine") in ("pro", "perso"):
                    etq += (f'<span style="background-color:{CLAIR};color:{SAPIN};font-size:12px;font-weight:bold;'
                            f'padding:1px 6px;white-space:nowrap;margin-left:4px">{p.img(t["domaine"], 14)}{e(t["texte"])}</span>')
                else:
                    etq += etiquette(t["texte"], t.get("chaud", False))
            titre = lien(x["titre"], x.get("lien")) if x["type"] == "tache" and x.get("lien") else e(x["titre"])
            corps += (f'<tr><td width="54" valign="top" style="padding:7px 6px 7px 0;border-bottom:1px solid {CLAIR};'
                      f'font-size:15px;font-weight:bold;color:{SAPIN};white-space:nowrap">{e(x["heure"])}</td>'
                      f'<td width="5" {fond(coul)}font-size:1px">&nbsp;</td>'
                      f'<td style="padding:7px 0 7px 10px;border-bottom:1px solid {CLAIR}">'
                      f'<div style="font-size:15px;color:{FONCE}">{titre}{etq}</div>'
                      f'<div style="font-size:13px;color:{GRIS}">{e(x.get("detail", ""))}</div></td></tr>')
        corps += '</table>'
    corps += f'<div style="font-size:13px;color:{GRIS};margin-top:8px">Créneau libre l\'après-midi : {e(d.get("creneau_libre") or "aucun")}</div>'
    h.append(encadre(corps, bordure=SAPIN))
    # 6. Suivis à trier
    s = d.get("suivis")
    if s is not None:
        if not s.get("dispo", True):
            h.append(encadre(f'<div style="font-size:14px;color:{GRIS}">Suivis : contrôle non disponible aujourd\'hui.</div>', bg=CLAIR))
        elif s.get("groupes") or s.get("notes_recentes"):
            corps = titre_encadre(p, "trier", "Suivis à trier", BRULE) + sert(
                "les échanges (mails, réunions) qui n'ont pas de tâche de suivi ou dont la tâche n'est plus à jour, "
                "et les notes qui attendent une décision ; tu décides pour chacun.")
            corps += (f'<div style="font-size:14px;color:{FONCE}">Pour trier : ouvre la conversation CLAUDE du Contrôle '
                      f'des suivis et écris « trier les suivis ».</div>')
            for g in s.get("groupes", []):
                expl = ("notes capturées qui attendent une décision : classer, en faire une tâche, garder ou archiver"
                        if g["titre"].upper().startswith("NOTES") else None)
                corps += sous_titre(g["titre"], expl)
                for cas in g["cas"]:
                    haut = f'<b>{e(cas["n"])}</b> · ' + (lien(cas["texte"], cas.get("lien"), FONCE, 14) if cas.get("lien") else e(cas["texte"]))
                    corps += ligne(haut, e(cas.get("sous", "")), PECHE)
            if s.get("notes_recentes"):
                corps += f'<div style="font-size:13px;color:{GRIS};margin-top:6px">{e(s["notes_recentes"])}</div>'
            if s.get("note_fin"):
                corps += f'<div style="font-size:13px;color:{GRIS};margin-top:4px">{e(s["note_fin"])}</div>'
            if s.get("lien_mail"):
                corps += f'<div style="margin-top:6px">{lien("Voir le mail du contrôle", s["lien_mail"], BRULE, 14)}</div>'
            h.append(encadre(corps, gauche=BALISE, bg=PECHE_CL))
    # 7. À reprendre
    r = d.get("reprendre") or {}
    expl = {"REPORTÉES": "prévues un jour passé et pas faites, dues aujourd'hui : replacées dans le planning, compteur Reports + 1",
            "À REPLANIFIER": "prévues un jour passé, échéance plus tard : horaire vidé, à replacer toi-même",
            "NON PLACÉES": "dues aujourd'hui ou en retard, mais sans place ou au-delà du plafond"}
    if any(r.get(k) for k in expl):
        corps = titre_encadre(p, "reprendre", "À reprendre", BRULE) + sert(
            "les tâches qui n'ont pas trouvé leur place ; à replacer ou à abandonner.")
        for k, ex in expl.items():
            if r.get(k):
                corps += sous_titre(k, ex)
                for t in r[k]:
                    corps += ligne(e(t["titre"]) + f' · {e(t.get("detail", ""))} · ' + lien("Notion", t.get("lien"), SAPIN, 14), sep=PECHE)
        h.append(encadre(corps, gauche=BRULE, bg=PECHE_CL))
    # 8. À planifier cette semaine
    if d.get("semaine"):
        corps = titre_encadre(p, "calendrier", "À planifier cette semaine") + sert(
            "échéance d'ici vendredi et pas encore d'horaire ; à caler pendant ta tâche Planifier la semaine "
            "(8 h 45, dans Notion Calendar, vue À planifier).")
        for jour in d["semaine"]:
            corps += sous_titre(jour["jour"])
            for g in jour["groupes"]:
                corps += (f'<div style="font-size:13px;font-weight:bold;color:{GRIS};text-transform:uppercase;margin:6px 0 2px">'
                          f'{p.img(g["domaine"], 16)}{e(g["titre"])}</div>')
                for t in g["taches"]:
                    prio = (f'<b style="color:{BRULE}">Haute</b>' if t.get("priorite") == "Haute" else e(t.get("priorite", "")))
                    bas = f'{e(t.get("duree", ""))} · {prio}'
                    if t.get("bloquee"):
                        bas += f' · <span style="color:{BRULE}">bloquée par : {e(t["bloquee"])}</span>'
                    corps += ligne(lien(t["titre"], t.get("lien")), bas)
        h.append(encadre(corps, bordure=SAUGE))
    # 9. Mails importants
    if d.get("mails"):
        corps = titre_encadre(p, "enveloppe", "Mails importants") + sert(
            "mails reçus depuis hier 18 h (vendredi 18 h le lundi), hors pubs et mails automatiques ; "
            "pour les étoiler s'ils demandent une action.")
        for m in d["mails"]:
            bas = f'<b style="color:{BRULE};font-size:14px">{e(m["action"])}</b>' if m.get("action") else ""
            corps += ligne(f'<b>{e(m["exp"])}</b> · ' + lien(m["objet"], m.get("lien")), bas)
        h.append(encadre(corps, bordure=BALISE))
    # 10. Bouton
    h.append(f'<table {T} align="center" style="margin:6px auto 10px"><tr><td {fond(BALISE)}padding:13px 24px">'
             f'<a href="https://calendar.notion.so" style="color:#FFFFFF;font-size:17px;font-weight:bold;text-decoration:none">'
             f'Ouvrir Notion Calendar</a></td></tr></table>'
             f'<div style="text-align:center;font-size:13px;color:{GRIS}">Loïc Ben-Hamou</div>')
    contenu = "".join(h)
    return (f'<!DOCTYPE html><html><body style="margin:0;padding:0">'
            f'<table {T} width="100%" {fond(CLAIR)}"><tr><td align="center" style="padding:10px">'
            f'<table {T} width="100%" style="max-width:600px;{SANS};color:{FONCE}"><tr>'
            f'<td {fond("#FFFFFF")}padding:14px;{SANS};color:{FONCE}">{contenu}</td></tr></table>'
            f'</td></tr></table></body></html>')


EXEMPLE = {
    "date_titre": "Jeudi 10 décembre",
    "verdict": "Journée chargée : commence par trier les suivis, puis le rendez-vous de 14 h.",
    "cartes": {
        "rdv": {"n": 1, "detail": "dont 1 hors domicile"},
        "charge": {"min": 255},
        "reprendre": {"n": 1, "detail": "1 à replanifier"},
        "suivis": {"n": 3, "detail": "2 oublis · 1 note"},
    },
    "trop_charge": None,
    "toute_journee": [],
    "planning": [
        {"heure": "8 h 30", "type": "tache", "titre": "Trier les suivis – contrôle du 10/12", "detail": "Tâche · 15 min · voir Suivis à trier",
         "etiquettes": [{"texte": "Pro", "domaine": "pro"}, {"texte": "Moyenne"}]},
        {"heure": "13 h 30", "type": "trajet", "titre": "Trajet → Notaire Aix-les-Bains", "detail": "Trajet · 20 min"},
        {"heure": "14 h 00", "type": "rdv", "titre": "RDV notaire", "detail": "RDV · 1 h", "etiquettes": [{"texte": "RDV Perso"}]},
        {"heure": "15 h 30", "type": "tache", "titre": "Relancer caisse – dossier 2026-001", "lien": "https://www.notion.so/exemple",
         "detail": "Tâche · 30 min", "etiquettes": [{"texte": "Pro", "domaine": "pro"}, {"texte": "Haute", "chaud": True},
                                                     {"texte": "placée ce matin", "chaud": True}]},
    ],
    "creneau_libre": "16 h 15 – 18 h 00",
    "suivis": {"dispo": True, "groupes": [
        {"titre": "OUBLIS", "cas": [{"n": 1, "texte": "À toi · Exemple · devis · répondre", "lien": "https://mail.google.com/"}]},
        {"titre": "NOTES À TRIER", "cas": [{"n": 2, "texte": "À trier · Idée formation", "lien": "https://www.notion.so/",
                                            "sous": "créée le 08/12 · non classée"}]}],
        "notes_recentes": "Pas encore signalées (créées depuis mercredi) : 1 note.",
        "note_fin": "1 tâche rattachée, 0 fiche de compte rendu créée.", "lien_mail": "https://mail.google.com/"},
    "reprendre": {"À REPLANIFIER": [{"titre": "Lire offre placement", "detail": "échéance 14/12", "lien": "https://www.notion.so/"}]},
    "semaine": [],
    "mails": [{"exp": "Exemple", "objet": "Votre dossier", "lien": "https://mail.google.com/", "action": "Envoyer le relevé"}],
}

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--exemple":
        print(json.dumps(EXEMPLE, ensure_ascii=False, indent=1))
        sys.exit(0)
    donnees = json.load(open(sys.argv[1], encoding="utf-8"))
    sortie = sys.argv[2]
    os.makedirs(sortie, exist_ok=True)
    p = Pictos(os.path.join(sortie, "pictos"))
    page = construire(donnees, p)
    open(os.path.join(sortie, "mail.html"), "w", encoding="utf-8").write(page)
    json.dump(p.pieces(), open(os.path.join(sortie, "pieces.json"), "w"), indent=1)
    print(f"mail.html : {len(page)} caractères ; {len(p.ordre)} pictos : {', '.join(p.ordre)}")
