# LFD121 – Capitolo 14. Cryptography
*Usare correttamente la crittografia* · Parte 3 – Verifica e argomenti specialistici · Lezione: **Applying Cryptography**

> Fonte: [OpenSSF – LFD121, sezione "Cryptography"](https://github.com/ossf/secure-sw-dev-fundamentals/blob/main/docs/lfd121.md#cryptography) (CC-BY 4.0). Riassunto e traduzione miei.

## Obiettivi
1. Cos'è la crittografia.
2. Le basi della cifratura **simmetrica** (a chiave condivisa).
3. Le basi degli **hash crittografici**.
4. Le basi della crittografia **a chiave pubblica** (asimmetrica).
5. Come archiviare le **password** in modo *sicuro*.
6. Le basi dei **CSPRNG**.
7. Le basi di **TLS**.
8. Altri argomenti chiave (tempo costante, quantum, TEE…).

## In breve
- **Le 3 regole**:
  1. **Mai inventare** algoritmi o protocolli crittografici;
  2. **mai implementarli da soli** (se c'è un'alternativa);
  3. **prima o poi vengono rotti**: tieniti pronto a sostituirli (*crypto agility*).
- **Simmetrica**: **AES** (128/192/256 bit) in modalità **AEAD**, ad es. **GCM**. **Mai ECB**. No: DES, RC4, 3DES, Blowfish.
- **Hash**: SHA-2 e SHA-3 (ok). No: MD4, MD5, SHA-0, **SHA-1**.
- **Chiave pubblica**: RSA solo con libreria e padding (OAEP), **≥ 3072 bit**. Meglio le curve ellittiche: **X25519** (scambio di chiavi) ed **EdDSA** (firma).
- **Numeri casuali per la sicurezza** → **CSPRNG** (`SecureRandom`, `crypto.getRandomValues`, `secrets` / `os.urandom`, `getrandom`). No: `random` è prevedibile. Niente `%` per ottenere un intervallo (*modulo bias*).
- **Password**: **Argon2id** (oppure bcrypt; PBKDF2 è il più debole). No: in chiaro, hash semplice, hash con salt ma veloce.
- **TLS**: verifica **davvero** il certificato (molte librerie non lo fanno del tutto); configurazione **Mozilla "intermediate"**; test con **SSL Labs**.
- **Confronto di segreti** → funzioni **a tempo costante**.
- **Quantum**: rompe la chiave pubblica classica (Shor) e dimezza i bit della simmetrica (Grover) → **PQC** (ML-KEM, ML-DSA…), schemi **ibridi PQ/T**, **AES-256**.
- **Cryptographic Failures = OWASP 2021 #2**.

---

## 1. Introduzione
- **Crittografia** = trasformare dati in forma non intelligibile e viceversa. **Crittoanalisi** = annullare quella trasformazione senza conoscerne i dettagli.
- **La crittografia non risolve tutto**: la maggior parte delle vulnerabilità **non c'entra nulla** con la crittografia (xkcd 538: la "chiave inglese da 5 dollari").
- **A cosa serve**:
  - **confidenzialità** (cifratura);
  - entro certi limiti, **integrità** e **origine** dei dati (firma digitale).
- **Dove si applica**:
  - **at rest** (dati archiviati);
  - **in transit** (dati trasmessi);
  - **in use** (calcolo su dati che restano protetti; più raro).
- **Non cifrare** dati sensibili at rest o in transit (testo in **chiaro**, *cleartext* o *plaintext*) **è una vulnerabilità**. Dati finanziari, sanitari, **PII** → cifrali in transit e at rest, quando è praticabile.
- La crittografia usata male dà una **falsa sicurezza**, e gli errori sono difficili da vedere per chi non è esperto, quindi vengono sfruttati per anni.
- **Leggi**: le esportazioni USA erano fortemente limitate fino al 1992. Dal 2021 i progetti OSS devono notificare solo se usano **crittografia "non standard"**.
- **Cryptographic Failures** = **OWASP 2021 #2** (nel 2017 era #3 *Sensitive Data Exposure*). **CWE-319** trasmissione in chiaro di informazioni sensibili; **CWE-326** cifratura troppo debole.

### Le 3 regole
1. **_Mai_ sviluppare un proprio algoritmo o protocollo crittografico.** Serve un dottorato in crittografia. Usa ciò che è stato **verificato pubblicamente** da crittografi affidabili.
2. **_Mai_ implementare da soli algoritmi o protocolli** (se c'è un'alternativa). Ci sono regole di implementazione speciali che la maggior parte degli sviluppatori non conosce: **piccoli errori diventano vulnerabilità enormi**. Riusa implementazioni buone.
3. **Gli algoritmi e i protocolli vengono rotti, prima o poi.** Verifica che quelli che scegli siano ancora robusti e **preparati a sostituirli**.
- **Scegliere una libreria**: molta **revisione pubblica** e un'**API facile da usare correttamente**. Prima di scegliere un algoritmo, **controlla che non sia stato rotto di recente**.

---

## 2. Cifratura simmetrica (a chiave condivisa)
- Testo in chiaro + chiave → **ciphertext**, e viceversa con la **stessa chiave**. Bisogna quindi far arrivare la chiave a chi deve decifrare.
- È **velocissima** (spesso accelerata in hardware) ed è la base di molti sistemi.

### Algoritmi
| Algoritmo | Stato | Perché |
|---|---|---|
| **AES** (128/192/256 bit) | Sì: standard | velocissimo; 128 bit bastano per la maggior parte degli usi (ma vedi quantum, §8) |
| **Twofish** | Sì | finalista del concorso AES, nessuna vulnerabilità pratica nota |
| **DES** | No | chiave da 56 bit, troppo corta |
| **RC4** | No | molte vulnerabilità |
| **3DES** | No | blocchi da 64 bit → **birthday attack** su grandi quantità di dati con la stessa chiave |
| **Blowfish** | No | blocchi da 64 bit, stesso problema |

### Modalità (per gli algoritmi a blocchi)
> **Mai usare la modalità ECB (Electronic Code Book).**
- **ECB**: blocchi uguali danno ciphertext uguali, quindi rivela la struttura dei dati. È di fatto una modalità di debug. Es. il **"pinguino ECB"**: l'immagine di Tux cifrata in ECB è ancora riconoscibile, mentre in GCM sembra rumore.
- **CBC**: storico, ma **sequenziale** (lento su più core), e spesso vulnerabile se il dato non viene verificato prima (padding oracle) → **evitalo**.
- **AEAD** (*Authenticated Encryption with Associated Data*): garantisce **confidenzialità + integrità** grazie a un **tag** che rileva le manomissioni. Molte altre modalità danno solo confidenzialità.
- **GCM** (*Galois/Counter Mode*): l'AEAD più comune, veloce e **parallelizzabile** (il *counter* permette la parallelizzazione, la parte *Galois* l'integrità). **AES-GCM** è molto diffuso.

