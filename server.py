from http.server import SimpleHTTPRequestHandler, HTTPServer
import os
import json
from urllib.parse import parse_qs
from moteur.pretraitement import normaliser
from moteur.indexation import indexer_collection
from moteur.recherche import rechercher_documents

class MonHandler(SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/":
            self.path = "/templates/index.html"
        elif self.path == "/visualisation":
            self.path = "/templates/visualisation.html"
        elif self.path == "/recherche":
            self.path = "/templates/recherche.html"
        return super().do_GET()

    def do_POST(self):
        if self.path == "/indexer":
            self.indexer_documents()
        elif self.path == "/traiter_recherche":
            self.traiter_recherche()
        else:
            self.send_error(404, "Page non trouvée")

    def indexer_documents(self):
        from moteur.indexation import indexer_collection
        docs = {}
        for nom in os.listdir("documents"):
            if nom.endswith(".txt"):
                with open(os.path.join("documents", nom), "r", encoding="utf-8") as f:
                    docs[nom] = f.read()
        index = indexer_collection(docs)
        with open("index.json", "w", encoding="utf-8") as f:
            json.dump(index, f)
        self.send_response(302)
        self.send_header("Location", "/visualisation")
        self.end_headers()

    def traiter_recherche(self):
        longueur = int(self.headers["Content-Length"])
        body = self.rfile.read(longueur).decode("utf-8")
        donnees = parse_qs(body)
        requete = donnees["requete"][0]
        mode = donnees["mode"][0]

        with open("index.json", "r", encoding="utf-8") as f:
            index = json.load(f)

        resultats = rechercher_documents(requete, index, mode)
        contenu_html = "<h1>Résultats de la recherche</h1><ul>"
        for nom, score in resultats:
            contenu_html += f"<li>{nom} : {score:.4f}</li>"
        contenu_html += "</ul><a href='/recherche'>Nouvelle recherche</a>"

        self.send_response(200)
        self.send_header("Content-type", "text/html")
        self.end_headers()
        self.wfile.write(contenu_html.encode())

httpd = HTTPServer(("localhost", 8000), MonHandler)
print("Serveur lancé sur http://localhost:8000")
httpd.serve_forever()
