import re
import logging

# Configurer les logs
logging.basicConfig(level=logging.DEBUG, format='%(asctime)s - %(levelname)s - %(message)s')

# Liste de mots vides français
STOPWORDS = {
    "a", "à", "au", "aux", "avec", "ce", "ces", "dans", "de", "des", "du", "en", "entre", "et", 
    "il", "ils", "je", "j'", "la", "le", "les", "leur", "leurs", "lui", "ma", "mais", "me", "même", 
    "mes", "moi", "mon", "nos", "notre", "nous", "ou", "par", "pas", "pour", "qu'", "que", "qui", 
    "s'", "sa", "se", "si", "son", "sur", "ta", "te", "tes", "toi", "ton", "tu", "un", "une", "votre", 
    "vous", "c'", "d'", "l'", "à", "est", "sont", "été", "être", "avoir", "elle"
}

def racine(mot):
    """
    Implémentation d'un stemmer simple pour le français.
    """
    if not isinstance(mot, str):
        logging.warning(f"Input invalide pour racine: {type(mot)}")
        return ""
        
    if len(mot) <= 4:
        logging.debug(f"Stemming: {mot} -> {mot} (mot trop court)")
        return mot
        
    # Suffixes nominaux
    suffixes_nom = [
        "issement", "ement", "tion", "sion", "ance", "ence", "ité", "age", "isme", 
        "aison", "ade", "ure", "eux", "euse", "esse", "erie", "iste", "es", "e", "s"
    ]
    
    # Suffixes verbaux
    suffixes_verbe = [
        "eraient", "eriez", "erait", "erons", "eront", "irent", "issant", "issent", 
        "issons", "issent", "aient", "erait", "irait", "aient", "irent", "irais", 
        "irait", "erons", "eront", "erez", "eras", "tent", "ent", "era", "iez", "ons", 
        "ant", "ait", "ais", "ées", "és", "ée", "er", "ez", "é"
    ]
    
    # Suffixes adjectivaux
    suffixes_adj = [
        "able", "ible", "uble", "ique", "iste", "eux", "ive", "if", "ale", "al", "ables", 
        "ibles", "ubles", "iques", "istes", "eux", "ives", "ifs", "ales", "aux"
    ]
    
    tous_suffixes = suffixes_nom + suffixes_verbe + suffixes_adj
    tous_suffixes.sort(key=len, reverse=True)
    
    for suffixe in tous_suffixes:
        if mot.endswith(suffixe) and len(mot) > len(suffixe) + 2:
            stemmed = mot[:-len(suffixe)]
            logging.debug(f"Stemming: {mot} -> {stemmed} (suffixe: {suffixe})")
            return stemmed
    
    logging.debug(f"Stemming: {mot} -> {mot} (aucun suffixe trouvé)")
    return mot

def normaliser(texte):
    """
    Normalise un texte en le convertissant en minuscules, supprimant les caractères spéciaux,
    filtrant les mots vides et appliquant un stemming basique.
    """
    if not isinstance(texte, str):
        logging.warning(f"Texte invalide: {type(texte)}")
        return []
    
    if not texte or not texte.strip():
        logging.warning("Texte vide ou uniquement espaces")
        return []
    
    logging.debug(f"Texte brut: {texte[:100]}...")
    texte = texte.lower()
    texte = re.sub(r'[^a-zàâçéèêëîïôûùüÿñæœ\s]', ' ', texte)
    texte = re.sub(r'\s+', ' ', texte).strip()
    mots = texte.split()
    logging.debug(f"Mots après split: {mots}")
    
    mots = [m for m in mots if m not in STOPWORDS and len(m) >= 2]
    logging.debug(f"Mots après filtrage: {mots}")
    
    mots_stemmed = [racine(m) for m in mots if m]
    logging.debug(f"Mots après stemming: {mots_stemmed}")
    
    return [m for m in mots_stemmed if len(m) >= 2]