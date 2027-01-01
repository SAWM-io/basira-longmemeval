# SAWM & Basira Memory liquide — LongMemEval

## Basira et shmem avec Opus 5.6

Sur les 500 questions de LongMemEval-S, **Basira obtient 496 bonnes réponses (99,2 %)**.
[shmem en publie 492 (98,4 %)](https://github.com/second-moment-ai/shmem/blob/b984ab84dc6b45318f15d47c76874b927a153b40/benchmarks/results/lme_s_2026_12_pipeline/claude-opus-5-6.json)
avec le même lecteur. Basira fournit une entrée plus courte dans **455 cas sur 500**.

| Étude SAWM du 1er janvier 2027 | Basira adaptatif | shmem |
|---|---:|---:|
| Réponses validées | 496/500 | 492/500 |
| Tokens d’entrée estimés avec `o200k_base` | 13 943 546 | 23 384 499 |
| Questions de chronologie réussies | 132/133 | 130/133 |

**40,37 % de tokens d’entrée en moins** selon notre estimation, soit 9 440 953 tokens sur les 500 questions.
Les entrées shmem ont été reconstituées localement. Avec la même consigne temporelle des deux côtés,
l’écart de volume reste de **40,36 %**. Ces chiffres ne permettent pas de chiffrer une économie de facturation.

Les 500 réponses de Basira ont été générées à neuf à partir d’un classement archivé. La consigne de chronologie
diffère de celle de shmem. L’écart de quatre réponses reste statistiquement incertain.

[Lire le comparatif](comparisons/shmem/README.md) · [Voir les 500 résultats](comparisons/shmem/questions.csv) · [Vérifier les calculs](comparisons/shmem/README.md#verify-the-totals)

> **English summary.** Basira scored **496/500** with Opus 5.6 versus **492/500** in shmem’s published run.
> Basira used an estimated **40.37% fewer input tokens** than our local reconstruction of shmem’s inputs.
> The estimate is **40.36%** when both inputs use the same question templates.
> [Read the methods, limitations and results in English](comparisons/shmem/README.md).

## Référence avec le juge officiel GPT-4o

**98,4 % et 98,6 %** sur LongMemEval-S pour Basira v3 avec Opus 5.5 et jusqu’à 320 souvenirs.
Les deux passes de GPT-4o portent sur les mêmes 500 réponses. Cette série reste distincte du comparatif
avec Opus 5.6 et Sonnet 5. Les réponses et les verdicts de la série GPT-4o sont [disponibles ici](reponses/).

> Basira v3 with Opus 5.5 scored **98.4% and 98.6%** across two official GPT-4o grading passes.
> With up to 160 memories it scored **98.2% and 98.4%**. The production API check scored **97/99** on both passes.

![Évolution de Basira sur LongMemEval-S](assets/evolution-longmemeval.png)

## Ce que mesure LongMemEval

LongMemEval est le test académique de référence pour la mémoire à long terme des assistants et des agents IA.
Pour chacune des 500 questions, l'assistant a derrière lui l'historique d'une cinquantaine de conversations avec un
utilisateur, soit environ 115 000 jetons. Il doit alors :

- retrouver un détail donné il y a des semaines ;
- rassembler des informations dispersées dans plusieurs conversations ;
- raisonner sur les dates et l'ordre des événements ;
- suivre une information qui a changé ;
- reconnaître quand l'information n'a jamais été donnée.

## Résultats

Les tableaux suivants concernent les séries évaluées avec GPT-4o.

| Version | Rappel de Basira | Lecteur | Juge, passe 1 | Juge, passe 2 | Contexte médian |
|---|---|---|---|---|---|
| **3** | **Rappel profond — Memory liquide (jusqu'à 320 souvenirs)** | **Claude Opus 5.5** | **98,4 % (492/500)** | **98,6 % (493/500)** | **≈ 62 600 jetons (~8,8x)** |
| **3** | **Rappel profond — Memory liquide (jusqu'à 160 souvenirs)** | **Claude Opus 5.5** | **98,2 % (491/500)** | **98,4 % (492/500)** | **≈ 31 400 jetons (~4,4x)** |
| 2 | Rappel profond — Memory liquide (160 souvenirs) | Claude Opus 5.5 | 96,2 % (481/500) | 96,4 % (482/500) | ≈ 14 800 jetons (~2,1x) |
| 1 | Rappel standard (40 souvenirs) | Claude Opus 5.5 | 90,6 % (453/500) | 91,2 % (456/500) | ≈ 7 100 jetons (1x) |
| 1 | Rappel standard (40 souvenirs) | Claude Haiku 5.5 | 83,2 % (416/500) | | ≈ 7 100 jetons (1x) |

Version 3, passe 1, par type de question (version 2, même lecteur, entre parenthèses) :

| Type de question | Justes | Exactitude |
|---|---|---|
| Information donnée par l'utilisateur | 70/70 | 100,0 % (100,0 %) |
| Ce que l'assistant a dit | 56/56 | 100,0 % (92,9 %) |
| Préférences | 30/30 | 100,0 % (100,0 %) |
| Information mise à jour | 77/78 | 98,7 % (100,0 %) |
| Raisonnement temporel | 130/133 | 97,7 % (95,5 %) |
| Plusieurs conversations | 129/133 | 97,0 % (93,2 %) |
| Savoir dire « je ne sais pas » (30 questions, comprises ci-dessus) | 29/30 | 96,7 % (100,0 %) |

En passe 2, le juge compte 130/133 pour « plusieurs conversations » (97,7 %) ; les autres types sont identiques.

Avec deux fois moins de contexte (rappel jusqu'à 160 souvenirs), la version 3 obtient 98,2 % puis 98,4 %. Passe 1,
par type : information donnée par l'utilisateur 70/70, ce que l'assistant a dit 56/56, préférences 30/30,
information mise à jour 76/78, raisonnement temporel 128/133, plusieurs conversations 131/133 ; « je ne sais pas » 30/30.

Le rappel profond de la version 2 est disponible sur l'API Basira depuis le 30 octobre 2026.
Le rappel profond de la version 3 est **en production et disponible sur l'API Basira** depuis le 31 octobre 2026.

### Contrôle en production

Après la mise en production, un échantillon de 99 des 500 questions, fixé avant le contrôle (100 questions, dont une
écartée parce que son historique n'avait pas pu être écrit en entier), a été passé par l'API Basira de production :
historique écrit par l'API, rappel profond par l'API, même lecteur, même juge.

| Contrôle | Juge, passe 1 | Juge, passe 2 |
|---|---|---|
| API Basira de production, 31 octobre 2026 | **98,0 % (97/99)** | **98,0 % (97/99)** |

## Méthode des séries GPT-4o

- **Jeu** : LongMemEval-S, version « cleaned » publiée par les auteurs du test (500 questions).
- **Mémoire** : une mémoire Basira neuve par question ; l'historique y est écrit message par message, avec ses dates.
- **Rappel** : 40 souvenirs (version 1), 160 (version 2), jusqu'à 320 ou jusqu'à 160 selon la question (version 3).
- **Lecteur** : Claude Opus 5.5 (Claude Haiku 5.5 pour une des lignes de la version 1). Il ne voit que ce que Basira
  rappelle de l'historique, puis répond en une seule lecture.
- **Contexte** : médiane, sur les 500 questions, des jetons fournis au lecteur (tokenizer o200k de GPT-4o).
- **Juge** : le juge officiel, `gpt-4o-2024-08-06`, avec les consignes d'`evaluate_qa.py` inchangées, température 0 ;
  deux passes indépendantes sur les mêmes réponses.
- **Réponses bloquées** : une réponse que le filtre de sécurité du lecteur interrompt est redemandée avec la même
  consigne, sans tenir compte de sa justesse.
- **Réglages** : les réglages de la version 3 ont été établis à partir de l'analyse des réponses manquées sur
  LongMemEval-S ; une confirmation sur un autre jeu de test est prévue.

## Recomptez vous-même

Pour le comparatif avec shmem, exécutez `python3 -I comparisons/shmem/verify.py` depuis la racine du dépôt.

Pour les séries GPT-4o, chaque réponse est publiée au format officiel de LongMemEval : `question_id`, `hypothesis`, `autoeval_label`.

```sh
cd juge
python3 -I recompter.py ../reponses/*.jsonl
# détail par type de question (jeu officiel téléchargé chez ses auteurs) :
python3 -I recompter.py ../reponses/v3-rappel-profond_opus-5.5_juge-passe1.jsonl --references longmemeval_s_cleaned.json
```

Pour rejuger les réponses avec votre propre clé OpenAI :

```sh
python3 -I juge_officiel.py ../reponses/v3-rappel-profond_opus-5.5_juge-passe1.jsonl longmemeval_s_cleaned.json rejugement.jsonl
```

`juge_officiel.py` lit les consignes directement dans `evaluate_qa.py` et refuse de tourner si ce fichier diffère de la
version officielle (SHA-256 `ecce9c4c79dc89d99534ac17b383a5cbb5b9f0c69ee98adaf0684742e3d95251`). Les empreintes de tous
les fichiers publiés sont dans [`SHA256SUMS`](SHA256SUMS).

## Fichiers

| Fichier | Contenu |
|---|---|
| [comparisons/shmem/summary.json](comparisons/shmem/summary.json) | scores, écarts et volumes d’entrée estimés avec Opus 5.6 |
| [comparisons/shmem/questions.csv](comparisons/shmem/questions.csv) | verdicts et volumes par question du comparatif |
| [comparisons/shmem/verify.py](comparisons/shmem/verify.py) | vérification hors ligne des scores et des tokens du comparatif |
| `resultats.json` | résultats des séries GPT-4o, lisibles par une machine |
| `reponses/*.jsonl` | les 500 réponses jugées, par version et par passe du juge |
| `reponses/v3-rappel-profond-160_*.jsonl` | les 500 réponses jugées de la version 3 avec deux fois moins de contexte |
| `reponses/controle-api-production_*.jsonl` | les 99 réponses du contrôle par l'API de production, par passe du juge |
| `juge/evaluate_qa.py` | script officiel de LongMemEval, inchangé (commit `d6dc8b5`) |
| `juge/LICENSE-LongMemEval` | licence MIT du dépôt LongMemEval |
| `juge/juge_officiel.py` | juge GPT-4o sans dépendance, consignes lues dans `evaluate_qa.py` |
| `juge/recompter.py` | recomptage hors ligne, sans clé |
| `assets/evolution-longmemeval.png` | le graphique ci-dessus |

## Crédits et licences

LongMemEval est l'œuvre de Di Wu et de ses coauteurs :
[github.com/xiaowu0162/LongMemEval](https://github.com/xiaowu0162/LongMemEval) (code sous licence MIT) et
[huggingface.co/datasets/xiaowu0162/longmemeval-cleaned](https://huggingface.co/datasets/xiaowu0162/longmemeval-cleaned)
(jeu sous licence MIT). `juge/evaluate_qa.py` est republié tel quel, avec sa licence (`juge/LICENSE-LongMemEval`).
Le jeu de données n'est pas republié ici : téléchargez-le chez ses auteurs.

---

[SAWM](https://sawm.io) · Basira Memory — la mémoire des agents IA.
