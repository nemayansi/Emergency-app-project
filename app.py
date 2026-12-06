import sqlite3
import os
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
app.secret_key = os.environ.get('SECRET_KEY', 'chiave_segreta_super_sicura_per_admin')

# ------------------------------------------------------------------
# UTILS
# ------------------------------------------------------------------
def db_path(db_name):
    return os.path.join(app.root_path, db_name)

def get_db_connection(db_name):
    conn = sqlite3.connect(db_path(db_name))
    conn.row_factory = sqlite3.Row
    return conn


# ------------------------------------------------------------------
# CONFIGURAZIONE DATABASE (Inclusione Codice Fiscale)
# ------------------------------------------------------------------
def inizializza_db():
    conn = sqlite3.connect(db_path('utenti.db'))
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
    conn = sqlite3.connect(db_path('medici.db')) # Ti consiglio un DB separato o una tabella dedicata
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
@app.route('/login', methods=['GET'])
def mostra_login():
    # Se l'utente è già loggato, non deve vedere la pagina di login
    if session.get('is_admin'):
        return redirect(url_for('admin_dashboard'))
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
    cf_inserito = (request.form.get('codice_fiscale') or '').strip().upper()

    if not cf_inserito:
        return "Codice Fiscale obbligatorio.", 400

    conn = sqlite3.connect(db_path('utenti.db'))
    cursor = conn.cursor()
    cursor.execute("SELECT 1 FROM utenti WHERE codice_fiscale = ?", (cf_inserito,))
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
                setTimeout(function() { window.location.href = "{{ url_for('mostra_login') }}"; }, 2000);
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
                setTimeout(function() { window.location.href = "{{ url_for('mostra_registrazione') }}"; }, 2000);
            </script>
        '''), 200


# ------------------------------------------------------------------
# GESTIONE LOGIN E REGISTRAZIONE
# ------------------------------------------------------------------

@app.route('/login-endpoint', methods=['POST'])
def login():
    email = (request.form.get('email') or '').strip().lower()
    password = request.form.get('password') or ''

    # --- CONTROLLO ACCESSO AMMINISTRATORE ---
    # Credenziali admin configurabili via variabili d'ambiente (con default di progetto)
    admin_email = os.environ.get('ADMIN_EMAIL', 'admin@gmail.com').strip().lower()
    admin_password = os.environ.get('ADMIN_PASSWORD', 'Admin2026!')
    if email == admin_email and password == admin_password:
        session.clear()
        session['is_admin'] = True
        return redirect(url_for('admin_dashboard'))

    # --- ACCESSO UTENTI NORMALI (DATABASE) ---
    conn = sqlite3.connect(db_path('utenti.db'))
    cursor = conn.cursor()
    cursor.execute("SELECT codice_fiscale, nome, cognome, email, password, telefono FROM utenti WHERE lower(email) = ?", (email,))
    utente = cursor.fetchone()
    conn.close()

    # Credenziali non valide (messaggio generico per evitare enumerazione account)
    if utente is None or not check_password_hash(utente[4], password):
        return render_template(
            'errore_login.html',
            titolo="Credenziali non valide",
            messaggio="Email o password non corretti. Controlla i dati inseriti e riprova.",
            sottotitolo="Verrai reindirizzato al modulo di login...",
            url_destinazione=url_for('mostra_login'),
            tipo_errore="login"
        ), 401

    session.clear()
    session['user_data'] = {
        'cf': utente[0],
        'nome': utente[1],
        'cognome': utente[2],
        'email': utente[3],
        'telefono': utente[5] or ''
    }
    return redirect(url_for('dashboard'))

@app.route('/register-endpoint', methods=['POST'])
def register():
    cf = (request.form.get('codice_fiscale') or '').strip().upper()
    nome = (request.form.get('nome') or '').strip()
    cognome = (request.form.get('cognome') or '').strip()
    email = (request.form.get('email') or '').strip().lower()
    password = request.form.get('password') or ''
    conferma_password = request.form.get('conferma_password') or ''
    telefono = (request.form.get('telefono') or '').strip()

    # Controlliamo che i campi obbligatori siano compilati
    if not cf or not nome or not cognome or not email or not password:
        return "Tutti i campi principali sono obbligatori.", 400

    if len(cf) != 16:
        return "Codice Fiscale non valido.", 400

    if password != conferma_password:
        return render_template(
            'errore_login.html',
            titolo="Password non coincidenti",
            messaggio="Le password inserite non coincidono. Riprova la registrazione.",
            sottotitolo="Torna alla registrazione...",
            url_destinazione=url_for('mostra_registrazione'),
            tipo_errore="registrazione"
        ), 400

    conn = sqlite3.connect(db_path('utenti.db'))
    cursor = conn.cursor()

    try:
        password_criptata = generate_password_hash(password)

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
            messaggio="Il Codice Fiscale o l'indirizzo email inseriti sono già associati a un account esistente.",
            sottotitolo="Torna indietro per riprovare...",
            url_destinazione=url_for('mostra_registrazione'),
            tipo_errore="registrazione"
        ), 400
    finally:
        conn.close()



# 2. La Dashboard vera e propria (Mostra la tabella degli utenti)
@app.route('/admin')
def admin_dashboard():
    if not session.get('is_admin'):
        return redirect(url_for('mostra_login'))
    
    conn = sqlite3.connect(db_path('utenti.db'))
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
        
    conn = sqlite3.connect(db_path('utenti.db'))
    cursor = conn.cursor()
    cursor.execute("DELETE FROM utenti WHERE codice_fiscale = ?", (cf,))
    conn.commit()
    conn.close()
    
    return redirect(url_for('admin_dashboard'))


# 4. Logout Amministratore
@app.route('/admin/logout')
def admin_logout():
    session.clear()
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

    data = request.get_json(silent=True) or {}
    cf_utente = session['user_data']['cf']
    nome = (data.get('nome') or '').strip()
    cognome = (data.get('cognome') or '').strip()
    email = (data.get('email') or '').strip().lower()
    telefono = (data.get('telefono') or '').strip()

    if not nome or not cognome or not email:
        return jsonify({'error': 'Nome, cognome ed email sono obbligatori.'}), 400
    if '@' not in email or '.' not in email.split('@')[-1]:
        return jsonify({'error': 'Formato email non valido.'}), 400
    if telefono and not telefono.replace('+', '').replace(' ', '').isdigit():
        return jsonify({'error': 'Numero di telefono non valido.'}), 400

    conn = sqlite3.connect(db_path('utenti.db'))
    cursor = conn.cursor()
    try:
        cursor.execute(
            "UPDATE utenti SET nome = ?, cognome = ?, email = ?, telefono = ? WHERE codice_fiscale = ?",
            (nome, cognome, email, telefono, cf_utente)
        )
        conn.commit()
    except sqlite3.IntegrityError:
        conn.close()
        return jsonify({'error': 'Email già in uso da un altro account.'}), 409
    except Exception:
        conn.close()
        return jsonify({'error': 'Errore durante l\'aggiornamento del profilo.'}), 500
    conn.close()

    session['user_data'].update({
        'nome': nome,
        'cognome': cognome,
        'email': email,
        'telefono': telefono
    })
    session.modified = True
    return jsonify({'message': 'Profilo aggiornato'}), 200
@app.route('/elimina-account', methods=['DELETE'])
def elimina_account():
    # Controlla se l'utente è loggato usando la chiave corretta
    if 'user_data' not in session:
        return jsonify({'error': 'Non autorizzato'}), 401

    try:
        # Recupera il Codice Fiscale (che è la chiave univoca)
        cf_utente = session['user_data']['cf']
        
        conn = sqlite3.connect(db_path('utenti.db'))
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

    data = request.get_json(silent=True) or {}
    old_pass = data.get('old_pass') or ''
    new_pass = data.get('new_pass') or ''
    cf_utente = session['user_data']['cf']

    if not old_pass or not new_pass:
        return jsonify({'error': 'Tutti i campi password sono obbligatori.'}), 400
    if len(new_pass) < 8:
        return jsonify({'error': 'La nuova password deve contenere almeno 8 caratteri.'}), 400

    conn = sqlite3.connect(db_path('utenti.db'))
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT password FROM utenti WHERE codice_fiscale = ?", (cf_utente,))
        row = cursor.fetchone()

        if not row or not check_password_hash(row[0], old_pass):
            return jsonify({'error': 'La password attuale non è corretta.'}), 400

        nuova_hash = generate_password_hash(new_pass)
        cursor.execute("UPDATE utenti SET password = ? WHERE codice_fiscale = ?", (nuova_hash, cf_utente))
        conn.commit()
    except Exception:
        return jsonify({'error': 'Errore durante il cambio password.'}), 500
    finally:
        conn.close()

    return jsonify({'message': 'Password aggiornata con successo'}), 200
@app.route('/dashboard')
def dashboard():
    if 'user_data' not in session:
        return redirect(url_for('mostra_login'))
    utente = dict(session['user_data'])
    utente.setdefault('telefono', '')
    return render_template('index.html', utente=utente)

@app.route('/register-medico-endpoint', methods=['POST'])
def register_medico():
    codice = (request.form.get('codice_regionale') or '').strip().upper()
    nome = (request.form.get('nome') or '').strip()
    cognome = (request.form.get('cognome') or '').strip()
    specializzazione = (request.form.get('specializzazione') or '').strip()
    email = (request.form.get('email') or '').strip().lower()
    password = request.form.get('password') or ''
    conferma = request.form.get('conferma_password') or ''

    if not codice or not nome or not cognome or not specializzazione or not email or not password:
        flash("Errore: tutti i campi sono obbligatori.", "danger")
        return redirect(url_for('mostra_registrazione_medico'))

    import re as _re
    if not _re.match(r'^[A-Z]{2}-\d{5}$', codice):
        flash("Errore: formato codice regionale non valido (es. RM-12345).", "danger")
        return redirect(url_for('mostra_registrazione_medico'))

    if password != conferma:
        flash("Errore: Le password non coincidono.", "danger")
        return redirect(url_for('mostra_registrazione_medico'))

    if len(password) < 8:
        flash("Errore: la password deve contenere almeno 8 caratteri.", "danger")
        return redirect(url_for('mostra_registrazione_medico'))

    conn = sqlite3.connect(db_path('medici.db'))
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
        flash("Errore: Codice regionale o email già registrati.", "danger")
        return redirect(url_for('mostra_registrazione_medico'))
    finally:
        conn.close()
@app.route('/login-medico-endpoint', methods=['POST'])
def login_medico():
    email = (request.form.get('email') or '').strip().lower()
    password = request.form.get('password') or ''

    conn = sqlite3.connect(db_path('medici.db'))
    cursor = conn.cursor()
    cursor.execute("SELECT codice_regionale, nome, cognome, password, specializzazione FROM medici WHERE lower(email) = ?", (email,))
    medico = cursor.fetchone()
    conn.close()

    if not medico or not check_password_hash(medico[3], password):
        flash("Email o password non corretti.", "danger")
        return redirect(url_for('mostra_login_medico'))

    session.clear()
    session['medico_data'] = {
        'codice': medico[0],
        'nome': medico[1],
        'cognome': medico[2],
        'email': email,
        'specializzazione': medico[4] or ''
    }
    return redirect(url_for('mostra_medico_index'))
    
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
    return render_template('medico_index.html', medico=session['medico_data'])
@app.route('/area-medico')
def mostra_area_medico():
    return render_template('dimo_medico.html')
@app.route('/login-medico')
def mostra_login_medico():
    if 'medico_data' in session:
        return redirect(url_for('mostra_medico_index'))
    return render_template('medico_login.html')

@app.route('/registrazione-medico')
def mostra_registrazione_medico():
    return render_template('medico_registrazione.html')
@app.route('/admin/medici')
def visualizza_medici():
    if not session.get('is_admin'):
        return redirect(url_for('mostra_login'))
    
    conn = sqlite3.connect(db_path('medici.db'))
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
    conn = sqlite3.connect(db_path('medici.db'))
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
    debug_mode = os.environ.get('FLASK_DEBUG', '0') == '1'
    app.run(debug=debug_mode, port=int(os.environ.get('PORT', 5000)))