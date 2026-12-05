# Emergency App

> 🇬🇧 **English** | 🇮🇹 **Italiano** [versione italiana](#versione-italiana)

---

## 🇬🇧 English

### Overview

**Emergency App** is a Flask-based web platform that simplifies communication between patients and their general practitioners (Medici di Medicina Generale) within the Italian National Health Service (SSN). Patients can register their Codice Fiscale, describe symptoms, and send structured clinical reports to their assigned doctor — who can then evaluate remotely and issue electronic prescriptions (ricetta dematerializzata) without requiring in-person visits.

### ✨ Features

- 🔐 **User Authentication** — Registration and login with hashed passwords (Werkzeug)
- 🆔 **Codice Fiscale verification** — Automatic routing to login or registration based on whether the CF exists in the system
- 👨‍⚕️ **Doctor Portal** — Separate registration and login for physicians with regional code and specialization
- 📋 **Symptom Reporting** — Multi-step form to describe symptoms, duration, and generate structured medical reports
- 💊 **Electronic Prescriptions** — Enables remote evaluation and dematerialized prescription issuance
- 👤 **Profile Management** — Update personal data and change password via AJAX endpoints
- 🗑️ **Account Deletion** — Users can delete their own account; admins can delete users and doctors
- 🛡️ **Admin Dashboard** — View and manage all users and registered doctors
- ⚡ **AJAX APIs** — JSON endpoints for profile updates, password changes, and account deletion
- 🎨 **Modern UI** — Tailwind CSS, Font Awesome icons, SweetAlert2 notifications, Lucide icons, Choices.js selects

### 🛠 Tech Stack

| Layer | Technology |
|-------|------------|
| Backend | Python 3, Flask 3.x, Werkzeug |
| Database | SQLite (`utenti.db`, `medici.db`) |
| Templating | Jinja2 (Flask `render_template`) |
| Frontend | HTML5, Tailwind CSS (CDN), vanilla JavaScript |
| Icons | Font Awesome, Lucide |
| Notifications | SweetAlert2 |
| Form Enhancements | Choices.js |

### 📁 Project Structure

```
Emergency-app-project/
├── app.py                      # Main Flask application (routes + DB logic)
├── requirements.txt            # Python dependencies
├── README.md                   # This file (English + Italiano)
├── utenti.db                   # SQLite database: patient users
├── medici.db                   # SQLite database: registered doctors
├── .gitignore                  # Git ignore rules
├── Styles/                     # Static assets (CSS, JS, images)
│   ├── index.css               # Dashboard styles
│   ├── medico.css              # Doctor portal styles
│   ├── style.css               # Shared styles
│   ├── medico.js               # Doctor registration validation logic
│   ├── logo.png                # App logo
│   ├── logo2.png               # Secondary logo
│   ├── foto.png                # Promotional image
│   └── foto2.png               # Promotional image
├── dimo.html                   # Homepage / landing page
├── index.html                  # Patient dashboard (post-login)
├── login.html                  # Patient login
├── registrazione.html          # Patient registration
├── chiave.html                 # Codice Fiscale check page
├── successo.html               # Registration success page
├── errore_login.html           # Login error page
├── header.html                 # Shared header partial
├── medical.html                # Medical header partial (doctor pages)
├── medico_index.html           # Doctor dashboard
├── medico_login.html           # Doctor login
├── medico_registrazione.html   # Doctor registration
├── successo_medico.html        # Doctor registration success
├── admin_dashboard.html        # Admin user management
├── admin_medici.html           # Admin doctor management
└── Presentazione.pptx          # Project presentation slides
```

### 🚀 Installation & Usage

#### Prerequisites

- Python 3.8+
- pip

#### 1. Clone the repository

```bash
git clone https://github.com/nemayansi/Emergency-app-project.git
cd Emergency-app-project
```

#### 2. Install dependencies

```bash
pip install -r requirements.txt
```

#### 3. Run the application

```bash
python app.py
```

The app will start on **http://127.0.0.1:5000** (debug mode enabled).

#### 4. Default admin credentials

| Field | Value |
|-------|-------|
| Email | `admin@gmail.com` |
| Password | `Admin2026!` |

Use these to access the admin dashboard at `/admin`.

### 🔌 API Endpoints

#### Public Routes

| Method | Route | Description |
|--------|-------|-------------|
| GET | `/` | Homepage / landing page |
| GET | `/chiave` | Codice Fiscale entry page |
| POST | `/check-cf-endpoint` | Verify if CF exists (redirects to login or registration) |
| GET | `/login` | Patient login page |
| POST | `/login-endpoint` | Authenticate patient (supports admin bypass) |
| GET | `/registrazione` | Patient registration page |
| POST | `/register-endpoint` | Create new patient account |
| GET | `/logout` | Logout and clear session |

#### Patient Routes (require login)

| Method | Route | Description |
|--------|-------|-------------|
| GET | `/dashboard` | Patient dashboard |
| POST | `/update-profilo` | Update profile fields (JSON) |
| POST | `/cambia-password` | Change password (JSON) |
| DELETE | `/elimina-account` | Delete own account (JSON) |

#### Doctor Routes

| Method | Route | Description |
|--------|-------|-------------|
| GET | `/area-medico` | Doctor portal landing |
| GET | `/login-medico` | Doctor login page |
| POST | `/login-medico-endpoint` | Authenticate doctor |
| GET | `/registrazione-medico` | Doctor registration page |
| POST | `/register-medico-endpoint` | Create new doctor account |
| GET | `/medico/dashboard` | Doctor dashboard |

#### Admin Routes (require admin session)

| Method | Route | Description |
|--------|-------|-------------|
| GET | `/admin` | Admin dashboard (list users) |
| POST | `/admin/elimina/<cf>` | Delete a user by Codice Fiscale |
| GET | `/admin/logout` | Admin logout |
| GET | `/admin/medici` | List all registered doctors |
| POST | `/admin/elimina-medico/<codice>` | Delete a doctor (admin only) |

### 🗄 Database Schema

**`utenti.db` — table `utenti`**

| Column | Type | Constraints |
|--------|------|-------------|
| `codice_fiscale` | TEXT | PRIMARY KEY |
| `nome` | TEXT | NOT NULL |
| `cognome` | TEXT | NOT NULL |
| `email` | TEXT | UNIQUE NOT NULL |
| `password` | TEXT | NOT NULL (hashed) |
| `telefono` | TEXT | — |

**`medici.db` — table `medici`**

| Column | Type | Constraints |
|--------|------|-------------|
| `codice_regionale` | TEXT | PRIMARY KEY |
| `nome` | TEXT | NOT NULL |
| `cognome` | TEXT | NOT NULL |
| `specializzazione` | TEXT | NOT NULL |
| `email` | TEXT | UNIQUE NOT NULL |
| `password` | TEXT | NOT NULL (hashed) |

### 🤝 Contributing

Contributions are welcome! Please:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/your-feature`)
3. Commit your changes (`git commit -m "feat: your description"`)
4. Push to the branch (`git push origin feature/your-feature`)
5. Open a Pull Request

### 📄 License

This project is for educational purposes as part of a university coursework project.

---

## 🇮🇹 Versione Italiana

### Panoramica

**Emergency App** è una piattaforma web basata su Flask che semplifica la comunicazione tra pazienti e medici di base (Medici di Medicina Generale) all'interno del Servizio Sanitario Nazionale (SSN). I pazienti possono registrare il proprio Codice Fiscale, descrivere i sintomi e inviare referti clinici strutturati al proprio medico di riferimento — che può valutare da remoto ed emettere ricette elettroniche (ricetta dematerializzata) senza richiedere visite in studio.

### ✨ Funzionalità

- 🔐 **Autenticazione utenti** — Registrazione e login con password cifrate (Werkzeug)
- 🆔 **Verifica Codice Fiscale** — Instradamento automatico verso login o registrazione in base all'esistenza del CF nel sistema
- 👨‍⚕️ **Portale Medici** — Registrazione e login separati per medici con codice regionale e specializzazione
- 📋 **Referto Sintomi** — Form a step multipli per descrivere sintomi, durata e generare referti medici strutturati
- 💊 **Ricette Elettroniche** — Consente la valutazione remota e l'emissione di ricette dematerializzate
- 👤 **Gestione Profilo** — Aggiornamento dati personali e cambio password tramite endpoint AJAX
- 🗑️ **Eliminazione Account** — Gli utenti possono eliminare il proprio account; gli amministratori possono eliminare utenti e medici
- 🛡️ **Pannello Admin** — Visualizzazione e gestione di tutti gli utenti e medici registrati
- ⚡ **API AJAX** — Endpoint JSON per aggiornamento profilo, cambio password ed eliminazione account
- 🎨 **Interfaccia moderna** — Tailwind CSS, icone Font Awesome, notifiche SweetAlert2, icone Lucide, Choices.js per i selettori

### 🛠 Stack Tecnologico

| Livello | Tecnologia |
|---------|------------|
| Backend | Python 3, Flask 3.x, Werkzeug |
| Database | SQLite (`utenti.db`, `medici.db`) |
| Template | Jinja2 (`render_template` di Flask) |
| Frontend | HTML5, Tailwind CSS (CDN), JavaScript vanilla |
| Icone | Font Awesome, Lucide |
| Notifiche | SweetAlert2 |
| Form | Choices.js |

### 📁 Struttura del Progetto

```
Emergency-app-project/
├── app.py                      # Applicazione Flask principale (route + logica DB)
├── requirements.txt            # Dipendenze Python
├── README.md                   # Questo file (English + Italiano)
├── utenti.db                   # Database SQLite: utenti pazienti
├── medici.db                   # Database SQLite: medici registrati
├── .gitignore                  # Regole Git ignore
├── Styles/                     # Asset statici (CSS, JS, immagini)
│   ├── index.css               # Stili dashboard
│   ├── medico.css              # Stili portale medico
│   ├── style.css               # Stili condivisi
│   ├── medico.js               # Logica validazione registrazione medico
│   ├── logo.png                # Logo app
│   ├── logo2.png               # Logo secondario
│   ├── foto.png                # Immagine promozionale
│   └── foto2.png               # Immagine promozionale
├── dimo.html                   # Homepage / pagina di atterraggio
├── index.html                  # Bacheca paziente (dopo login)
├── login.html                  # Login paziente
├── registrazione.html          # Registrazione paziente
├── chiave.html                 # Pagina verifica Codice Fiscale
├── successo.html               # Pagina successo registrazione
├── errore_login.html           # Pagina errore login
├── header.html                 # Header condiviso (partial)
├── medical.html                # Header medico (partial pagine dottore)
├── medico_index.html           # Bacheca medico
├── medico_login.html           # Login medico
├── medico_registrazione.html   # Registrazione medico
├── successo_medico.html        # Pagina successo registrazione medico
├── admin_dashboard.html        # Gestione utenti admin
├── admin_medici.html           # Gestione medici admin
└── Presentazione.pptx          # Diapositive presentazione progetto
```

### 🚀 Installazione e Utilizzo

#### Prerequisiti

- Python 3.8+
- pip

#### 1. Clona il repository

```bash
git clone https://github.com/nemayansi/Emergency-app-project.git
cd Emergency-app-project
```

#### 2. Installa le dipendenze

```bash
pip install -r requirements.txt
```

#### 3. Avvia l'applicazione

```bash
python app.py
```

L'app si avvierà su **http://127.0.0.1:5000** (modalità debug attiva).

#### 4. Credenziali amministratore predefinite

| Campo | Valore |
|-------|--------|
| Email | `admin@gmail.com` |
| Password | `Admin2026!` |

Usa queste credenziali per accedere alla dashboard admin su `/admin`.

### 🔌 Endpoint API

#### Route Pubbliche

| Metodo | Route | Descrizione |
|--------|-------|-------------|
| GET | `/` | Homepage / landing page |
| GET | `/chiave` | Pagina inserimento Codice Fiscale |
| POST | `/check-cf-endpoint` | Verifica se il CF esiste (redirect a login o registrazione) |
| GET | `/login` | Pagina login paziente |
| POST | `/login-endpoint` | Autentica paziente (supporta bypass admin) |
| GET | `/registrazione` | Pagina registrazione paziente |
| POST | `/register-endpoint` | Crea nuovo account paziente |
| GET | `/logout` | Logout e pulizia sessione |

#### Route Paziente (richiedono login)

| Metodo | Route | Descrizione |
|--------|-------|-------------|
| GET | `/dashboard` | Bacheca paziente |
| POST | `/update-profilo` | Aggiorna campi profilo (JSON) |
| POST | `/cambia-password` | Cambia password (JSON) |
| DELETE | `/elimina-account` | Elimina proprio account (JSON) |

#### Route Medico

| Metodo | Route | Descrizione |
|--------|-------|-------------|
| GET | `/area-medico` | Portale medico |
| GET | `/login-medico` | Pagina login medico |
| POST | `/login-medico-endpoint` | Autentica medico |
| GET | `/registrazione-medico` | Pagina registrazione medico |
| POST | `/register-medico-endpoint` | Crea nuovo account medico |
| GET | `/medico/dashboard` | Bacheca medico |

#### Route Admin (richiedono sessione admin)

| Metodo | Route | Descrizione |
|--------|-------|-------------|
| GET | `/admin` | Dashboard admin (elenco utenti) |
| POST | `/admin/elimina/<cf>` | Elimina utente per Codice Fiscale |
| GET | `/admin/logout` | Logout admin |
| GET | `/admin/medici` | Elenca tutti i medici registrati |
| POST | `/admin/elimina-medico/<codice>` | Elimina un medico (solo admin) |

### 🗄 Schema Database

**`utenti.db` — tabella `utenti`**

| Colonna | Tipo | Vincoli |
|---------|------|---------|
| `codice_fiscale` | TEXT | PRIMARY KEY |
| `nome` | TEXT | NOT NULL |
| `cognome` | TEXT | NOT NULL |
| `email` | TEXT | UNIQUE NOT NULL |
| `password` | TEXT | NOT NULL (hashed) |
| `telefono` | TEXT | — |

**`medici.db` — tabella `medici`**

| Colonna | Tipo | Vincoli |
|---------|------|---------|
| `codice_regionale` | TEXT | PRIMARY KEY |
| `nome` | TEXT | NOT NULL |
| `cognome` | TEXT | NOT NULL |
| `specializzazione` | TEXT | NOT NULL |
| `email` | TEXT | UNIQUE NOT NULL |
| `password` | TEXT | NOT NULL (hashed) |

### 🤝 Contribuire

I contributi sono i benvenuti! Segui questi passi:

1. Esegui il fork del repository
2. Crea un ramo per la funzionalità (`git checkout -b feature/tua-funzionalita`)
3. Effettua il commit (`git commit -m "feat: descrizione"`)
4. Esegui il push (`git push origin feature/tua-funzionalita`)
5. Apri una Pull Request

### 📄 Licenza

Questo progetto è a scopo didattico come parte di un progetto universitario.

---