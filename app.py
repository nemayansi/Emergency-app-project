import sqlite3
# 2. Librerie Terze Parti
from flask import (
    Flask, 
    flash, 
    request, 
    render_template, 
    render_template_string, 
    redirect, 
    url_for, 
    session, 
    jsonify
)
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(
    __name__, 
    template_folder='.',        
    static_folder='Styles',     
    static_url_path='/Styles'   
)
app.secret_key = 'chiave_segreta_super_sicura_per_admin'

# ------------------------------------------------------------------
# CONFIGURAZIONE DATABASE (Inclusione Codice Fiscale)
# ------------------------------------------------------------------
def inizializza_db():
    conn = sqlite3.connect('utenti.db')
    cursor = conn.cursor()
    # Modifichiamo la struttura: codice_fiscale diventa la PRIMARY KEY principale
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS utenti (
            codice_fiscale TEXT PRIMARY KEY,
            nome TEXT NOT NULL,
            cognome TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            telefono TEXT
        )
    ''')
    conn.commit()
    conn.close()
inizializza_db()
def inizializza_db_medici():
    conn = sqlite3.connect('medici.db') # Ti consiglio un DB separato o una tabella dedicata
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS medici (
            codice_regionale TEXT PRIMARY KEY,
            nome TEXT NOT NULL,
            cognome TEXT NOT NULL,
            specializzazione TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    ''')
    conn.commit()
    conn.close()
inizializza_db_medici()

# ------------------------------------------------------------------
# PAGINE WEB
# ------------------------------------------------------------------

# 1. Pagina iniziale: mostra il modulo del Codice Fiscale (chiave.html)
@app.route('/')
def mostra_index():
    return render_template('dimo.html') # Cambiato qui con il tuo nome file!
# 2. Pagina chiave
@app.route('/chiave')
def mostra_chiave():
    return render_template('chiave.html')
# 3. Pagina di Login
@app.route('/login', methods=['GET', 'POST'])
def mostra_login():
    # Se l'utente è già loggato, non deve vedere la pagina di login
    if 'user_data' in session:
        return redirect(url_for('dashboard'))
    return render_template('login.html')

# 4. Pagina di Registrazione
@app.route('/registrazione')
def mostra_registrazione():
    return render_template('registrazione.html')


# ------------------------------------------------------------------
# ENDPOINT DI VERIFICA CODICE FISCALE
# ------------------------------------------------------------------
@app.route('/check-cf-endpoint', methods=['POST'])
def check_cf():
    cf_inserito = request.form.get('codice_fiscale')
    
    if not cf_inserito:
        return "Codice Fiscale obbligatorio.", 400
        
    cf_inserito = cf_inserito.upper()

    conn = sqlite3.connect('utenti.db')
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM utenti WHERE codice_fiscale = ?", (cf_inserito,))
    utente = cursor.fetchone()
    conn.close()

    if utente:
        # Se esiste -> Va al Login
        return render_template_string('''
            <div style="text-align: center; margin-top: 50px; font-family: Arial, sans-serif;">
                <h2 style="color: green;">Codice Fiscale trovato!</h2>
                <p>Verrai reindirizzato alla pagina di Login...</p>
            </div>
            <script>
                setTimeout(function() { window.location.href = "/login"; }, 2500);
            </script>
        '''), 200
    else:
        # Se NON esiste -> Va alla Registrazione
        return render_template_string('''
            <div style="text-align: center; margin-top: 50px; font-family: Arial, sans-serif;">
                <h2 style="color: #e67e22;">Codice Fiscale non trovato nel sistema.</h2>
                <p>Verrai reindirizzato alla registrazione per creare un account...</p>
            </div>
            <script>
                setTimeout(function() { window.location.href = "/registrazione"; }, 2500);
            </script>
        '''), 200


# ------------------------------------------------------------------
# GESTIONE LOGIN E REGISTRAZIONE
# ------------------------------------------------------------------

