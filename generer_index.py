import os
import json
from moteur.indexation import indexer_documents

DOSSIER_DOCS = "docs"  # nom du dossier contenant les fichiers .txt

def charger_documents(dossier):
    documents = {}
    for nom_fichier in os.listdir(dossier):
        if nom_fichier.endswith(".txt"):
            chemin = os.path.join(dossier, nom_fichier)
            with open(chemin, "r", encoding="utf-8") as f:
                contenu = f.read()
                documents[nom_fichier] = contenu
    return documents

if __name__ == "__main__":
    if not os.path.exists(DOSSIER_DOCS):
        print(f"Le dossier '{DOSSIER_DOCS}' n'existe pas. Créez-le et placez-y vos fichiers .txt.")
        exit()

    # 1. Charger les fichiers
    docs = charger_documents(DOSSIER_DOCS)

    # 2. Sauvegarder les documents
    with open("documents.json", "w", encoding="utf-8") as f:
        json.dump(docs, f, indent=2)

    # 3. Créer et sauvegarder l'index
    index = indexer_documents(docs)
    with open("index.json", "w", encoding="utf-8") as f:
        json.dump(index, f, indent=2)

    print("✅ documents.json et index.json générés avec succès.")
