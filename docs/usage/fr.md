# Biomedical Review Studio v7.1 · Guide d’utilisation

[English](../../USAGE.md) · [简体中文](zh-CN.md) · [繁體中文](zh-TW.md) · [日本語](ja.md) · [한국어](ko.md) · [Español](es.md) · **Français** · [Deutsch](de.md) · [Português (Brasil)](pt-BR.md)

[Télécharger le module](https://github.com/CHENHANGCN/biomedical-review-studio/releases/download/v7.1/biomedical-review-studio-v7.1.zip) · [Installation dans Codex](https://learn.chatgpt.com/docs/build-skills) · [Dépôt](../../README.md) · [Guide hors ligne](https://github.com/CHENHANGCN/biomedical-review-studio/releases/download/v7.1/biomedical-review-studio-v7.1-guide.html)

Ce module accompagne la rédaction de revues narratives en biomédecine. Si vous avez un sujet, commencez à la section 2. Pour retravailler un texte, passez à la section 3. Pour répondre aux évaluateurs, consultez la section 5.

## 1. Installation et premier essai

Décompressez l’archive ZIP de la version 7.1 et placez le dossier `biomedical-review-studio` complet dans le répertoire des compétences de Codex. Pour une installation personnelle, vérifiez la présence de `~/.agents/skills/biomedical-review-studio/SKILL.md`. Sous Windows, ~ désigne votre dossier utilisateur. Si le module reste introuvable, vérifiez que deux dossiers de même nom ne sont pas imbriqués, puis relancez Codex.

Par défaut, les échanges se font en chinois. La révision conserve la langue du texte initial. Un nouveau manuscrit est rédigé en anglais, sauf indication contraire. Vous pouvez choisir des langues distinctes pour le texte et les notes. Copiez dans Codex la consigne souhaitée.

Essayez ces deux consignes à la suite dans la même conversation. Les données sont fictives. Aucun fichier ni accès à Internet n’est nécessaire.

### Comparer deux résultats

```text
$biomedical-review-studio
À partir de ces seules données simulées, rédigez deux phrases de résultats en français.
Conservez les repères des sources.
[A] En janvier, 12 personnes ont transmis 60 mesures de pression artérielle prises à
domicile.
[B] En février, 18 personnes ont transmis 90 mesures.
Comparez le total et le nombre moyen de mesures par personne ayant transmis des données.
```

> Le total passe de 60 à 90. La moyenne reste de 5 mesures par personne les deux mois.

### Corriger un chiffre

```text
$biomedical-review-studio
Correction de la source fictive [B]. En février, 15 personnes ont transmis les 90
mesures.
Réécrivez les deux phrases en français. Conservez les constats toujours valables.
N’ajoutez aucune valeur de pression artérielle.
```

> La moyenne de février passe à 6 et le total reste de 90. Les participants peuvent différer d’un mois à l’autre. Les valeurs de pression artérielle ne sont pas indiquées.

## 2. Du sujet à la rédaction

Adaptez le thème à votre projet. Comparez les angles possibles, puis reprenez la question retenue à l’étape suivante. Les recherches en ligne dépendent des outils disponibles et des droits d’accès aux sources.

### Choisir une question

```text
$biomedical-review-studio
Préparez une revue narrative en français sur l’automesure tensionnelle à domicile,
destinée aux médecins généralistes.
Comparez deux questions. Qui continue à consigner ses mesures au fil du temps ? Un
retour sur les résultats améliore-t-il le contrôle tensionnel ?
Pour chaque question, proposez les comparaisons utiles, des requêtes en anglais et un
résultat qui modifierait l’interprétation. Ne rédigez pas encore le texte.
```

### Rechercher et structurer

```text
$biomedical-review-studio
Cherchez en ligne des travaux sur le retour d’information après automesure tensionnelle.
Comparez les synthèses récentes et les études originales. Privilégiez celles qui font
varier le retour tout en gardant le même protocole de mesure.
Présentez en français les sources, les passages consultés, les résultats contradictoires
et le plan révisé. Sans accès en ligne, donnez uniquement la stratégie de recherche.
```

### Rédiger une section

```text
$biomedical-review-studio
Utilisez uniquement les articles joints pour rédiger en français une section destinée
aux généralistes sur les modalités de retour des résultats.
Distinguez la fréquence des relevés du contrôle tensionnel. Expliquez les liens entre
les résultats des études. Placez les références au plus près des affirmations. Signalez
les lacunes après le texte.
```

## 3. Révision, traduction et mise à jour

Joignez le passage et ses références. La révision courante préserve le sens, le découpage et les limites utiles à l’interprétation. Pour une intervention minimale, demandez de corriger seulement l’orthographe et la ponctuation.

### Améliorer le style sans allonger

```text
$biomedical-review-studio
Améliorez le style de la section 6.2 jointe dans sa langue d’origine. Reliez les
résultats qui s’éclairent mutuellement et regroupez les réserves répétitives.
Conservez les chiffres, les citations et les nuances qui modifient l’interprétation.
Renvoyez uniquement le texte révisé.
```

### Traduire

```text
$biomedical-review-studio
Traduisez la section jointe en anglais scientifique. Respectez les paragraphes, les
unités, les négations, les références et le degré d’incertitude.
Expliquez les termes ambigus en français dans une note distincte après la traduction.
```

### Intégrer de nouveaux résultats

```text
$biomedical-review-studio
Relisez le manuscrit à la lumière du nouvel article, sans changer sa longueur. Gardez
les comparaisons utiles et retirez les explications qui ont perdu leur fondement.
Vérifiez le titre, le résumé, les légendes et la conclusion. Conservez la langue du
manuscrit et indiquez séparément, en français, quel résultat a modifié l’interprétation.
```

## 4. Vérifier les citations et les figures

Joignez le manuscrit, la bibliographie et les articles disponibles. Pour les figures, fournissez les images originales et leurs légendes. Une fois la publication identifiée, vérifiez ce qu’elle permet d’affirmer.

### Vérifier une citation

```text
$biomedical-review-studio
Examinez les citations de la section 3 jointe, phrase par phrase. Vérifiez séparément
l’identité de l’article, les corrections ou rétractations et l’appui apporté à chaque
affirmation.
Donnez en français la phrase, le passage source, votre appréciation et une proposition
de révision. Distinguez résumé seul, texte intégral inaccessible et échec de la requête.
Repérez les numéros manquants et les références à compléter.
```

### Examiner une figure

```text
$biomedical-review-studio
Comparez chaque flèche de la figure 2 avec la légende et le texte. Repérez les
associations représentées comme des effets causaux.
Donnez en français la source et une correction précise pour chaque cas. Si seule la
légende est lisible, indiquez la portée de votre vérification.
```

## 5. Évaluation simulée et réponse à la revue

Ne transmettez que les documents dont le partage est autorisé et retirez les identifiants des patients. La simulation ne remplace pas l’évaluation par les pairs. Pour une révision réelle, joignez la décision éditoriale, les commentaires originaux et une version dont les passages sont faciles à repérer.

### Demander une évaluation simulée

```text
$biomedical-review-studio
Faites examiner indépendamment la même version du manuscrit, des figures, des tableaux
et des références par quatre évaluateurs virtuels.
Répartissez les axes entre originalité, données et méthodes, mécanismes et
généralisation, argumentation et rédaction. Présentez en français les rapports
individuels, les désaccords et les priorités. Laissez le texte intact.
Si les contextes ne peuvent pas être isolés, précisez qu’il s’agit d’une lecture
préliminaire par un seul modèle selon quatre perspectives.
```

### Répondre aux évaluateurs

```text
$biomedical-review-studio
Révisez le manuscrit en anglais en suivant la décision éditoriale et les commentaires
joints. Vérifiez chaque modification et préparez une lettre de réponse point par point
en anglais.
Conservez la numérotation initiale. Citez exactement les passages modifiés et
localisez-les. Si les numéros de ligne varient, indiquez la section et les premiers mots
du paragraphe.
Dans une note en français aux auteurs, recensez les points en suspens et les motifs de
désaccord. N’annoncez aucune modification non effectuée.
```

---

Avant l’envoi, vérifiez les chiffres essentiels, les sources et les consignes de la revue. Un texte dont les références sont incomplètes reste un brouillon. Les revues systématiques et les méta-analyses exigent des méthodes adaptées de recherche, de sélection et de synthèse.

---

[English](../../USAGE.md) · [简体中文](zh-CN.md) · [繁體中文](zh-TW.md) · [日本語](ja.md) · [한국어](ko.md) · [Español](es.md) · **Français** · [Deutsch](de.md) · [Português (Brasil)](pt-BR.md)
