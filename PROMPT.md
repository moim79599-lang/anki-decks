# Prompt pour (re)générer le deck Anki « Chinois Duolingo S6 — Ordre des mots »

Copie le texte ci-dessous tel quel dans une nouvelle session. Si le dépôt existe déjà, précise en plus :
« Les phrases déjà générées sont dans src/*.json de ce dépôt : considère tout leur vocabulaire (base + mots nouveaux) comme déjà appris et ne réintroduis jamais un mot comme "nouveau" s'il y figure. »

---

## Le prompt

Crée-moi un deck Anki (fichier `.apkg`) d'exercices de remise en ordre de mots chinois, façon Duolingo, **sans addon** (JS intégré au modèle de carte).

### Structure du deck
- Un paquet parent « Chinois Duolingo S6 — Ordre des mots » avec **40 sous-paquets** (un par unité, nommés `U01 — <thème>`, etc.).
- **7 phrases par unité** → 280 cartes, une carte = une phrase.
- Type de note « Remise en ordre » avec les champs : `Thème`, `Français`, `Mots` (mots chinois séparés par espaces, stockés mélangés), `Réponse` (phrase naturelle avec ponctuation), `Alternatives` (autres ordres corrects, séparés par ` ; `), `Nouveau mot`, `Pinyin`, `Sens`, `Audio` (champ **vide** ; le modèle affiche `{{Audio}}` pour que mon son se joue quand je l'ajoute moi-même).

### Fonctionnement de la carte (recto)
- Affiche : thème, phrase française, et l'indice « nouveau mot » (hanzi + pinyin + sens).
- Les mots sont des boutons (chips) **re-mélangés à chaque révision** (JavaScript dans le template : shuffle au rendu, clic pour déplacer entre zone de réponse et réserve, boutons **Vérifier** / **Recommencer** / **Révéler**).
- La vérification compare la chaîne formée après suppression des espaces et de la ponctuation (`，。！？、：；…`) avec la `Réponse` **et** chaque `Alternatives` : tout ordre listé est accepté.
- Passer les champs au template via un div caché (`Mots§Réponse§Alternatives`) lu par le script.
- Verso (template indépendant) : phrase française, réponse, alternatives, nouveau mot + pinyin + sens, champ Audio.

### Règles de contenu
1. Thèmes = les 40 unités Duolingo Section 6 listées à la fin de ce prompt.
2. Vocabulaire de base : **HSK5 et plus simple** (HSK1-4). Les mots au-delà du HSK5 ou propres au thème sont les « mots nouveaux ».
3. **Exactement 1 nouveau mot par phrase** (hanzi + pinyin + sens en français).
4. **Progression cumulative** :
   - à l'intérieur d'une unité, la phrase n ne peut utiliser que le vocabulaire de base + les mots nouveaux des phrases 1→n-1 + son propre nouveau mot ;
   - **sur tout le deck** : chaque mot nouveau est introduit une seule fois (280 mots nouveaux uniques), et **aucune phrase ne doit contenir un mot nouveau avant la phrase qui l'introduit**.
5. Chaque phrase doit être vérifiable : la concaténation des `Mots` (sans espaces ni ponctuation) = la `Réponse` sans ponctuation.
6. Chaque `Alternatives` doit être une **permutation exacte** des mêmes mots (ex. mise en topic : « 昨天的仪式，所有的来宾都出席了。 »), sinon ne pas en mettre. Vise des alternatives sur ~40 % des phrases.
7. Varier les structures : 把/被, temps en tête, topics, questions, compléments de lieu, 等.
8. Générer avec `genanki` (Python) : guid stable basé sur unité+phrase française, tags `S6` et `Uxx`, ids de modèle/paquets fixes.

### Vérifications obligatoires avant livraison (le script doit échouer si ça rate)
- 280 notes, 40 sous-paquets, exactement 7 notes par unité, 0 doublon.
- Cohérence Mots/Réponse pour chaque carte.
- Alternatives = permutations exactes.
- Unicité des 280 mots nouveaux ; aucun mot nouveau utilisé avant son introduction.
- Champ Audio vide partout.
- Exporter aussi `vocabulaire_appris.md` : liste cumulative des mots nouveaux, groupée par unité, avec pinyin et sens.

### Livraison
Pousser sur le dépôt GitHub `moim79599-lang/anki-decks` : le `.apkg` à la racine, les sources dans `src/`, le `vocabulaire_appris.md`, et ouvrir une pull request.

### Les 40 thèmes
1 Saluer lors d'événements formels · 2 Remplir et tamponner des documents · 3 Discuter avec les invités d'un mariage · 4 Parler des traditions de mariage · 5 Parler de l'artisanat traditionnel · 6 Trouver des solutions au changement climatique · 7 Parler des moyens de réduire la pollution · 8 Climat et agriculture · 9 Rejoindre un groupe climat local · 10 Parler de l'environnement · 11 Célébrer ses réussites · 12 Parler des voitures électriques · 13 Raconter une sortie shopping · 14 Parler des prix gagnés · 15 Discuter des résultats d'une compétition · 16 Faire un nouveau plan de recyclage · 17 Expliquer les règles de recyclage · 18 Recyclage et déchets (1) · 19 Trier les recyclables · 20 Recyclage et déchets (2) · 21 Commander et parler des saveurs · 22 Choisir les ingrédients et cuisiner · 23 Cuisine et nourriture (1) · 24 Cuisine et nourriture (2) · 25 Préférences alimentaires · 26 Suivre les règles de sécurité · 27 Déplacer des meubles en sécurité · 28 Règles de sécurité au labo · 29 Sécurité à l'atelier · 30 Expliquer un problème de sécurité · 31 Cadeaux traditionnels · 32 Choisir et emballer un cadeau en soie · 33 Idées de cadeaux faits main · 34 Choisir et emballer un cadeau d'anniversaire · 35 Parler de l'artisanat fait main · 36 L'avancement du rapport · 37 Classer les fichiers du club · 38 Planifier le projet de groupe · 39 Présenter les données du projet · 40 Brouillons et travail de groupe
