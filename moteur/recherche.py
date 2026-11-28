import math
from moteur.pretraitement import normaliser
import logging

# Configurer les logs
logging.basicConfig(level=logging.DEBUG, format='%(asctime)s - %(levelname)s - %(message)s')

def cosinus(vec1, vec2):
    """
    Calcule la similarité cosinus entre deux vecteurs.
    """
    # Obtenir les clés communes aux deux vecteurs
    inter = set(vec1) & set(vec2)
    logging.debug(f"Termes communs: {inter}")
    
    # Si aucun terme commun, retourner 0
    if not inter:
        logging.debug("Aucun terme commun, similarité = 0")
        return 0
    
    # Calculer le produit scalaire
    num = sum(vec1[m] * vec2[m] for m in inter)
    
    # Calculer les normes des vecteurs
    norm1 = math.sqrt(sum(v**2 for v in vec1.values()))
    norm2 = math.sqrt(sum(v**2 for v in vec2.values()))
    
    # Éviter la division par zéro
    if norm1 == 0 or norm2 == 0:
        logging.debug("Norme nulle, similarité = 0")
        return 0
        
    sim = num / (norm1 * norm2)
    logging.debug(f"Similarité cosinus: {sim}")
    return sim

def euclidienne(vec1, vec2):
    """
    Calcule une mesure de similarité basée sur la distance euclidienne.
    Plus la valeur est proche de 1, plus les vecteurs sont similaires.
    """
    # Obtenir l'union des clés
    union = set(vec1) | set(vec2)
    logging.debug(f"Union des termes: {union}")
    
    # Si l'union est vide, retourner 0
    if not union:
        logging.debug("Union vide, similarité = 0")
        return 0
    
    # Calculer la distance euclidienne
    distance = sum((vec1.get(k, 0) - vec2.get(k, 0))**2 for k in union)
    distance = math.sqrt(distance)
    
    # Convertir en similarité (1 = identique, 0 = très différent)
    similarity = 1 / (1 + distance)
    logging.debug(f"Distance euclidienne: {distance}, Similarité: {similarity}")
    return similarity

def requete_vers_vecteur(requete):
    """
    Convertit une requête en vecteur TF (sans IDF).
    Les IDF seront calculés ou utilisés séparément.
    """
    mots = normaliser(requete)
    
    # Si la requête est vide après normalisation
    if not mots:
        logging.warning("Requête vide après normalisation")
        return {}
        
    # Calculer les TF pour la requête
    tf = {}
    for mot in mots:
        tf[mot] = tf.get(mot, 0) + 1
    
    total = len(mots)
    for mot in tf:
        tf[mot] /= total
    
    logging.debug(f"Vecteur TF de la requête: {tf}")
    return tf

def rechercher_documents(requete, index, mode):
    """
    Recherche des documents pertinents pour une requête donnée.
    
    Args:
        requete (str): La requête de l'utilisateur
        index (dict): L'index TF-IDF des documents
        mode (str): "cosinus" ou "euclidienne" pour la mesure de similarité
        
    Returns:
        list: Liste triée de tuples (nom_document, score)
    """
    logging.info(f"Recherche pour requête: '{requete}', mode: {mode}")
    
    # Si l'index est vide
    if not index:
        logging.warning("Index vide, aucun résultat")
        return []
    
    # Convertir la requête en vecteur TF
    query_vec = requete_vers_vecteur(requete)
    
    # Si la requête est vide après normalisation
    if not query_vec:
        logging.warning("Aucun terme significatif dans la requête")
        return [(doc, 0.0) for doc in index]
    
    # Collecter tous les termes de l'index pour calculer l'IDF
    all_docs = set(index.keys())
    doc_freq = {}  # Fréquence documentaire de chaque terme
    
    for doc in index:
        for term in index[doc]:
            doc_freq[term] = doc_freq.get(term, 0) + 1
    
    # Calculer l'IDF pour chaque terme de la requête
    query_tfidf = {}
    for term in query_vec:
        # Si le terme est dans l'index
        if term in doc_freq:
            idf = math.log2(len(all_docs) / doc_freq[term])
            query_tfidf[term] = query_vec[term] * idf
        else:
            # Si le terme n'est pas dans l'index, poids minimal réduit
            query_tfidf[term] = query_vec[term] * 0.01
    logging.debug(f"Vecteur TF-IDF de la requête: {query_tfidf}")
    
    # Calculer les scores pour chaque document
    scores = []
    for doc_name, doc_vector in index.items():
        if mode == "cosinus":
            score = cosinus(query_tfidf, doc_vector)
        else:  # mode == "euclidienne"
            score = euclidienne(query_tfidf, doc_vector)
        scores.append((doc_name, score))
        logging.debug(f"Score pour {doc_name}: {score}")
    
    # Trier les résultats par score décroissant
    sorted_scores = sorted(scores, key=lambda x: x[1], reverse=True)
    logging.info(f"Résultats triés: {sorted_scores}")
    return sorted_scores