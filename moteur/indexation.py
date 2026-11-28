import math
from moteur.pretraitement import normaliser
import logging

# Configurer les logs pour la console
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logging.info("Démarrage de indexation.py")

def indexer_documents(documents):
    """
    Indexe une collection de documents en utilisant TF-IDF.
    
    Args:
        documents (dict): Dictionnaire {nom_document: contenu_texte}
        
    Returns:
        dict: Index avec {nom_document: {terme: score_tfidf}} pour compatibilité,
              plus 'tf', 'idf', 'tfidf' pour l'affichage
    """
    if not documents:
        logging.warning("Aucun document fourni pour l'indexation")
        return {"index": {}, "tf": {}, "idf": {}, "tfidf": {}, "documents": []}
        
    # Filtrer les documents valides
    valid_documents = {nom: contenu for nom, contenu in documents.items() if contenu.strip()}
    N = len(valid_documents)
    logging.info(f"Indexation de {N} documents: {list(valid_documents.keys())}")
    
    tf = {}
    df = {}
    index = {}
    
    for nom, contenu in valid_documents.items():
        if not isinstance(contenu, str):
            logging.warning(f"Contenu invalide pour {nom}: {type(contenu)}")
            index[nom] = {}
            tf[nom] = {}
            continue
            
        mots = normaliser(contenu)
        
        if not mots:
            logging.warning(f"Document {nom} est vide après normalisation")
            index[nom] = {}
            tf[nom] = {}
            continue
            
        term_counts = {}
        for mot in mots:
            term_counts[mot] = term_counts.get(mot, 0) + 1
        
        tf_doc = {}
        doc_length = len(mots)
        for mot, count in term_counts.items():
            tf_doc[mot] = count / doc_length if doc_length > 0 else 0
        
        for mot in term_counts:
            df[mot] = df.get(mot, 0) + 1
        
        tf[nom] = tf_doc
        index[nom] = {}
        logging.debug(f"TF pour {nom}: {tf_doc}")
    
    idf = {}
    for mot in df:
        idf[mot] = math.log2(N / df[mot]) if df[mot] > 0 else 0
    
    tfidf = {}
    for nom in tf:
        for mot, freq in tf[nom].items():
            index[nom][mot] = freq * idf[mot]
            if mot not in tfidf:
                tfidf[mot] = {}
            tfidf[mot][nom] = index[nom][mot]
        logging.debug(f"TF-IDF pour {nom}: {index[nom]}")
    
    tf_formatted = {}
    for doc_id, doc_name in enumerate(valid_documents.keys()):
        tf_formatted[doc_id] = tf.get(doc_name, {})
    
    result = {
        "index": index,
        "tf": tf_formatted,
        "idf": idf,
        "tfidf": tfidf,
        "documents": list(valid_documents.keys())
    }
    
    logging.info(f"Index créé avec {len(index)} documents: {list(index.keys())}")
    return result