---

## 3. Hash crittografici (impronte digitali)
- **Cos'è**: una funzione che prende dati di **lunghezza arbitraria** e produce un valore di **lunghezza fissa**. È **one-way**: dall'hash non si risale ai dati.
- **Deve essere impraticabile trovare**:
  1. **un messaggio con un hash dato** → *preimage resistance*;
  2. **un altro messaggio con lo stesso hash di un messaggio dato** → *second preimage resistance*;
  3. **due messaggi qualsiasi con lo stesso hash** → *collision resistance*.

| Algoritmo | Stato |
|---|---|
| **SHA-2** (SHA-256, SHA-512) | Sì (nessuna rottura completa pubblica) |
| **SHA-3** | Sì |
| **SHA-1** | No: deprecato da NIST nel **2011**: non è più un hash crittografico. Abbandonalo **subito** |
| **MD4, MD5, SHA-0** | No: rotti |

- **Caso reale: Git e SHA-1**:
  - git dipendeva da SHA-1 per design. Usa una variante "hardened", ma gli attacchi migliorano sempre;
  - la migrazione a SHA-256 è stata difficile perché **git non era progettato per cambiare algoritmo**;
  - **lezione**: progetta pensando alla **sostituibilità** (*crypto agility*).

---

## 4. Crittografia a chiave pubblica (asimmetrica)
- **Coppia di chiavi**: una **privata** (va tenuta segreta!) e una **pubblica** (si distribuisce).
- **Usi**:
  - **Cifratura**: chiunque cifra con la chiave pubblica, solo chi ha la privata decifra. È lenta, quindi di solito si cifra una **chiave simmetrica**, e con quella il messaggio (cifratura ibrida).
  - **Firma digitale**: si firma con la privata, chiunque verifica con la pubblica.
  - **Scambio di chiavi**: due parti ottengono una chiave condivisa senza che un osservatore passivo possa ricavarla.

