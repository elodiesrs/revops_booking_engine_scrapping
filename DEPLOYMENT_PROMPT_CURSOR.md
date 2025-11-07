# 🚀 PROMPT POUR CURSOR - DÉPLOIEMENT COMPLET

## CONTEXTE
Je veux déployer mon application booking_engine qui a :
- **Frontend** : React + Vite + TypeScript (racine du projet)
- **Backend** : FastAPI avec WebSocket support (dossier `/backend`)
- **Objectif** : Frontend sur Netlify, Backend sur Render.com

---

## 📋 ÉTAPE 1 : PRÉPARER LE BACKEND POUR RENDER.COM

### Instructions pour Cursor :

```
Aide-moi à préparer mon backend FastAPI pour le déploiement sur Render.com.

Voici ce que tu dois faire :

1. **Créer un fichier `render.yaml`** à la racine du projet avec :
   - Service web Python
   - Build command : pip install -r backend/requirements.txt
   - Start command : uvicorn backend.main:app --host 0.0.0.0 --port $PORT
   - Variables d'environnement nécessaires
   - Auto-deploy depuis la branche main

2. **Créer un fichier `.dockerignore`** dans le dossier backend avec :
   - __pycache__
   - *.pyc
   - .env
   - venv/
   - .DS_Store
   - tests/

3. **Mettre à jour `backend/config.py`** pour :
   - Supporter les variables d'environnement de production
   - Configurer CORS_ORIGINS pour accepter le domaine Netlify (*.netlify.app)
   - Ajouter un mode PRODUCTION

4. **Créer un fichier `backend/Procfile`** (backup pour Heroku si besoin) :
   web: uvicorn main:app --host 0.0.0.0 --port $PORT

5. **Vérifier `backend/requirements.txt`** et s'assurer qu'il contient :
   - gunicorn (pour production)
   - Toutes les dépendances nécessaires

6. **Créer un fichier `backend/.env.example`** avec toutes les variables d'environnement requises (sans les valeurs sensibles)

Retourne-moi le contenu de chaque fichier à créer/modifier.
```

---

## 📋 ÉTAPE 2 : CONFIGURER NETLIFY POUR LE FRONTEND

### Instructions pour Cursor :

```
Aide-moi à configurer mon frontend React/Vite pour Netlify.

Voici ce que tu dois faire :

1. **Créer un fichier `netlify.toml`** à la racine du projet avec :
   - Build command : npm run build
   - Publish directory : dist
   - Redirects pour le routing React (SPA)
   - Variables d'environnement (VITE_API_URL)
   - Headers pour CORS si nécessaire

2. **Créer un fichier `_redirects`** dans le dossier `public/` pour :
   - Gérer le routing côté client (SPA)
   - Rediriger toutes les routes vers index.html

3. **Mettre à jour le fichier de configuration de l'API** (probablement dans `src/`) pour :
   - Utiliser une variable d'environnement pour l'URL du backend
   - Supporter à la fois développement local et production
   - Créer un fichier de configuration API (ex: `src/config/api.ts`)

4. **Créer un fichier `.env.example`** à la racine avec :
   - VITE_API_URL=http://localhost:8000
   - VITE_WS_URL=ws://localhost:8000

5. **Mettre à jour `.gitignore`** pour s'assurer que :
   - .env est bien ignoré
   - dist/ est ignoré
   - .netlify/ est ignoré

6. **Créer un fichier `README_DEPLOYMENT.md`** avec :
   - Instructions pour configurer les variables d'environnement sur Netlify
   - URL du backend à utiliser après déploiement sur Render

Retourne-moi le contenu de chaque fichier à créer/modifier.
```

---

## 📋 ÉTAPE 3 : CONNECTER FRONTEND ET BACKEND

### Instructions pour Cursor :

