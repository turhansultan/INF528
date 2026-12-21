"""French examples and lookup hints. The graph stores the original English names."""
import re
import unicodedata

EXAMPLES = [
    ("À quelle maison appartient Luna Lovegood et en quelle année est-elle entrée à Poudlard\u00a0?", "Luna Lovegood fait partie de Serdaigle. Elle est entrée à Poudlard en 1992."),
    ("Quelles matières Severus Rogue enseigne-t-il\u00a0?", "Severus Rogue enseigne les potions et la défense contre les forces du Mal."),
    ("Quel acteur a interprété Harry Potter\u00a0?", "D’après Wikidata, Daniel Radcliffe a interprété Harry Potter."),
    ("Drago Malefoy et Nymphadora Tonks ont-ils un lien de parenté\u00a0?", "Oui, ils sont cousins. Leurs mères, Narcissa Malefoy et Andromeda Tonks, sont sœurs. C’est une déduction de la règle R2."),
    ("Qui sont les frères et sœurs de Bill Weasley\u00a0?", "Bill a cinq frères, Charlie, Percy, Fred, George et Ron, et une sœur, Ginny. La règle R1 utilise leurs parents communs."),
    ("Qui dirige la maison de Cedric Diggory\u00a0?", "Cedric Diggory appartient à Poufsouff, la maison que dirige Pomona Chourave."),
    ("Comment Teddy Lupin et Drago Malefoy sont-ils reliés si on suit uniquement les liens parent-enfant\u00a0?", "Teddy Lupin → Nymphadora Tonks → Andromeda Tonks → Cygnus Black ← Narcissa Malefoy ← Drago Malefoy (5 liens CHILD_OF)."),
    ("Quel est le plus court chemin entre Gregory Goyle et Remus Lupin avec seulement les liens FRIEND_OF, CHILD_OF, SIBLING_OF et MARRIED_TO\u00a0?", "Gregory Goyle – FRIEND_OF – Drago Malefoy – CHILD_OF – Narcissa Malefoy – SIBLING_OF (déduction R1) – Andromeda Tonks – CHILD_OF – Nymphadora Tonks – MARRIED_TO – Remus Lupin (5 liens)."),
    ("Quelle est la plus courte chaîne de liens d’amitié, de mariage et de parrainage entre Ginny Weasley et Lily Potter\u00a0?", "Ginny Weasley – MARRIED_TO – Harry Potter – GODFATHER_OF – Sirius Black – FRIEND_OF – James Potter – MARRIED_TO – Lily Potter (4 liens)."),
    ("D’après le graphe enrichi, qui a enseigné la défense contre les forces du Mal\u00a0?", "Gilderoy Lockhart, Quirinus Quirrell, Remus Lupin, Severus Rogue et Dolores Ombrage."),
    ("Quels membres de l’Armée de Dumbledore font partie de Serdaigle dans le graphe enrichi\u00a0?", "Il s’agit de Cho Chang, Luna Lovegood, Padma Patil et Terry Boot."),
    ("Dans le graphe enrichi, quels membres de l’Ordre du Phénix sont aussi des Mangemorts\u00a0?", "Il s’agit de Severus Rogue et Peter Pettigrow."),
    ("Dans le graphe enrichi, quelle maison compte le plus de membres de l’Armée de Dumbledore, Gryffondor ou Poufsouff\u00a0?", "Gryffondor compte 11 membres et Poufsouff en compte 5. L’appartenance de Nymphadora Tonks à l’Armée vient de Wikidata."),
    ("Qui est entré à Poudlard en premier, Cho Chang ou Cedric Diggory\u00a0?", "Cedric Diggory est entré en 1989, avant Cho Chang en 1990."),
    ("Dans le graphe enrichi, combien de Mangemorts appartiennent à Serpentard et à Gryffondor\u00a0?", "Serpentard en compte 7 et Gryffondor un seul, Peter Pettigrow. Les données sur l’appartenance de Lord Voldemort et de Narcissa Malefoy aux Mangemorts viennent de Wikidata.")
]

ALIASES = {
    "Poudlard":"Hogwarts", "Poufsouff":"Hufflepuff", "Serdaigle":"Ravenclaw",
    "Gryffondor":"Gryffindor", "Serpentard":"Slytherin", "Drago Malefoy":"Draco Malfoy",
    "Malefoy":"Malfoy", "Severus Rogue":"Severus Snape", "Rogue":"Snape",
    "Pomona Chourave":"Pomona Sprout", "Peter Pettigrow":"Peter Pettigrew",
    "Dolores Ombrage":"Dolores Umbridge", "Tom Jedusor":"Tom Riddle",
    "Neville Londubat":"Neville Longbottom", "Narcissa Malefoy":"Narcissa Malfoy",
    "Armée de Dumbledore":"Dumbledore's Army", "Ordre du Phénix":"Order of the Phoenix",
    "Mangemorts":"Death Eaters", "défense contre les forces du Mal":"Defence Against the Dark Arts",
}
HINTS = {
    'maison':'house', 'membre|armee|ordre du phenix|mangemort|appartien':'member',
    'acteur|actrice|incarn|interpret|joue|role|comedien':'actor',
    'enseigne|matiere|cours|professeur':'teach', 'frere|soeur|fratrie':'sibling',
    r'parente\b|apparent|famille':'related parent married', 'cousin':'cousin',
    'mere|pere|fils|fille|enfant|parents?\\b':'parent', 'ancetre|descend|grand[- ]':'ancestor',
    r'ami(?:e?s?\b|tie)':'friend', 'mariage|marie|epou':'marriage', 'parrain|filleul':'godfather',
    'dirige la maison|responsable de la maison|directeur de la maison|directrice de la maison':'head of house',
    'dirige|mene':'leader', 'directeur|directrice':'headmaster', 'fonde|fondateur|fondatrice':'founder',
    'eleve|etudiant':'student', 'fantome':'ghost', 'rival':'rival', 'ennemi':'enemy',
    'annee|entre a poudlard|entree a poudlard|commence':'year',
    'premier|avant|plus tot':'earlier year', 'naissance|ne a|nee a':'birth',
    'sexe|genre':'gender', 'poste':'position','chemin|chaine|relies|liens':'path',
    'uniquement|seulement|chaine':'only',
}

def fold(text):
    return ''.join(c for c in unicodedata.normalize('NFD', text.lower())
                   if not unicodedata.combining(c)).replace('œ','oe')

def aliases(plain):
    return [(fr, en) for fr, en in ALIASES.items()
            if re.search(r'\b' + re.escape(fold(fr)) + r'\b', plain)]


def hints(text):
    plain = fold(text)
    words = [v for k,v in HINTS.items() if re.search(r'\b(?:'+k+')', plain)]
    words.extend(en.lower() for _, en in aliases(plain))
    return ' '.join(words)

def french_names(text):
    for fr,en in ALIASES.items():
        text = re.sub(r'\b'+re.escape(en)+r'\b', fr, text)
    return text


def query_guide(question):
    names = ", ".join(f"{fr} = {en}" for fr, en in aliases(fold(question)))
    guide = "The question may be in French. Use original English names in Cypher."
    return guide + (" French equivalents: " + names if names else "")