### RSA
- Si può usare per tutti e tre gli scopi, ma **non implementarlo da solo**: "è solo un'esponenziazione" è una trappola.
  - Parametri deboli che *sembrano* accettabili lo rendono banale da rompere.
  - Serve il **padding** (**OAEP**), difficile da implementare (attacco di **Manger**).
  - Trail of Bits: *"Seriously, stop using RSA"*.
- **Lunghezze delle chiavi** (NIST SP 800-57):

| RSA | Equivalente simmetrico | Stato |
|---|---|---|
| 1024 bit | ~80 bit | No: insicuro |
| 2048 bit | 112 bit | appena accettabile (NIST: fino al 2030) |
| **3072 bit** | **128 bit** | Sì: **minimo consigliato** |
| 15360 bit | 256 bit | – |

### Curve ellittiche (ECC)
- **Chiavi molto più corte** a parità di sicurezza; i brevetti sono in gran parte scaduti.
- **X25519** per lo **scambio di chiavi**, **EdDSA** per la **firma**. **ECIES** combina lo scambio di chiavi ECC con la cifratura simmetrica.
- **DSS** (FIPS 186-5): standard NIST di firma; supporta RSA, **ECDSA** ed **EdDSA**.
- **Scambio di chiavi**: **Diffie-Hellman** (il più antico), **ECDH** (con le curve ellittiche).
- Usa implementazioni affidabili e **controlla i parametri**, soprattutto la lunghezza della chiave.

---

## 5. CSPRNG (Cryptographically Secure Pseudo-Random Number Generator)
- **Quando serve**: per ogni valore che **un attaccante non deve poter indovinare** (chiavi private, nonce, **session id**, token…), compresi i valori passati e futuri.
- **"random" nei linguaggi = prevedibile**. È un'eredità delle **simulazioni Monte Carlo**, dove serviva riprodurre le sequenze: algoritmi tipo **LCG** con seed indovinabili (data e ora).
- Un **buon CSPRNG**:
  - non permette di prevedere il prossimo output da quelli passati;
  - non rivela gli output passati se lo stato interno viene compromesso.
  - Di solito ha **"secure" o "crypto" nel nome**. Algoritmi noti: Yarrow, Fortuna, Hash_DRBG, HMAC_DRBG, CTR_DRBG.
- **Mai Dual_EC_DRBG**: è considerato **sovvertito**.

| Linguaggio | Prevedibile | Crittograficamente sicuro |
|---|---|---|
| Java | `Random()` | `SecureRandom()` |
| C# | `System.Random` | `System.Security.Cryptography.RandomNumberGenerator` |
| JavaScript | `Math.random` | `window.crypto.getRandomValues` / `crypto.randomBytes` |
| Python | `random` | `os.urandom` *(il corso scrive `os.random`, refuso)*; oppure il modulo `secrets` |
| Ruby | `rand` | `SecureRandom.rand` |

- **Seed**:
  - normalmente **non serve**, le librerie si inizializzano da sole in modo sicuro. Doverlo fare è un **cattivo segno**;
  - mai usare data e ora come seed;
  - usa il **CSPRNG del kernel**, che raccoglie entropia da più dispositivi hardware.
