import requests
from bs4 import BeautifulSoup
import pandas as pd
from langdetect import detect
import spacy
from tqdm import tqdm

# Charger le modèle français de spaCy (pour la détection d'entités)
nlp = spacy.load("fr_core_news_sm")

# Liste des URLs à scraper
urls = [
    "https://alwasat.ly/news/libya/417666",
    "https://lc.cx/WuK0wO",
    "https://onmne.tn/wp-content/uploads/2023/10/bulletin-VWN-27102023-1.pdf",
    "https://lc.cx/P1yAeH",
    "https://lc.cx/sm7D4W",
    "https://www.youtube.com/watch?v=wOxd8I8BVCM&t=337s",
    "https://www.elaosboa.com/1207335/",
    "https://www.frgds-occitanie.fr/IMG/pdf/2023-10-30-fco-btv3.pdf",
    "https://lapresse.tn/171494/chiens-errants-et-insecurite-des-menaces-jour-et-nuit/",
    "https://lc.cx/wvrkdh",
    "https://mmnews.tv/death-toll-from-congo-virus-rises-to-16-in-quetta/",
    "https://abc30.com/west-nile-virus-death-fresno-county-mosquito-sickness/14003501/",
    "https://lc.cx/sOxYIo",
    "https://lc.cx/8k6Ss2",
    "https://thehorse.com/1124165/four-oklahoma-horses-positive-for-wnv/",
    "https://lc.cx/pU4Ugi",
    "https://wahis.woah.org/#/in-review/5091",
    "https://wahis.woah.org/#/in-review/5271",
    "https://lc.cx/eVEBcw",
    "https://lc.cx/fUYbtN",
    "https://lc.cx/CpKLi6",
    "https://www.kenyanews.go.ke/county-kicks-off-livestock-vaccination-exercise/",
    "https://oicanadian.com/bird-flu-has-not-spread-to-other-cajeme-farms/",
    "https://lc.cx/3M_zr0",
    "https://lc.cx/qAeXe5",
    "https://lc.cx/MIc8r7",
    "https://lc.cx/uPTj6b",
    "https://lc.cx/ZOIkS1",
    "https://lc.cx/mhMDBE",
    "https://lc.cx/qyOzHM",
    "https://lc.cx/IjafWt",
    "https://lc.cx/D0u4sV",
    "https://lc.cx/9QiJ7y",
    "https://lc.cx/76uFDv",
    "https://lc.cx/aLrDDd",
    "https://lc.cx/Gh_sae",
    "https://alwasat.ly/news/libya/418007",
    "https://fr.yna.co.kr/view/AFR20231106001200884",
    "https://world.kbs.co.kr/service/news_view.htm?lang=f&Seq_Code=84321",
    "https://world.kbs.co.kr/service/news_view.htm?lang=f&Seq_Code=84266",
    "https://lc.cx/EdseDv",
    "https://lc.cx/eS3Y44",
    "https://lc.cx/WyuIoF",
    "https://lc.cx/JyERR4",
    "https://www.lineaires.com/les-produits/bovins-la-mhe-progresse",
    "https://lc.cx/aGTRdm",
    "https://lc.cx/RLAU6H",
    "https://news.dayfr.com/sport/2757463.html",
    "https://lc.cx/LSo6o6",
    "https://lc.cx/w8ELu-"
]

# Liste où on stocke les données
data = []

# Boucle sur chaque URL
for url in tqdm(urls):
    try:
        # Étape 1 : télécharger la page web
        response = requests.get(url, timeout=15, headers={'User-Agent': 'Mozilla/5.0'})
        response.raise_for_status()  # lève une erreur si la page est inaccessible
        soup = BeautifulSoup(response.text, "html.parser")

        # Étape 2 : extraire le titre
        titre_tag = soup.find("h1") or soup.find("title")
        titre = titre_tag.get_text(strip=True) if titre_tag else "Titre non trouvé"

        # Étape 3 : extraire le contenu principal
        article = soup.find("article") or soup.find("div", {"class": "content"}) or soup.find("div", {"class": "post"})
        texte = article.get_text(separator=" ", strip=True) if article else ""

        # Étape 4 : détecter la langue
        try:
            langue = detect(texte) if texte else "inconnue"
        except:
            langue = "inconnue"

        # Étape 5 : compter les caractères et mots
        nb_caracteres = len(texte)
        nb_mots = len(texte.split())

        # Étape 6 : chercher la date
        date_tag = soup.find("time")
        date_publication = date_tag.get_text(strip=True) if date_tag else "Non trouvée"

        # Étape 7 : entités nommées (lieux, animaux, etc.)
        doc = nlp(texte)
        lieux = [ent.text for ent in doc.ents if ent.label_ in ["LOC", "GPE"]]
        entites = [ent.text for ent in doc.ents if ent.label_ in ["ORG", "ANIMAL"]]

        # Étape 8 : source probable
        if "facebook.com" in url:
            source = "Réseaux sociaux"
        elif any(k in url for k in ["gouv", "who", "ministere", "wahis", "woah"]):
            source = "Site officiel"
        else:
            source = "Médias"

        # Étape 9 : maladie détectée
        maladies = ["rage", "grippe aviaire", "fièvre aphteuse", "peste porcine", "brucellose", "virus", "MHE", "West Nile"]
        maladie_trouvee = next((m for m in maladies if m.lower() in texte.lower()), "Non détectée")

        # Étape 10 : résumés
        mots = texte.split()
        resume_50 = " ".join(mots[:50])
        resume_100 = " ".join(mots[:100])
        resume_150 = " ".join(mots[:150])

        # Ajouter les infos collectées
        data.append({
            "url": url,
            "titre": titre,
            "texte": texte,
            "langue": langue,
            "nb_caracteres": nb_caracteres,
            "nb_mots": nb_mots,
            "date_publication": date_publication,
            "lieu": ", ".join(set(lieux)),
            "maladie": maladie_trouvee,
            "source": source,
            "resume_50": resume_50,
            "resume_100": resume_100,
            "resume_150": resume_150,
            "entites": ", ".join(set(entites)),
            "erreur": ""
        })

    except Exception as e:
        print(f"❌ Erreur pour {url}: {e}")
        data.append({
            "url": url,
            "titre": "",
            "texte": "",
            "langue": "",
            "nb_caracteres": "",
            "nb_mots": "",
            "date_publication": "",
            "lieu": "",
            "maladie": "",
            "source": "",
            "resume_50": "",
            "resume_100": "",
            "resume_150": "",
            "entites": "",
            "erreur": str(e)
        })

# ✅ Étape finale : sauvegarde du fichier CSV propre pour Excel
df = pd.DataFrame(data)
df.to_csv("news_dataset_utf8.csv", index=False, encoding="utf-8-sig")

print("✅ Dataset créé avec succès : news_dataset_utf8.csv (compatible Excel)")