@app.route('/login-endpoint', methods=['POST'])
def login():
    email = request.form.get('email', '').strip()
    password = request.form.get('password', '')

    # --- CONTROLLO ACCESSO AMMINISTRATORE ---
    # Se chi effettua il login usa le credenziali admin, bypassiamo il database utenti
    if email.lower() == "admin@gmail.com" and password == "Admin2026!":
        session['is_admin'] = True  # Attiva la sessione amministratore
        return redirect(url_for('admin_dashboard'))

    # --- ACCESSO UTENTI NORMALI (DATABASE) ---
    conn = sqlite3.connect('utenti.db')
    cursor = conn.cursor()
    cursor.execute("SELECT codice_fiscale, nome, cognome, email, password, telefono FROM utenti WHERE email = ?", (email,))
    utente = cursor.fetchone()
    conn.close()
   
    # CASO 1: L'utente/Email non esiste nel sistema
    if utente is None:
        return render_template(
            'errore_login.html',
            titolo="Account non trovato",
            messaggio=f"L'indirizzo email <strong>{email}</strong> non risulta registrato nei nostri sistemi.",
            sottotitolo="Verrai reindirizzato alla pagina di registrazione...",
            url_destinazione="/registrazione",
            tipo_errore="registrazione"
        ), 404

    # CASO 2: L'email esiste. Verifichiamo la password criptata
    password_db = utente[4]
    if check_password_hash(password_db, password):
        session['user_data'] = {
            'cf': utente[0], 
            'nome': utente[1], 
            'cognome': utente[2], 
            'email': utente[3], 
            'telefono': utente[5]
        }
        # Passiamo i dati alla index
        return redirect(url_for('dashboard'))
    else:
        return render_template(
            'errore_login.html',
            titolo="Password Errata",
            messaggio="La password inserita non è corretta. Riprova controllando le maiuscole o i caratteri speciali.",
            sottotitolo="Verrai reindirizzato al modulo di Login...",
            url_destinazione="/login",
            tipo_errore="login"
        ), 401

@app.route('/register-endpoint', methods=['POST'])
def register():
    cf = request.form.get('codice_fiscale', '').strip().upper()
    nome = request.form.get('nome', '').strip()
    cognome = request.form.get('cognome', '').strip()
    email = request.form.get('email', '').strip()
    password = request.form.get('password', '')
    telefono = request.form.get('telefono', '').strip()

    # Controlliamo che i campi obbligatori siano compilati
    if not cf or not nome or not cognome or not email or not password:
        return "Tutti i campi principali sono obbligatori.", 400

    conn = sqlite3.connect('utenti.db')
    cursor = conn.cursor()
    
    try:
        password_criptata = generate_password_hash(password)
        
        # Inseriamo i dati rispettando il nuovo ordine dei campi nel Database
        cursor.execute(
            "INSERT INTO utenti (codice_fiscale, nome, cognome, email, password, telefono) VALUES (?, ?, ?, ?, ?, ?)", 
            (cf, nome, cognome, email, password_criptata, telefono)
        )
        conn.commit()
        return render_template('successo.html')
        
    except sqlite3.IntegrityError:
        return render_template(
            'errore_login.html',
            titolo="Dati già presenti",
            messaggio="Il Codice Fiscale o l'indirizzo Email inseriti sono già associati a un account esistente.",
            sottotitolo="Torna indietro per riprovare...",
            url_destinazione="/registrazione",
            tipo_errore="registrazione"
        ), 400
    finally:
        conn.close()



# 2. La Dashboard vera e propria (Mostra la tabella degli utenti)
@app.route('/admin')
def admin_dashboard():
    if not session.get('is_admin'):
        return redirect(url_for('mostra_login'))
    
    conn = sqlite3.connect('utenti.db')
    cursor = conn.cursor()
    # Selezioniamo tutti i nuovi campi da mostrare
    cursor.execute("SELECT codice_fiscale, nome, cognome, email, telefono FROM utenti")
    lista_utenti = cursor.fetchall()
    conn.close()
    
    totale_utenti = len(lista_utenti)
    return render_template('admin_dashboard.html', utenti=lista_utenti, totale=totale_utenti)


# 3. Funzione per Eliminare un utente tramite il suo ID
@app.route('/admin/elimina/<string:cf>', methods=['POST'])
def admin_elimina_utente(cf):
    if not session.get('is_admin'):
        return "Non autorizzato", 403
        
    conn = sqlite3.connect('utenti.db')
    cursor = conn.cursor()
    cursor.execute("DELETE FROM utenti WHERE codice_fiscale = ?", (cf,))
    conn.commit()
    conn.close()
    
    return redirect(url_for('admin_dashboard'))


