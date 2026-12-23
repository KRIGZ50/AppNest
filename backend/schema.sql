CREATE TABLE accounts(
    id INTEGER PRIMARY KEY,
    username TEXT UNIQUE,
    display_name TEXT NOT NULL,
    password_hash TEXT,
    email TEXT UNIQUE NOT NULL,
    developer TEXT NOT NULL
);

CREATE TABLE verification_codes(
    id INTEGER PRIMARY KEY,
    code_hash INTEGER NOT NULL,
    expires_at TEXT NOT NULL,
    email TEXT NOT NULL,
    resends INTEGER NOT NULL,
    attempts INTEGER NOT NULL,
    FOREIGN KEY(email) REFERENCES accounts(email)
);   

CREATE TABLE login_tokens(
    email TEXT PRIMARY KEY,
    token_hash TEXT NOT NULL,
    expires_at TEXT NOT NULL,
    FOREIGN KEY(email) REFERENCES accounts(email)
);

CREATE TABLE ip_attempts(
    ip TEXT PRIMARY KEY, 
    attempts INTEGER NOT NULL
); 