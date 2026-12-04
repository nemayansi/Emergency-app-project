/**
 * medico.js
 * Logica di validazione e formattazione per la pagina di registrazione medici.
 *
 * Funzionalità incluse:
 * 1. Inizializzazione del selettore specializzazioni (Choices.js)
 * 2. Formattazione del codice regionale (formato: XX-00000)
 * 3. Validazione del formato codice regionale al submit del form
 * 4. Formattazione nomi con iniziale maiuscola
 * 5. Validazione email professionale (blocca domini personali)
 * 6. Controllo corrispondenza password
 */

document.addEventListener('DOMContentLoaded', () => {
    // 1. Inizializzazione Specializzazioni (Choices.js)
    const element = document.getElementById('specializzazioni-select');
    if (element) {
        new Choices(element, {
            choices: [
                "Allergologia", "Cardiologia", "Dermatologia", "Ginecologia",
                "Medicina Generale", "Neurologia", "Ortopedia", "Pediatria",
                "Psicologia", "Urologia", "Altro"
            ].map(spec => ({
                value: spec.toLowerCase().replace(" ", "-"),
                label: spec
            })),
            searchEnabled: true,
            noResultsText: 'Nessuna specializzazione trovata'
        });
    }

    // 2. Riferimenti agli elementi DOM
    const form = document.querySelector('form');
    const inputCodice = document.getElementById('codice_regionale');
    const inputNome = document.querySelector('input[placeholder="Mario"]');
    const inputCognome = document.querySelector('input[placeholder="Rossi"]');
    const inputEmail = document.querySelector('input[type="email"]');
    const pass1 = document.getElementById('pass1');
    const pass2 = document.getElementById('pass2');

    // 3. Logica Formattazione Codice Regionale (es: RM-12345)
    if (inputCodice) {
        inputCodice.addEventListener('input', (e) => {
            const errorBox = document.getElementById('codice-error-msg');
            // Reset stile errore
            errorBox.style.display = 'none';
            inputCodice.classList.remove('border-red-500', 'ring-red-200');
            inputCodice.classList.add('border-slate-200');

            // Formattazione
            let val = e.target.value.toUpperCase().replace(/[^A-Z0-9]/g, '');

            // Aggiungi il trattino solo se ci sono più di 2 caratteri
            if (val.length > 2) {
                val = val.substring(0, 2) + '-' + val.substring(2, 7);
            }

            e.target.value = val.substring(0, 8);
        });
    }

    // 4. Validazione Finale al Submit
    form.addEventListener('submit', (event) => {
        const regex = /^[A-Z]{2}-\d{5}$/; // Formato corretto: 2 lettere, trattino, 5 cifre
        const errorBox = document.getElementById('codice-error-msg');
        if (inputCodice && !regex.test(inputCodice.value)) {
            event.preventDefault();
            errorBox.style.display = 'block';
            // Applica il bordo rosso (usando le classi Tailwind che già avevi)
            inputCodice.classList.add('border-red-500', 'ring-red-200');
            inputCodice.classList.remove('border-slate-200');

            inputCodice.focus();
        }
    });

    // 5. Formattazione Nomi (Maiuscola iniziale)
    const formattaNome = (input) => {
        if (input.value.length > 0) {
            input.value = input.value.toLowerCase().split(' ')
                .map(w => w.charAt(0).toUpperCase() + w.slice(1)).join(' ');
        }
    };
    if (inputNome) inputNome.addEventListener('blur', () => formattaNome(inputNome));
    if (inputCognome) inputCognome.addEventListener('blur', () => formattaNome(inputCognome));

    // 6. Validazione Email Professionale
    if (inputEmail) {
        inputEmail.addEventListener('blur', () => {
            const val = inputEmail.value.toLowerCase();
            const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
            const dominiPersonali = ['gmail.com', 'yahoo.it', 'yahoo.com', 'hotmail.it', 'hotmail.com', 'live.it', 'outlook.it', 'libero.it', 'virgilio.it'];

            if (!emailRegex.test(val)) {
                inputEmail.setCustomValidity("Per favore, inserisci un indirizzo email valido.");
            } else if (dominiPersonali.includes(val.split('@')[1])) {
                inputEmail.setCustomValidity("Utilizza un'email professionale (es. nome@studio-medico.it).");
            } else {
                inputEmail.setCustomValidity("");
            }
        });
    }

    // 7. Controllo Corrispondenza Password
    const controllaPassword = () => {
        if (pass1.value !== pass2.value) {
            pass2.setCustomValidity("Le password non coincidono!");
            pass2.classList.add('border-red-500');
            pass2.classList.remove('border-slate-200');
        } else {
            pass2.setCustomValidity("");
            pass2.classList.remove('border-red-500');
            pass2.classList.add('border-slate-200');
        }
    };
    if (pass1 && pass2) {
        pass1.addEventListener('input', controllaPassword);
        pass2.addEventListener('input', controllaPassword);
    }
});
