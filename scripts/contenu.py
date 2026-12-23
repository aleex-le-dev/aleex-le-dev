"""Tout ce qui se modifie facilement : textes, projets et technologies."""

LOGIN = "aleex-le-dev"

HERO = {
    "mot": "SALUT ALEX",
    "phrase": ["Quand il me manque un outil,", "je le crée."],
    "bandeau": ["Applications web", "Utilitaires Windows", "Applications mobiles",
                "Assistants IA", "Extensions Chrome", "Made in France"],
}

A_PROPOS = {
    "titre": ["Bonjour,", "moi c'est Alex."],
    "texte": "Concepteur développeur d'applications en France. "
             "Mes projets personnels naissent presque tous d'un besoin concret.",
    "tags": ["CDA · bac +3/4", "Développeur web · bac +2"],
}

VEDETTE = {
    "nom": "Envers",
    "texte": "Le langage de calcul qui marche dans les deux sens",
    "image": "envers.png",
}

# Pictogrammes : « # » = point allumé, « . » = point éteint.
PROJETS = [
    {"slug": "cineradar", "nom": "CinéRadar", "genre": "Films et séries", "techno": "PWA", "picto": [
        "##..##..##..",
        ".##..##..##.",
        "############",
        "#..........#",
        "#....#.....#",
        "#...###....#",
        "#..#####...#",
        "#...###....#",
        "#....#.....#",
        "#..........#",
        "############"]},
    {"slug": "futuro-budget", "nom": "Futuro Budget", "genre": "Finances", "techno": "TypeScript", "picto": [
        ".........###",
        "..........##",
        ".........#.#",
        "........#...",
        "...#...#....",
        "..#.#.#.....",
        ".#...#......",
        "#...........",
        "............",
        "##.##.##.##.",
        "##.##.##.##."]},
    {"slug": "alex-drive", "nom": "Alex Drive", "genre": "Vidéothèque", "techno": "React", "picto": [
        "############",
        "#..........#",
        "#...#......#",
        "#...###....#",
        "#...#####..#",
        "#...###....#",
        "#...#......#",
        "#..........#",
        "############",
        "............",
        "...######..."]},
    {"slug": "alex-toolkit", "nom": "Alex Toolkit", "genre": "Windows", "techno": "C#", "picto": [
        "#####..#####",
        "#####..#####",
        "#####..#####",
        "#####..#####",
        "............",
        "...........#",
        "#####.....##",
        "#####.#..##.",
        "#####.####..",
        "#####..##...",
        "............"]},
    {"slug": "gemini", "nom": "Delete All Gemini", "genre": "Nettoyage", "techno": "JavaScript", "picto": [
        "....####....",
        "############",
        "............",
        ".##########.",
        ".#........#.",
        ".#.#.##.#.#.",
        ".#.#.##.#.#.",
        ".#.#.##.#.#.",
        ".#.#.##.#.#.",
        ".#........#.",
        ".##########."]},
    {"slug": "murmure", "nom": "Murmure", "genre": "Talkie-walkie", "techno": "Kotlin", "picto": [
        "......#.....",
        "......#.....",
        "...#..#.....",
        "...#..#..#..",
        "#..#..#..#..",
        "#..#..#..#.#",
        "#..#..#..#..",
        "...#..#..#..",
        "...#..#.....",
        "......#.....",
        "......#....."]},
    {"slug": "t9", "nom": "T9 Autocorrect", "genre": "Extension IA", "techno": "Chrome", "picto": [
        "....##......",
        "...#..#.....",
        "...#..#.....",
        "..######....",
        "..#....#....",
        "..#....#....",
        "............",
        "..........##",
        ".......#.##.",
        "#######.##..",
        "............"]},
    {"slug": "jarvis-windows", "nom": "JARVIS Windows", "genre": "Assistant vocal", "techno": "IA", "picto": [
        "....####....",
        "..##....##..",
        ".#........#.",
        ".#..####..#.",
        "#..######..#",
        "#..######..#",
        "#..######..#",
        ".#..####..#.",
        ".#........#.",
        "..##....##..",
        "....####...."]},
    {"slug": "jarvis-linux", "nom": "JARVIS Linux", "genre": "Assistant vocal", "techno": "Python", "picto": [
        "############",
        "#..........#",
        "#.#........#",
        "#..#.......#",
        "#...#......#",
        "#..#.......#",
        "#.#..####..#",
        "#..........#",
        "############",
        "............",
        "..########.."]},
]

# (nom, fichier de scripts/icons ou None pour écrire le nom court)
STACK = [("TypeScript", "typescript"), ("JavaScript", "javascript"), ("React", "react"),
         ("Next.js", "nextdotjs"), ("Node.js", "nodedotjs"), ("Tailwind CSS", "tailwindcss"),
         ("Python", "python"), ("Kotlin", "kotlin"), ("C#", None)]
