# GalaBizz – Backend

## 1. Descrierea proiectului

GalaBizz este o platformă destinată analizei și prezentării celor mai profitabile firme din Galați, oferind utilizatorilor acces la clasamente, indicatori financiari, statistici și informații economice.

Echipa Backend este responsabilă de gestionarea datelor, dezvoltarea logicii aplicației și furnizarea informațiilor către interfața Frontend.

## 2. Componența echipei și repartizarea responsabilităților

### Gorgan Andrei – Backend Team Lead & Database Developer

**Branch:** `backend-database`

- Coordonarea echipei Backend.
- Proiectarea arhitecturii backend.
- Proiectarea și administrarea bazei de date PostgreSQL.
- Crearea tabelelor, relațiilor, cheilor și indexurilor.
- Implementarea modelelor SQLAlchemy.
- Gestionarea migrărilor bazei de date.
- Verificarea și integrarea contribuțiilor membrilor.
- Comunicarea și coordonarea cu celelalte echipe.

### Filote Andrei – API Developer

**Branch:** `backend-api`

- Configurarea aplicației FastAPI.
- Dezvoltarea endpoint-urilor REST API.
- Implementarea funcțiilor de căutare, filtrare și paginare.
- Validarea cererilor și răspunsurilor prin Pydantic.
- Documentarea API-urilor prin Swagger.
- Integrarea și colaborarea cu echipa Frontend.

### Chiriac Daria – Business Logic Developer

**Branch:** `backend-logic`

- Implementarea logicii de business.
- Generarea clasamentelor firmelor.
- Calcularea indicatorilor financiari.
- Generarea statisticilor economice.
- Implementarea comparațiilor între firme.
- Colaborarea cu echipa Data Analysis pentru stabilirea metodologiei de calcul.

### Dan Elena – Data Integration Developer

**Branch:** `backend-etl`

- Comunicarea cu echipa Data Analysis.
- Preluarea datelor finale, deja curățate și prelucrate.
- Adaptarea formatului datelor la structura bazei de date PostgreSQL.
- Dezvoltarea mecanismului de import în baza de date.
- Automatizarea importului și actualizării datelor.
- Verificarea compatibilității datelor cu structura bazei de date.
- Gestionarea erorilor apărute în timpul importului.
- Testarea și documentarea procesului de integrare.

### Chiracu Andrei – QA, Security & DevOps Developer

**Branch:** `backend-qa`

- Implementarea testelor automate.
- Testarea funcționalităților și endpoint-urilor API.
- Testarea integrării dintre componente.
- Verificarea securității aplicației.
- Gestionarea erorilor și implementarea sistemului de logging.
- Configurarea verificărilor automate prin GitHub Actions.
- Pregătirea aplicației pentru deployment.

## 3. Tehnologii propuse

| Tehnologie | Utilizare |
|---|---|
| Python | Limbaj de programare |
| FastAPI | Dezvoltarea API-urilor |
| PostgreSQL | Baza de date |
| SQLAlchemy | Interacțiunea cu baza de date |
| Pydantic | Validarea datelor |
| Uvicorn | Serverul aplicației |
| Python-dotenv | Gestionarea configurărilor |
| Alembic | Migrările bazei de date |
| Pandas | Prelucrarea datelor |
| Pytest | Testare automată |
| GitHub | Versionare și colaborare |
| GitHub Actions | Automatizarea verificărilor |

Tehnologiile propuse pot fi ajustate în funcție de cerințele finale ale proiectului.

## 4. Structura propusă a backendului

```text
backend/
├── app/
│   ├── main.py
│   ├── config.py
│   ├── database.py
│   ├── models/
│   ├── schemas/
│   ├── repositories/
│   ├── routes/
│   ├── services/
│   └── etl/
├── migrations/
├── tests/
├── requirements.txt
└── README.md
```

Această structură reprezintă planul arhitectural și va fi implementată progresiv. Directoarele și componentele propuse nu sunt încă implementate integral.

### Migrări SQL și situația patrimonială

Vezi [documentația bazei de date](docs/database.md) pentru migrarea `firma_bilant`, maparea surselor MF și testul SQL.

### Instalare și rulare locală

Aceste instrucțiuni vor putea fi utilizate după implementarea structurii backend, deoarece fișierul `app/main.py` nu există încă.

```bash
cd backend
python -m venv .venv
.venv/Scripts/activate      # Windows
pip install -r requirements.txt
uvicorn app.main:app --reload
```

## 5. Organizarea colaborării pe GitHub

Branch-ul `backend` reprezintă branch-ul comun al echipei.

| Membru | Branch |
|---|---|
| Gorgan Andrei | backend-database |
| Filote Andrei | backend-api |
| Chiriac Daria | backend-logic |
| Dan Elena | backend-etl |
| Chiracu Andrei | backend-qa |

Reguli de colaborare:

- Fiecare membru lucrează pe branch-ul dedicat responsabilității sale.
- Fiecare membru își publică individual contribuțiile, folosind propriul cont GitHub.
- Integrarea contribuțiilor se realizează prin Pull Requests către branch-ul backend.
- Backend Team Lead verifică modificările înainte de integrare.
- Contribuțiile Team Lead-ului sunt verificate de un alt reviewer autorizat.
- Nu se efectuează push direct în main sau backend.
- Nu se utilizează force push.
- Fiecare membru documentează și testează funcționalitățile dezvoltate.
- Parolele, tokenurile și cheile API nu se publică în repository.

Aceste reguli reprezintă convențiile interne ale echipei. Configurarea protecției automate a branch-ului backend rămâne o etapă ulterioară.

## 6. Fluxul de funcționare

Data Analysis → Data Integration → Database → Business Logic → REST API → Frontend

Componenta QA, Security & DevOps asigură verificarea și susținerea întregului flux de dezvoltare.

## 7. Stadiul actual al proiectului

**Ultima actualizare: 02.12.2026**

- [x] Configurarea mediului inițial de dezvoltare.
- [x] Configurarea instrumentelor AI pentru dezvoltare.
- [x] Conectarea la repository-ul GitHub.
- [x] Alegerea preliminară a tehnologiilor.
- [x] Crearea documentației preliminare.
- [x] Stabilirea responsabilităților individuale.
- [x] Repartizarea nominală a membrilor echipei.
- [x] Crearea și publicarea celor cinci branch-uri individuale.
- [x] Verificarea sincronizării branch-urilor.
- [x] Stabilirea regulilor de colaborare.
- [ ] Configurarea protecției branch-ului backend.
- [ ] Definitivarea arhitecturii backend.
- [ ] Proiectarea bazei de date.
- [ ] Definirea contractelor API.
- [ ] Implementarea componentelor individuale.
- [ ] Integrarea cu Data Analysis.
- [ ] Integrarea cu Frontend.
- [ ] Testarea și verificarea securității.
- [ ] Deployment.

**Etapa actuală: System Design – proiectarea arhitecturii backend.**
