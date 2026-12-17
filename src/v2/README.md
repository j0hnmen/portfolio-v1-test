# nabilamara.com — v2 (socle)

Source du site v2. Le site publié est dans `/v2/` (généré, ne pas éditer à la main le CSS).

## Construire
```
npm install
node tools/codemod.mjs   # recale le CSS hérité (legacy/) sur les tokens -> css/10..30
node build.mjs           # assemble css/*.css -> v2/assets/app.css et met à jour les <link>
```

## Fichiers CSS (dans l'ordre de chargement)
| Fichier | Rôle |
|---|---|
| `css/10-site.css`, `20-content.css`, `30-system.css` | CSS hérité de la V1.5, recalé automatiquement par `tools/codemod.mjs` (couleurs, tailles de texte, arrondis, conteneur). Ne pas éditer : modifier `legacy/` ou le codemod. |
| `css/35-tokens.css` | **Source unique des valeurs** : couleurs, échelle typo, grille, espacements, rayons, ombres, boutons. Miroir des variables Figma. |
| `css/40-socle.css` | Rôles appliqués aux composants : grille, titres (5 niveaux), sur-titre, boutons (5 variantes), rythme des sections. |

## Règles
- Aucune valeur en dur : une couleur, une taille ou un espacement passe par un token.
- Un motif = un composant.
- Phase 2 : réécrire chaque composant dans son propre fichier à partir des tokens, puis retirer le CSS hérité correspondant et ses `!important`.

## Banc de vérification (tools/)
- `snap.py SITE OUT.json [pages] [largeurs] [dossier_captures]` : styles calculés de chaque élément + captures pleine page.
- `diff.py A.json B.json [n]` : différences entre deux relevés.
- `metrics.py X.json` : tailles de texte, couleurs, bords gauches, boutons.