```
Aide-moi à connecter mon frontend déployé sur Netlify avec mon backend sur Render.com.

Voici ce que tu dois faire :

1. **Analyser le code frontend** et identifier tous les endroits où l'API est appelée :
   - Rechercher les appels fetch(), axios, ou WebSocket
   - Lister tous les fichiers qui font des appels API

2. **Créer/Mettre à jour un fichier de configuration API centralisé** (`src/config/api.ts` ou similaire) avec :
   - Fonction pour obtenir l'URL de l'API selon l'environnement
   - Configuration WebSocket
   - Export des constantes API_URL et WS_URL
   - Exemple :
   ```typescript
   const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';
   const WS_URL = import.meta.env.VITE_WS_URL || 'ws://localhost:8000';
   ```

3. **Remplacer tous les appels API hardcodés** par l'utilisation de la configuration centralisée

4. **Mettre à jour le backend** (`backend/config.py`) pour :
   - Ajouter le domaine Netlify dans CORS_ORIGINS
   - Format : ["https://your-app-name.netlify.app", "http://localhost:8080"]

5. **Créer un script de test** (`test-connection.sh` ou `.js`) pour :
   - Tester la connexion entre frontend et backend
   - Vérifier que le WebSocket fonctionne
   - Vérifier que CORS est correctement configuré

6. **Créer un fichier `DEPLOYMENT_CHECKLIST.md`** avec :
   - [ ] Backend déployé sur Render.com
   - [ ] Variables d'env configurées sur Render
   - [ ] Frontend build et déployé sur Netlify
   - [ ] Variables d'env configurées sur Netlify (VITE_API_URL avec l'URL Render)
   - [ ] CORS configuré dans le backend avec le domaine Netlify
   - [ ] Test de connexion API réussi
   - [ ] Test WebSocket réussi
   - [ ] URLs de production documentées

Retourne-moi :
- Le contenu du fichier de configuration API
- La liste des fichiers à modifier avec les changements à faire
- Le script de test
- La checklist complète
```

---

## 🎯 PROMPT BONUS : DÉPLOIEMENT AUTOMATIQUE

### Instructions pour Cursor :

```
Aide-moi à mettre en place un déploiement automatique avec GitHub Actions.

Crée :

1. **`.github/workflows/deploy.yml`** avec :
   - Trigger sur push vers main
   - Job pour tester le backend
   - Job pour tester le frontend
   - Déploiement automatique si les tests passent

2. **Script de pre-deploy** pour vérifier :
   - Que toutes les variables d'environnement sont définies
   - Que le build passe localement
   - Que les tests passent

Retourne-moi le contenu complet du workflow GitHub Actions.
```

---

## 📝 ORDRE D'EXÉCUTION RECOMMANDÉ

1. **Commencer par ÉTAPE 1** - Préparer le backend
2. **Déployer le backend sur Render.com** manuellement
3. **Continuer avec ÉTAPE 2** - Configurer Netlify
4. **Puis ÉTAPE 3** - Connecter les deux
5. **Tester en production**
6. **Optionnel : BONUS** - Automatisation

---

## 🔑 INFORMATIONS IMPORTANTES À GARDER

Après déploiement, tu auras besoin de :

### Backend (Render.com)
- URL de production : `https://your-app-name.onrender.com`
- Ajouter dans Netlify comme `VITE_API_URL`
- WebSocket URL : `wss://your-app-name.onrender.com`

### Frontend (Netlify)
- URL de production : `https://your-app-name.netlify.app`
- Ajouter dans le backend CORS_ORIGINS

---

## 💡 CONSEILS POUR CURSOR

Quand tu utilises ces prompts dans Cursor :

1. **Copie-colle UN prompt à la fois** (une étape)
2. **Laisse Cursor créer les fichiers**
3. **Vérifie chaque fichier créé**
4. **Passe à l'étape suivante**
5. **N'hésite pas à demander des clarifications** à Cursor

Exemple de conversation avec Cursor :
```
Toi : [Colle le prompt de l'étape 1]
Cursor : [Crée les fichiers]
Toi : "Parfait, maintenant explique-moi comment déployer sur Render.com"
Cursor : [Explique]
Toi : [Colle le prompt de l'étape 2]
...
```

---

## 🚨 TROUBLESHOOTING

Si quelque chose ne marche pas, demande à Cursor :

```
J'ai une erreur [décris l'erreur]. 
Contexte : Je déploie un backend FastAPI sur Render.com et un frontend React sur Netlify.
Voici mon erreur complète : [colle l'erreur]
Que dois-je corriger ?
```

---

Bonne chance avec ton déploiement ! 🚀