- **Linux**:
  - **`getrandom()`** è la scelta preferita;
  - **`/dev/urandom`** quando `getrandom` è scomodo (es. negli script shell);
  - **`/dev/random`** (o l'opzione equivalente di `getrandom`) **blocca** finché l'entropia stimata è alta: solo in casi speciali, come chiavi a lunga durata, e di solito non serve.
- **IoT**:
  - un report del 2021 trova ~**35 miliardi** di dispositivi con RNG insicuri;
  - cause: accesso **diretto all'hardware RNG** e **codici di errore ignorati**. Gli RNG hardware hanno velocità limitata e possono non essere davvero casuali;
  - usa il CSPRNG di un OS per IoT, alimentato da più sorgenti hardware, e fai **test statistici**.
- **Caso reale: Crypto AG**: la CIA, con l'intelligence della Germania Ovest, possedeva l'azienda e vendeva prodotti crittografici con la generazione di numeri "casuali" volutamente sovvertita (rivelato nel 2020).
- **Intervallo casuale (0..N)**:
  - **mai `%`** (o `mod`): alcuni valori diventano più probabili (**modulo bias**);
  - usa la funzione della libreria CSPRNG che restituisce un intervallo **senza bias** (tecniche: rejection sampling, algoritmo di Lemire).

> **Caso reale – Debian/Ubuntu OpenSSL (CVE-2008-0166)**
> - **2006**: per eliminare un warning, Debian modifica OpenSSL e **distrugge il generatore casuale** delle chiavi. La modifica **non viene proposta all'upstream**, che avrebbe potuto verificarla.
> - **Fino al 2008**: tutte le chiavi generate su Debian e Ubuntu (anche le chiavi **SSH**) sono **prevedibili**.
> - **2015**: molte di queste chiavi erano ancora in uso, anche su repo GitHub importanti (Spotify, Yandex, Python core).

---

## 6. Archiviare le password
**Autenticazione in ingresso**: tre approcci.
1. **Delegare** a un altro servizio (OAuth, OpenID). Comodo, ma devi **fidarti** del servizio, e questo **vede ogni login** (privacy).
2. **Chiave privata** dell'utente (SSH, HTTPS con certificato client). Il server conserva solo la **chiave pubblica**: conta l'integrità, la confidenzialità è meno critica. Ma l'utente deve configurarla.
3. **Password** (almeno in parte). Hanno problemi noti, quindi se le usi **falle bene**.

> Un database di password è un bersaglio ambito: **va progettato in modo che, anche se rubato, non sia facilmente sfruttabile.**

| Approccio | Funziona? | Perché |
|---|---|---|
| Password in chiaro | No | chi ruba il DB ha tutte le password |
| Hash semplice (MD5, SHA-1, SHA-256) | No | brute force di **miliardi** di tentativi al secondo |
| Hash con **salt** per utente | No | gli hash moderni sono troppo veloci: si indovina comunque |
| **Hash crittografico iterato con salt per utente** (*key derivation*) | Sì | rende ogni tentativo **costoso** |

**Algoritmi corretti**
| Algoritmo | Valutazione |
|---|---|
| **Argon2id** | **la scelta di default oggi**: robusto contro attacchi software e hardware |
| **bcrypt** | buono contro il software; richiede più RAM di PBKDF2 ma è più debole di Argon2id contro l'hardware |
| **PBKDF2** | il **più vulnerabile** ad attacchi hardware (GPU, circuiti dedicati: piccolo circuito, poca RAM). Evitalo nei sistemi nuovi |
| **scrypt** | robusto contro l'hardware, ma meno studiato di Argon2id |
- **Parametri**: segui la **OWASP Password Storage Cheat Sheet**.
- Permetti agli utenti di attivare la **2FA**.
- **Mai solo lato client**: l'hash lato client va bene (il server non vede la password), ma **deve esserci anche lato server**. Altrimenti l'hash salvato **equivale a una password in chiaro**: chi lo ruba modifica il client e accede.

> **Caso reale – Ashley Madison (2015)**: usava correttamente **bcrypt**, ma in molti casi salvava *anche* un hash **MD5**. Gli attaccanti hanno usato gli MD5 per craccare **11 milioni** di password in **10 giorni**.
>
> **Caso reale: Meta (2024)**: multa di **91 milioni di euro** per aver conservato le password **in chiaro**.

---

## 7. TLS (Transport Layer Security)
- **Cos'è**: un protocollo che garantisce **confidenzialità e integrità** tra due parti in rete. Il predecessore insicuro è **SSL** (i due termini vengono spesso confusi).
- **Dove si usa**: è dietro `https://`, e protegge anche lo scambio di email tra MTA.

### Validare il certificato
- **Lato server**: serve un **certificato**.
  - Un certificato auto-firmato va bene **solo per i test**.
  - Altrimenti ottienilo da una **CA**; **Let's Encrypt** è gratuita.
- **I browser** hanno un insieme configurabile di chiavi pubbliche delle CA (proprio o del sistema operativo) e verificano tutto automaticamente.
- **Se scrivi un client non-browser**: molte librerie TLS **non verificano del tutto** il certificato. Possono accettare:
  - nessun certificato;
  - un certificato di un **altro** sito;
  - un certificato **scaduto**.
  - Rif. *"The Most Dangerous Code in the World"* (2012). Probabilmente stai usando un'API di basso livello.
- **CWE-295 Improper Certificate Validation** (CWE Top 25).

### Ciphersuite
- **Ciphersuite** = l'insieme di algoritmi (e lunghezze delle chiavi) negoziato all'inizio della connessione. Contano i default e la configurazione al deploy.
- Es. `TLS_AES_128_GCM_SHA256` = AES a 128 bit in GCM + SHA-256.
- **Mozilla "Security/Server Side TLS"** propone tre profili:
  - **Modern**: il più sicuro, ma alcuni client non si collegano;
  - **Intermediate**: compromesso, **consigliato nella maggior parte dei casi**;
  - **Old**: per client molto vecchi, molto più debole.
- **Test**: **Qualys SSL Labs – SSL Server Test** (funziona con TLS nonostante il nome, e segnala se SSL è abilitato).

---

## 8. Altri argomenti
### Dove cercare consigli
- La regola resta: **non creare né implementare crittografia**, riusa ciò che è riconosciuto.
- **Fonti**: Mozilla Server Side TLS, **NIST SP 800-57**, Cisco *Next Generation Cryptography*.

### Confronti a tempo costante
- **Il problema**: un normale `==` si ferma al primo byte diverso, quindi **il tempo di risposta rivela informazioni**. L'attaccante indovina un carattere alla volta.
- *"Via rete non si possono misurare queste differenze"* è **falso**: la statistica elimina il rumore della latenza.
- Usa un **confronto a tempo costante** (*fixed-time*): dipende solo dalla lunghezza, non dai valori. Non c'entra con l'O(1).

| Piattaforma | Funzione |
|---|---|
| Node.js | `crypto.timingSafeEqual` |
| Rails | `ActiveSupport::SecurityUtils.secure_compare` |
| Java | `MessageDigest.isEqual` (Guava: `HashCode::equals`) |
| C#/.NET | `CryptographicOperations.FixedTimeEquals` |
| C/OpenSSL | `CRYPTO_memcmp` |
- **Quando usarlo**:
  - **serve** quando confronti direttamente **session key, token, MAC** con un valore salvato;
  - non serve per un hash iterato calcolato sul server (all'attaccante costerebbe troppo tempo generare i valori).

### Ridurre il tempo in cui chiavi e dati in chiaro esistono
- **Least privilege nel tempo**: chiavi, password e dati decifrati vanno tenuti in memoria il meno possibile.
- **Bloccare la memoria**: `mlock()` / `VirtualLock()`, così non finisce su disco (swap).
- **Cancellare dopo l'uso**:
  - il compilatore può **eliminare** la sovrascrittura se nessuno legge più quei valori;
  - i linguaggi con **garbage collector** fanno copie nascoste e spesso non permettono di cancellare.
  - **C/C++**: `explicit_bzero` (Linux), `SecureZeroMemory` (Windows). **.NET**: `SecureString`.

### Confidential computing (TEE)
- Calcolo dentro un **ambiente di esecuzione fidato in hardware** (**TEE**, "enclave"), nella CPU o nella GPU.
- **Cosa deve garantire**: **isolamento** e **remote attestation** (dimostrare che l'ambiente è autentico ed esegue il codice atteso).
- Le TEE sono state **violate più volte** da chi ha accesso fisico all'hardware.
  - **Non affidartici** se l'attaccante controlla l'hardware.
  - Usale per **rafforzare il least privilege** quando ti fidi di chi gestisce l'hardware.

### Cifratura omomorfica
- **Calcoli direttamente sui dati cifrati**, senza mai decifrarli.
- Costa **ordini di grandezza** più calcolo, quindi oggi è rara.
- **FHE** (*fully homomorphic*, calcoli arbitrari, la più lenta) vs **parzialmente omomorfica** (solo certe operazioni, più efficiente).

### Calcolo quantistico
- **Algoritmo di Shor**: un computer quantistico *crittograficamente rilevante* romperebbe **tutta la crittografia a chiave pubblica classica** (RSA, ECC, DH). Non si sa se e quando arriverà.
- **Post-Quantum Cryptography (PQC)**: standard NIST.
  - **ML-KEM** (FIPS 203, da Kyber) per lo **scambio di chiavi**;
  - **ML-DSA** (FIPS 204, Dilithium), **SLH-DSA** (FIPS 205, SPHINCS+) e **FN-DSA** (FIPS 206, Falcon, non ancora definitivo al momento della scrittura) per le **firme**.
  - **Implementazioni**: **Open Quantum Safe** (Linux Foundation, PQCA). Già usata da Signal, Chrome, iMessage, Cisco.
- **Algoritmo di Grover**: **dimezza i bit effettivi** della crittografia simmetrica.
  - **AES-128** → equivale a 64 bit (no); **AES-256** → 128 bit (ok).
  - La simmetrica e gli hash si salvano con chiavi e output **più lunghi**. ENISA-ECCG (2025): chiavi simmetriche ≥ **192 bit**, hash ≥ **384 bit**.
- **Crypto agility**: progetta in modo da poter cambiare algoritmo (es. da RSA a ML-KEM) senza riscrivere il codice.
- **"Harvest now, decrypt later"**: c'è chi registra oggi il traffico per decifrarlo domani. Se i tuoi dati devono restare segreti per anni, **agisci ora**.
- **Problemi della PQC**: supporto hardware in ritardo; ciphertext e firme **molto più grandi** (pesanti su reti con MTU piccola come Zigbee e BLE).
- **Circa metà** degli algoritmi PQC del concorso NIST **non ha mantenuto** la sicurezza dichiarata. **SIKE** è stato rotto nel 2022 da un **computer normale**.
  - → Usa un **ibrido PQ/T** (*Post-Quantum/Traditional*, RFC 9794): **algoritmo post-quantum + algoritmo classico**, così se il primo cade sei ancora protetto dal secondo.

### Umiltà
- Pensare che gli algoritmi attuali non saranno mai rotti è **arroganza**.
- **Pianifica il "quando", non il "se"**, e documenta il piano per tutti gli sviluppatori (es. in `CONTRIBUTING.md`).
- Chiedi il parere di **esperti**: gli errori crittografici sono devastanti e durano anni perché non si vedono.

---

## Quiz del corso (dal testo)

Prova a rispondere prima di aprire la soluzione.

<details><summary><b>3.1a</b> Affermazioni vere — (a) AES supporta chiavi da 128/192/256 bit · (b) GCM è una buona modalità · (c) "3DES è sicuro per grandi volumi di dati" · (d) "usa ECB per la riproducibilità"</summary>
<b>(a) Vero, (b) Vero, (c) Falso, (d) Falso</b> — <i>Perché:</i> 3DES ha blocchi da 64 bit (birthday attack); ECB rivela la struttura</details>

<details><summary><b>3.1b</b> Quale modalità è veloce, parallelizzabile e protegge l'integrità?</summary>
<b>GCM</b> — <i>Perché:</i> non ECB né CBC</details>

<details><summary><b>3.2</b> Affermazioni vere sugli hash — (a) deve essere impraticabile creare un altro messaggio con lo stesso hash di uno dato · (b) SHA-1 non soddisfa più i criteri, passa a SHA-2 o SHA-3 · (c) input di lunghezza arbitraria, output di lunghezza fissa</summary>
<b>(a) Vero, (b) Vero, (c) Vero</b></details>

<details><summary><b>3.3</b> Affermazioni vere sulla chiave pubblica — (a) "RSA a 1024 bit è sicuro" · (b) "conviene reimplementare RSA" · (c) X25519 è diffuso e considerato sicuro</summary>
<b>(a) Falso, (b) Falso, (c) Vero</b></details>

<details><summary><b>3.4</b> Affermazioni vere sui CSPRNG — (a) spesso hanno "secure" o "crypto" nel nome · (b) "random" senza altri indizi è prevedibile · (c) "è facile capire se un CSPRNG è sovvertito"</summary>
<b>(a) Vero, (b) Vero, (c) Falso</b></details>

<details><summary><b>3.5</b> Affermazioni vere sulle password — (a) "delegare l'autenticazione elimina tutti i problemi" (fiducia, privacy) · (b) "SHA-1 va bene per salvare le password" · (c) "PBKDF2 è più sicuro di Argon2id" · (d) Argon2id, bcrypt e PBKDF2 sono hash iterati con salt; tra questi preferisci <b>Argon2id</b></summary>
<b>(a) Falso, (b) Falso, (c) Falso, (d) Vero</b></details>

<details><summary><b>3.6</b> Affermazioni vere su TLS — (a) "le librerie TLS verificano sempre del tutto il certificato" · (b) i browser usano TLS (o SSL) con <code>https:</code> · (c) i browser usano un insieme configurabile di chiavi pubbliche delle CA · (d) configurazioni consigliate su Mozilla Server Side TLS</summary>
<b>(a) Falso, (b) Vero, (c) Vero, (d) Vero</b></details>

<details><summary><b>3.7</b> Affermazioni vere — (a) "via rete non si misura la latenza di un confronto" · (b) ridurre il tempo in cui i dati sono in chiaro · (c) "il quantum renderà inutile tutta la cifratura"</summary>
<b>(a) Falso, (b) Vero, (c) Falso</b> — <i>Perché:</i> rompe la chiave pubblica classica e dimezza i bit della simmetrica; AES-256 resta sicuro</details>

---

## Da ricordare
1. **3 regole**: non inventare, non implementare, preparati alla sostituzione (**crypto agility**, la lezione di git e SHA-1).
2. La crittografia non risolve la maggior parte dei problemi, ma **non cifrare at rest e in transit è una vulnerabilità**. **OWASP #2**.
3. **AES-GCM** (AEAD = confidenzialità + integrità). No: **ECB** (pinguino), CBC, DES, RC4, 3DES, Blowfish (blocchi da 64 bit → birthday attack).
4. Hash: **SHA-2 e SHA-3** (ok); MD5, SHA-0, **SHA-1** (no). Proprietà: preimage, second preimage, collision resistance.
5. RSA solo con libreria e OAEP, **≥ 3072 bit** (1024 ≈ 80 bit: no). Meglio **X25519** ed **EdDSA**.
6. **CSPRNG** per tutto ciò che non deve essere indovinato: "secure" o "crypto" nel nome; `getrandom` / `/dev/urandom`. No: `random`, seed con data e ora, `%` (modulo bias), **Dual_EC_DRBG**. Debian OpenSSL (CVE-2008-0166).
7. **Password**: **Argon2id** > bcrypt > PBKDF2 (parametri OWASP); mai in chiaro, mai hash veloce, mai solo lato client. Ashley Madison (MD5 accanto a bcrypt).
8. **TLS**: verifica il certificato nei client non-browser (CWE-295); **Let's Encrypt**; **Mozilla intermediate**; **SSL Labs**.
9. Confronti di segreti **a tempo costante** (`timingSafeEqual`…).
10. Chiavi in memoria il meno possibile: `mlock`, `explicit_bzero` / `SecureZeroMemory`.
11. **Quantum**: Shor → chiave pubblica rotta → **ML-KEM / ML-DSA**, **ibrido PQ/T**; Grover → **AES-256**. "Harvest now, decrypt later".

## Domande di ripasso
<details><summary>Perché non si deve mai usare ECB?</summary>
Perché blocchi di testo in chiaro uguali producono blocchi cifrati uguali, quindi la struttura dei dati resta visibile (il pinguino ECB). Usa una modalità AEAD come GCM.</details>

<details><summary>Perché un hash SHA-256 con salt non basta per salvare le password?</summary>
Perché SHA-256 è veloce: un attaccante prova miliardi di password al secondo. Serve un algoritmo volutamente costoso (iterato, e con molta memoria) come Argon2id.</details>

<details><summary>Che cosa sbaglia il codice <code>token = random.randint(0, 10**6)</code> in Python?</summary>
Usa un PRNG prevedibile. Per i token serve il modulo <code>secrets</code> (o <code>os.urandom</code>). Inoltre gli intervalli vanno generati senza bias, non con <code>%</code>.</details>

<details><summary>Cosa può andare storto usando una libreria TLS in un client custom?</summary>
Che non verifichi del tutto il certificato: accetta l'assenza di certificato, un certificato di un altro host o uno scaduto (CWE-295). Bisogna controllare cosa verifica la libreria e usare l'API di alto livello.</details>

<details><summary>Perché serve un confronto a tempo costante per i token di sessione?</summary>
Perché un confronto normale si ferma al primo byte diverso: misurando i tempi (anche via rete, con la statistica) l'attaccante può ricostruire il token un carattere alla volta.</details>

<details><summary>Cosa cambia con i computer quantistici e come si risponde?</summary>
Shor rompe RSA, ECC e DH → passare alla PQC (ML-KEM, ML-DSA), meglio in schemi ibridi PQ/T. Grover dimezza i bit della simmetrica → usare AES-256 e hash più lunghi. Serve crypto agility, e per i dati di lunga durata bisogna agire ora (harvest now, decrypt later).</details>

<details><summary>Cosa insegna il caso Debian OpenSSL?</summary>
Una piccola modifica fatta da un non esperto (per eliminare un warning) ha reso prevedibili tutte le chiavi per due anni. Le modifiche al codice crittografico vanno proposte e verificate all'upstream, e un RNG rotto può sembrare funzionante.</details>

<details><summary>Perché 3DES e Blowfish sono sconsigliati anche se la chiave è abbastanza lunga?</summary>
Hanno blocchi da <b>64 bit</b>: con grandi quantità di dati cifrati con la stessa chiave diventano vulnerabili a un <b>birthday attack</b>.</details>

<details><summary>Quali sono le tre proprietà di resistenza di un hash crittografico?</summary>
<b>Preimage resistance</b> (non trovi un messaggio con un dato hash), <b>second preimage resistance</b> (non trovi un altro messaggio con lo stesso hash di uno dato), <b>collision resistance</b> (non trovi due messaggi qualsiasi con lo stesso hash).</details>

<details><summary>Cosa insegna il caso di git e SHA-1?</summary>
Git dipendeva da SHA-1 per progetto e non era pensato per cambiare algoritmo, quindi migrare a SHA-256 è stato difficile. Bisogna progettare per poter sostituire gli algoritmi (<b>crypto agility</b>).</details>

<details><summary>Qual è la lunghezza minima consigliata per RSA e quali alternative a curve ellittiche esistono?</summary>
Almeno <b>3072 bit</b> (equivalenti a 128 bit simmetrici; 2048 è appena accettabile, 1024 è insicuro). Alternative: <b>X25519</b> per lo scambio di chiavi, <b>EdDSA</b> per le firme.</details>

<details><summary>Per generare un token casuale in un intervallo, perché non si usa <code>csprng() % N</code>?</summary>
Il modulo introduce un <b>bias</b>: alcuni valori diventano più probabili di altri. Si usa la funzione della libreria che restituisce un intervallo senza bias (rejection sampling).</details>

<details><summary>In quale ordine il corso consiglia gli algoritmi per salvare le password?</summary>
<b>Argon2id</b> (la scelta predefinita oggi), poi <b>bcrypt</b>, poi <b>PBKDF2</b> (il più vulnerabile agli attacchi hardware). <b>scrypt</b> è robusto ma meno studiato. Parametri secondo l'OWASP Password Storage Cheat Sheet.</details>

<details><summary>Perché fare l'hash della password solo lato client non basta?</summary>
Perché l'hash inviato diventa a tutti gli effetti la password: chi ruba il database degli hash modifica il client e si autentica direttamente. L'hash iterato deve esserci anche lato server.</details>

<details><summary>Quale configurazione TLS di Mozilla consiglia il corso e come la verifichi?</summary>
Il profilo <b>"intermediate"</b>, un compromesso tra sicurezza e compatibilità. La verifichi con <b>Qualys SSL Labs – SSL Server Test</b>.</details>

<details><summary>Perché si usano schemi ibridi PQ/T invece di solo algoritmi post-quantum?</summary>
Perché circa metà degli algoritmi PQC del concorso NIST non ha mantenuto la sicurezza dichiarata (SIKE è stato rotto nel 2022 con un computer normale). Combinando un algoritmo post-quantum e uno classico, se il primo cade resta il secondo.</details>

## Collegamenti
- CIA, autenticazione, MFA e passkey → [03](03-security-basics.md)
- Least privilege, segreti → [04](04-secure-design-principles.md)
- OAuth, OIDC, WebAuthn, rate limiting → [07](07-input-validation.md)
- Cookie, sessioni, HSTS, side channel → [10](10-sending-output.md)