# 4. Logout Amministratore
@app.route('/admin/logout')
def admin_logout():
    session.pop('is_admin', None) # Rimuove il permesso di admin
    return redirect(url_for('mostra_login'))
@app.route('/logout')
def logout():
    # Rimuove tutti i dati dalla sessione (utente o admin)
    session.clear() 
    # Reindirizza alla pagina di login
    return redirect(url_for('mostra_login'))
@app.after_request
def add_header(response):
    # Impedisce al browser di salvare in cache le pagine riservate
    response.headers['Cache-Control'] = 'no-store, no-cache, must-revalidate, max-age=0, post-check=0, pre-check=0'
    response.headers['Pragma'] = 'no-cache'
    response.headers['Expires'] = '0'
    return response
@app.route('/update-profilo', methods=['POST'])
def update_profilo():
    if 'user_data' not in session:
        return jsonify({'error': 'Non autorizzato'}), 401

    try:
        data = request.get_json()
        cf_utente = session['user_data']['cf'] # Usa il CF dalla sessione
        
        # Esempio di aggiornamento SQL
        conn = sqlite3.connect('utenti.db')
        cursor = conn.cursor()
        
        # Aggiorna i campi solo se presenti
        if 'nome' in data: cursor.execute("UPDATE utenti SET nome = ? WHERE codice_fiscale = ?", (data['nome'], cf_utente))
        if 'cognome' in data: cursor.execute("UPDATE utenti SET cognome = ? WHERE codice_fiscale = ?", (data['cognome'], cf_utente))
        if 'email' in data: cursor.execute("UPDATE utenti SET email = ? WHERE codice_fiscale = ?", (data['email'], cf_utente))
        if 'telefono' in data: cursor.execute("UPDATE utenti SET telefono = ? WHERE codice_fiscale = ?", (data['telefono'], cf_utente))
        
        conn.commit()
        conn.close()
        
        return jsonify({'message': 'Profilo aggiornato'}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500
@app.route('/elimina-account', methods=['DELETE'])
def elimina_account():
    # Controlla se l'utente è loggato usando la chiave corretta
    if 'user_data' not in session:
        return jsonify({'error': 'Non autorizzato'}), 401

    try:
        # Recupera il Codice Fiscale (che è la chiave univoca)
        cf_utente = session['user_data']['cf']
        
        conn = sqlite3.connect('utenti.db')
        cursor = conn.cursor()
        # Esegui la cancellazione usando il CF
        cursor.execute("DELETE FROM utenti WHERE codice_fiscale = ?", (cf_utente,))
        conn.commit()
        conn.close()
        
        session.clear()
        return jsonify({'message': 'Account eliminato'}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500
@app.route('/cambia-password', methods=['POST'])
def cambia_password():
    if 'user_data' not in session:
        return jsonify({'error': 'Non autorizzato'}), 401

    data = request.get_json()
    old_pass = data.get('old_pass')
    new_pass = data.get('new_pass')
    cf_utente = session['user_data']['cf']

    conn = sqlite3.connect('utenti.db')
    cursor = conn.cursor()

    # 1. Recupera la password attuale dal DB
    cursor.execute("SELECT password FROM utenti WHERE codice_fiscale = ?", (cf_utente,))
    row = cursor.fetchone()

    if not row or not check_password_hash(row[0], old_pass):
        conn.close()
        return jsonify({'error': 'La password attuale non è corretta.'}), 400

    # 2. Aggiorna con la nuova password
    nuova_hash = generate_password_hash(new_pass)
    cursor.execute("UPDATE utenti SET password = ? WHERE codice_fiscale = ?", (nuova_hash, cf_utente))
    conn.commit()
    conn.close()

    return jsonify({'message': 'Password aggiornata con successo'}), 200
@app.route('/dashboard')
def dashboard():
    if 'user_data' not in session:
        return redirect(url_for('mostra_login'))
    # Renderizza la index passando i dati utente dalla sessione
    return render_template('index.html', utente=session['user_data'])

@app.route('/register-medico-endpoint', methods=['POST'])
def register_medico():
    # Recuperiamo i dati dal form (assicurati che i 'name' nell'HTML corrispondano)
    codice = request.form.get('codice_regionale', '').strip().upper()
    nome = request.form.get('nome', '').strip()
    cognome = request.form.get('cognome', '').strip()
    specializzazione = request.form.get('specializzazione', '')
    email = request.form.get('email', '').strip()
    password = request.form.get('password', '')
    conferma = request.form.get('conferma_password', '')
    if password != conferma:
        flash("Errore: Le password non coincidono.", "danger")
        return redirect(url_for('mostra_registrazione_medico'))

    # Salvataggio
    conn = sqlite3.connect('medici.db')
    cursor = conn.cursor()
    try:
        password_criptata = generate_password_hash(password)
        cursor.execute(
            "INSERT INTO medici (codice_regionale, nome, cognome, specializzazione, email, password) VALUES (?, ?, ?, ?, ?, ?)",
            (codice, nome, cognome, specializzazione, email, password_criptata)
        )
        conn.commit()
        return render_template('successo_medico.html')
    except sqlite3.IntegrityError:
        flash("Errore: Codice o Email già registrati.", "danger")
        return redirect(url_for('mostra_registrazione_medico'))
    finally:
        conn.close()
@app.route('/login-medico-endpoint', methods=['POST'])
def login_medico():
    email = request.form.get('email', '').strip()
    password = request.form.get('password', '')

    conn = sqlite3.connect('medici.db')
    cursor = conn.cursor()
    # Recuperiamo anche la password per poterla controllare
    cursor.execute("SELECT codice_regionale, nome, cognome, password FROM medici WHERE email = ?", (email,))
    medico = cursor.fetchone()
    conn.close()

    if not medico:
        # L'email non esiste nel database
        flash("Nessun account trovato con questa email.", "danger")
        return redirect(url_for('mostra_login_medico'))
    
    # Se arriviamo qui, l'email esiste. Ora controlliamo la password
    if check_password_hash(medico[3], password):
        # Login riuscito
        session['medico_data'] = {
            'codice': medico[0],
            'nome': medico[1],
            'cognome': medico[2],
            'email': email
        }
        return redirect(url_for('mostra_medico_index'))
    else:
        # L'email esiste, ma la password è sbagliata
        flash("Password non corretta.", "danger")
        return redirect(url_for('mostra_login_medico'))
@app.route('/medico/dashboard')
def mostra_medico_index():
    if 'medico_data' not in session:
        return redirect(url_for('mostra_login_medico'))
    return render_template('medico_index.html')
@app.route('/area-medico')
def mostra_area_medico():
    return render_template('dimo_medico.html')
@app.route('/login-medico')
def mostra_login_medico():
    return render_template('medico_login.html')

@app.route('/registrazione-medico')
def mostra_registrazione_medico():
    return render_template('medico_registrazione.html')
@app.route('/admin/medici')
def visualizza_medici():
    if not session.get('is_admin'):
        return redirect(url_for('mostra_login'))
    
    conn = sqlite3.connect('medici.db')
    cursor = conn.cursor()
    
    # Debug: verifica se la tabella esiste prima di fare la query
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='medici'")
    tabella_esistente = cursor.fetchone()
    
    if not tabella_esistente:
        conn.close()
        return "Errore: La tabella 'medici' non esiste nel database. Controlla che inizializza_db_medici() sia stata eseguita."

    cursor.execute("SELECT codice_regionale, nome, cognome, email, specializzazione FROM medici")
    lista_medici = cursor.fetchall()
    conn.close()
    
    return render_template('admin_medici.html', medici=lista_medici)
@app.route('/admin/elimina-medico/<codice>', methods=['POST'])
def elimina_medico(codice):
    # --- CONTROLLO ACCESSO AMMINISTRATORE ---
    if not session.get('is_admin'):
        return "Non autorizzato", 403

    # Connettiti al database dei medici
    conn = sqlite3.connect('medici.db')
    cursor = conn.cursor()
    
    # Esegui l'eliminazione
    cursor.execute("DELETE FROM medici WHERE codice_regionale = ?", (codice,))
    conn.commit()
    conn.close()
    
    # Feedback all'admin
    flash(f"Medico {codice} eliminato correttamente.", "success")
    
    # Reindirizza alla pagina che elenca i medici (ad esempio 'elenco_medici')
    return redirect(url_for('visualizza_medici'))
if __name__ == '__main__':
    app.run(debug=True, port=5000)