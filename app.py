import os
import json
from flask import Flask, request, render_template, redirect, url_for, flash
from werkzeug.utils import secure_filename
import logging
from moteur.indexation import indexer_documents
from moteur.recherche import rechercher_documents

logging.basicConfig(level=logging.DEBUG, format='%(asctime)s - %(levelname)s - %(message)s')

UPLOAD_FOLDER = 'uploaded'
INDEX_FILE = 'tfidf_index.json'
ALLOWED_EXTENSIONS = {'txt'}

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024
app.secret_key = 'moteur_recherche_secret_key'

documents = {}
tfidf_index = {}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/')
def selection():
    return render_template('selection.html')

@app.route('/indexer', methods=['POST'])
def indexer():
    global documents, tfidf_index
    
    try:
        files = request.files.getlist('fichiers')
        if not files or files[0].filename == '':
            logging.error("Aucun fichier sélectionné")
            return render_template('selection.html', error="Aucun fichier sélectionné")
            
        documents.clear()
        os.makedirs(UPLOAD_FOLDER, exist_ok=True)

        uploaded_filenames = []
        for file in files:
            filename = secure_filename(file.filename)
            if not allowed_file(filename):
                logging.error(f"Fichier non autorisé: {filename}")
                return render_template('selection.html', error="Seuls les fichiers .txt sont acceptés")
                
            path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(path)
            try:
                with open(path, 'r', encoding='utf-8') as f:
                    content = f.read()
                    if content.strip():
                        documents[filename] = content
                        uploaded_filenames.append(filename)
                        logging.info(f"Fichier chargé: {filename}, {len(content)} caractères")
                    else:
                        logging.warning(f"Fichier vide: {filename}")
            except UnicodeDecodeError:
                logging.error(f"Erreur d'encodage: {filename}")
                return render_template('selection.html', error=f"Erreur d'encodage dans le fichier {filename}")

        if not documents:
            logging.error("Aucun document valide à indexer")
            return render_template('selection.html', error="Aucun document valide à indexer")
            
        logging.info(f"Fichiers uploadés: {uploaded_filenames}")
        logging.info(f"Indexation de {len(documents)} documents: {list(documents.keys())}")
        tfidf_index = indexer_documents(documents)

        if not isinstance(tfidf_index, dict) or 'index' not in tfidf_index:
            logging.error("Format de l'index invalide")
            return render_template('selection.html', error="Échec de l'indexation : format de l'index invalide")
            
        index_to_save = tfidf_index['index']
        if not index_to_save or all(not terms for terms in index_to_save.values()):
            logging.error("Index TF-IDF vide ou invalide")
            return render_template('selection.html', error="Échec de l'indexation : aucun terme indexé")
            
        # Log unique terms for debugging
        unique_terms = set(term for doc in index_to_save.values() for term in doc.keys())
        logging.info(f"Termes uniques indexés: {sorted(unique_terms)}")
        logging.info(f"Index créé avec {len(index_to_save)} documents: {list(index_to_save.keys())}")
        with open(INDEX_FILE, 'w', encoding='utf-8') as f:
            json.dump(index_to_save, f, ensure_ascii=False, indent=2)

        return redirect(url_for('visualisation'))
    except Exception as e:
        logging.error(f"Erreur lors de l'indexation: {str(e)}", exc_info=True)
        return render_template('selection.html', error=f"Erreur: {str(e)}")

@app.route('/visualisation')
def visualisation():
    try:
        with open(INDEX_FILE, 'r', encoding='utf-8') as f:
            index = json.load(f)
        if not index:
            logging.error("Index vide")
            return render_template('selection.html', error="L'index est vide. Veuillez indexer des documents.")
        
        # Prepare data for visualisation
        index_data = {
            'documents': list(index.keys()),
            'terms': sorted(set(term for doc in index.values() for term in doc.keys())),
            'tfidf': index
        }
        logging.info(f"Index chargé pour visualisation: {len(index)} documents")
        return render_template('visualisation.html', index_data=index_data)
    except FileNotFoundError:
        logging.error("Fichier d'index non trouvé")
        return redirect(url_for('selection'))
    except Exception as e:
        logging.error(f"Erreur lors de la visualisation: {str(e)}", exc_info=True)
        return render_template('selection.html', error=f"Erreur lors de la visualisation: {str(e)}")

@app.route('/recherche')
def recherche():
    return render_template('recherche.html')

@app.route('/resultats', methods=['POST'])
def resultats():
    try:
        query = request.form['requete']
        mode = request.form['mode']
        
        if not query.strip():
            logging.error("Requête vide")
            return render_template('recherche.html', error="La requête ne peut pas être vide")
        
        try:
            with open(INDEX_FILE, 'r', encoding='utf-8') as f:
                index = json.load(f)
                if not index:
                    logging.error("Index vide")
                    return render_template('recherche.html', 
                                          error="L'index est vide. Veuillez indexer des documents d'abord.")
        except FileNotFoundError:
            logging.error("Fichier d'index non trouvé")
            return redirect(url_for('selection'))

        logging.info(f"Recherche pour: '{query}' avec mode: {mode}, index: {len(index)} documents")
        resultats = rechercher_documents(query, index, mode)
        
        if not resultats or all(score == 0 for doc, score in resultats):
            logging.warning("Aucun résultat pertinent trouvé")
            return render_template('recherche.html', 
                                  error="Aucun document pertinent trouvé. Essayez une autre requête.", 
                                  requete=query, 
                                  mode=mode)
        
        logging.info(f"Résultats ({len(resultats)}): {resultats}")
        return render_template('recherche.html', resultats=resultats, requete=query, mode=mode)
    except Exception as e:
        logging.error(f"Erreur lors de la recherche: {str(e)}", exc_info=True)
        return render_template('recherche.html', error=f"Erreur lors de la recherche: {str(e)}")

if __name__ == '__main__':
    app.run(debug=True)