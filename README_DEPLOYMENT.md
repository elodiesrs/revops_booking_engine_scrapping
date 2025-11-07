# 🚀 Guide de Déploiement - Booking Engine Detector

Ce guide explique comment déployer l'application Booking Engine Detector sur **Render.com** (backend) et **Netlify** (frontend).

---

## 📋 Prérequis

- Compte [Render.com](https://render.com)
- Compte [Netlify](https://netlify.com)
- Code source sur GitHub/GitLab
- Node.js 18+ installé localement (pour tester)
- Python 3.10+ installé localement (pour tester le backend)

---

## 🔧 ÉTAPE 1 : Déployer le Backend sur Render.com

### 1.1 Créer un nouveau Web Service

1. Connectez-vous à [Render.com](https://dashboard.render.com)
2. Cliquez sur **"New +"** → **"Web Service"**
3. Connectez votre repository GitHub/GitLab
4. Sélectionnez le repository `booking_engine`

### 1.2 Configuration du Service

Utilisez les paramètres suivants :

| Paramètre | Valeur |
|-----------|--------|
| **Name** | `booking-engine-api` (ou votre choix) |
| **Region** | `Frankfurt` (ou le plus proche) |
| **Branch** | `main` |
| **Runtime** | `Python 3` |
| **Build Command** | `pip install -r backend/requirements.txt` |
| **Start Command** | `uvicorn backend.main:app --host 0.0.0.0 --port $PORT` |
| **Plan** | `Free` (ou Starter si besoin) |

### 1.3 Variables d'Environnement

Ajoutez les variables d'environnement suivantes dans **Environment** :

```bash
# Environment
ENVIRONMENT=production

# CORS (remplacez par votre URL Netlify réelle)
CORS_ORIGINS=https://your-app.netlify.app,https://*.netlify.app

# Debug
DEBUG=false
LOG_LEVEL=INFO

# Scraper
SCRAPER_TIMEOUT=30
MAX_CONCURRENT_SCRAPES=10
```

### 1.4 Health Check

Render détecte automatiquement le health check via `/health` (si défini dans votre FastAPI).

### 1.5 Déployer

1. Cliquez sur **"Create Web Service"**
2. Attendez que le déploiement se termine (5-10 minutes)
3. **Notez l'URL de votre backend** : `https://booking-engine-api.onrender.com`

---

## 🌐 ÉTAPE 2 : Déployer le Frontend sur Netlify

### 2.1 Créer un nouveau Site

1. Connectez-vous à [Netlify](https://app.netlify.com)
2. Cliquez sur **"Add new site"** → **"Import an existing project"**
3. Connectez votre repository GitHub/GitLab
4. Sélectionnez le repository `booking_engine`

### 2.2 Configuration du Build

Netlify devrait détecter automatiquement les paramètres via `netlify.toml`, mais vérifiez :

| Paramètre | Valeur |
|-----------|--------|
| **Base directory** | (laisser vide) |
| **Build command** | `npm run build` |
| **Publish directory** | `dist` |

### 2.3 Variables d'Environnement

Dans **Site settings** → **Environment variables**, ajoutez :

```bash
# Backend API URL (remplacez par votre URL Render réelle)
VITE_API_URL=https://booking-engine-api.onrender.com

# WebSocket URL
VITE_WS_URL=wss://booking-engine-api.onrender.com

# Mock API (désactiver en production)
VITE_USE_MOCK_API=false
```

### 2.4 Mettre à jour netlify.toml

Avant de déployer, modifiez le fichier `netlify.toml` à la racine :

```toml
[[redirects]]
  from = "/api/*"
  to = "https://booking-engine-api.onrender.com/:splat"  # ← Mettre votre vraie URL
  status = 200
  force = true

[[redirects]]
  from = "/ws/*"
  to = "wss://booking-engine-api.onrender.com/:splat"  # ← Mettre votre vraie URL
  status = 200
  force = true
```

### 2.5 Déployer

1. Cliquez sur **"Deploy site"**
2. Attendez que le build se termine (2-3 minutes)
3. Netlify vous donnera une URL comme : `https://random-name-123.netlify.app`
4. Vous pouvez changer le nom dans **Site settings** → **Change site name**

---

## ✅ ÉTAPE 3 : Mise à jour des CORS

Une fois que vous avez votre URL Netlify, **retournez sur Render** et mettez à jour la variable `CORS_ORIGINS` :

```bash
CORS_ORIGINS=https://your-app-name.netlify.app,https://*.netlify.app
```

Puis redéployez le backend (Render le fait automatiquement à la modification des variables).

---

## 🧪 ÉTAPE 4 : Tester le Déploiement

### 4.1 Tester le Backend

Ouvrez dans votre navigateur :

```
https://booking-engine-api.onrender.com/health
```

Vous devriez voir :

```json
{
  "status": "healthy",
  "version": "1.0.0"
}
```

### 4.2 Tester le Frontend

1. Ouvrez votre application : `https://your-app-name.netlify.app`
2. Testez une analyse d'URL
3. Vérifiez que le WebSocket se connecte dans la console du navigateur

---

## 🔄 ÉTAPE 5 : Déploiements Automatiques

### Backend (Render)

Render redéploie automatiquement à chaque push sur `main`.

### Frontend (Netlify)

Netlify redéploie automatiquement à chaque push sur `main`.

---

## 🐛 Dépannage

### Problème : CORS Error dans le Frontend

**Solution** : Vérifiez que la variable `CORS_ORIGINS` sur Render contient bien votre URL Netlify.

```bash
# Sur Render
CORS_ORIGINS=https://your-app-name.netlify.app,https://*.netlify.app
```

### Problème : WebSocket ne se connecte pas

**Solution** : Vérifiez que `VITE_WS_URL` utilise bien `wss://` (pas `ws://`) en production.

```bash
# Sur Netlify
VITE_WS_URL=wss://booking-engine-api.onrender.com
```

### Problème : Backend lent au premier appel

**Cause** : Render Free tier met en veille l'application après inactivité.

**Solution** : Attendez 30 secondes au premier chargement, ou passez à un plan payant.

### Problème : Import path errors dans le backend

**Solution** : Assurez-vous que tous les imports utilisent `backend.` comme préfixe :

```python
# Correct
from backend.services.detector import detect_booking_engine

# Incorrect
from services.detector import detect_booking_engine
```

---

## 📊 URLs Finales

Une fois déployé, notez vos URLs :

| Service | URL de Production |
|---------|-------------------|
| **Backend API** | `https://booking-engine-api.onrender.com` |
| **Frontend** | `https://your-app-name.netlify.app` |
| **Health Check** | `https://booking-engine-api.onrender.com/health` |

---

## 🔐 Sécurité

- ✅ Les fichiers `.env` sont ignorés par Git
- ✅ CORS est configuré pour accepter uniquement votre domaine Netlify
- ✅ Toutes les communications utilisent HTTPS/WSS en production
- ✅ Pas de clés API exposées côté client

---

## 📝 Maintenance

### Mettre à jour les dépendances

```bash
# Backend
cd backend
pip install --upgrade -r requirements.txt
pip freeze > requirements.txt

# Frontend
npm update
```

### Voir les logs

- **Render** : Dashboard → Logs
- **Netlify** : Site → Deploys → Logs

---

## 🚀 Prochaines Étapes

1. [ ] Configurer un nom de domaine custom (optionnel)
2. [ ] Activer HTTPS custom (Netlify le fait automatiquement)
3. [ ] Configurer des alertes de monitoring
4. [ ] Mettre en place des tests automatiques (CI/CD)

---

## 📞 Support

En cas de problème, consultez :

- [Documentation Render](https://render.com/docs)
- [Documentation Netlify](https://docs.netlify.com)
- [FastAPI Deployment Guide](https://fastapi.tiangolo.com/deployment/)

---

**🎉 Félicitations ! Votre application est maintenant en production !**

