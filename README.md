A7010E Applied Computer Security – Lab 3
Mutual TLS certificates · TOTP multi-factor authentication · Bloom filter password checker

Group 22 · Thank-God Chisom Williams (thawil-6) · Luleå University of Technology · September 2026

This repository holds the scripts, certificates, data, screenshots and screen recordings from Lab 3. The lab has three exercises:

Mutual TLS with OpenSSL. Self-signed server and client certificates, then a client certificate signed by the server acting as a small CA.
Multi-factor authentication with TOTP. A password login extended with time-based one-time codes from Google Authenticator (RFC 6238).
A Bloom filter password checker. Known leaked passwords are stored in a Bloom filter, and the effect of the false-positive probability p is measured.
Repository layout
.
├── SSLServer.py, SSLClient.py          # Exercise 1: mutual TLS server and client
├── server.crt                          # self-signed server certificate (also the CA for client2)
├── client.crt                          # self-signed client certificate (Question 1)
├── client2.ext, client2.crt            # CA-signed client certificate (Question 2)
├── trusted_clients.pem                 # server trust store = client.crt + server.crt
├── MFA.py                              # Exercise 2: edited TOTP login script
├── MFA_original.py                     # Exercise 2: unmodified instructor version
├── BloomFilterPasswordTest.py          # Exercise 3: lab script (p = 0.05 on line 106)
├── KnownPasswords.txt                  # 56 passwords: 6 original + 50 sourced
├── KnownPasswords_original.txt         # the original 6-password list
├── bloom_p_sweep.py                    # Exercise 3 Q3: measures the real false-positive rate
├── p_sweep.csv, p_sweep.png            # results and figure from bloom_p_sweep.py
├── screenshots/exercise_1..3/          # 51 screenshots, grouped by exercise
└── videos/exercise_1..2/               # 9 screen recordings (.webm, 29 MB)
Private keys are not in this repository. server.key, client.key and client2.key are excluded by .gitignore, together with .venv/, CSRs and the CA serial file. To run Exercise 1 you need to generate your own keys (see below).

Requirements
Linux (tested on Ubuntu 24.04), Python 3, OpenSSL
Python packages: pyotp qrcode matplotlib mmh3 bitarray
For Exercise 2: an authenticator app (Google Authenticator was used)
Ubuntu 24.04 blocks system-wide pip install, so use a virtual environment:

python3 -m venv .venv
source .venv/bin/activate
pip install pyotp qrcode matplotlib mmh3 bitarray
The first import matplotlib can take a minute or two while it builds its font cache.

Exercise 1 – Mutual TLS
Because the private keys are not committed, regenerate the whole set. New keys also mean new certificates, so the committed .crt files will be replaced.

# Server certificate (self-signed, allowed to act as a CA)
openssl req -x509 -newkey rsa:2048 -nodes -sha256 -days 365 \
  -keyout server.key -out server.crt \
  -subj "/C=SE/ST=Norrbotten/L=Lulea/O=A7010E Lab3/OU=Group 22/CN=localhost" \
  -addext "subjectAltName=DNS:localhost,IP:127.0.0.1" \
  -addext "basicConstraints=critical,CA:TRUE" \
  -addext "keyUsage=critical,digitalSignature,keyEncipherment,keyCertSign"

# Question 1: self-signed client certificate
openssl req -x509 -newkey rsa:2048 -nodes -sha256 -days 365 \
  -keyout client.key -out client.crt \
  -subj "/C=SE/ST=Norrbotten/L=Lulea/O=A7010E Lab3/OU=Group 22/CN=lab3-client"

# Question 2: client certificate signed by server.crt
openssl genrsa -out client2.key 2048
openssl req -new -key client2.key -out client2.csr \
  -subj "/C=SE/ST=Norrbotten/L=Lulea/O=A7010E Lab3/OU=Group 22/CN=lab3-client2"
openssl x509 -req -in client2.csr -CA server.crt -CAkey server.key -CAcreateserial \
  -out client2.crt -days 365 -sha256 -extfile client2.ext
openssl verify -CAfile server.crt client2.crt        # should print: OK

cat client.crt server.crt > trusted_clients.pem
Run the server and client in two terminals:

python SSLServer.py      # terminal 1
python SSLClient.py      # terminal 2
SSLClient.py is currently set to client2.crt / client2.key (Question 2). Change it to client.crt / client.key for Question 1. The server exits after one client, because its while loop is commented out.

Results: the handshake used TLS 1.3 with TLS_AES_256_GCM_SHA384. With only client.crt in the trust store, client2.crt was rejected (self-signed certificate in certificate chain). With trusted_clients.pem, both the original and the CA-signed client were accepted.

Exercise 2 – TOTP multi-factor authentication
python MFA.py
A registers MFA and shows a QR code. Scan it with the authenticator app, then press Enter.
B logs in with user name, password and, once MFA is enabled, the 6-digit code.
The secret is the SECRET constant near the top of MFA.py. It must be valid base32. For anything beyond the lab, generate one with pyotp.random_base32().

Changes compared with MFA_original.py: a SECRET constant, a QR window that stays open (plt.show(block=False)), no plot axes, and .strip() on the entered code. The printed messages are unchanged. Run diff MFA_original.py MFA.py to see every change.

Results: after changing the secret, codes from the old authenticator entry were rejected until the new QR code was scanned. Rescanning adds a new entry rather than replacing the old one.

Exercise 3 – Bloom filter password checker
python BloomFilterPasswordTest.py     # interactive; stop with Ctrl+C
python bloom_p_sweep.py               # measured sweep -> p_sweep.csv, p_sweep.png
With 56 passwords and p = 0.05 the filter uses 349 bits and 4 hash functions. bloom_p_sweep.py loads the unmodified BloomFilter class from the lab script and tests 20,000 random strings that are not in the list for each value of p.

p	m (bits)	k	measured false-positive rate
0.001	805	9	0.0009
0.01	536	6	0.0122
0.05	349	4	0.0605
0.1	268	3	0.1022
0.3	140	1	0.3268
0.5 – 1.0	80 → 0	0	1.0000 (every input accepted)
0 or > 1	–	–	crashes with ValueError
For 0 < p < 0.5 the filter behaves as Bloom filter theory predicts. For p ≥ 0.5, int() truncates k to 0 and the filter silently accepts every password. The script also does not validate p.

The 50 added passwords come from NordPass (2025), Comparitech/Cybernews (2025), Huntress (2026), UK NCSC/HIBP (2019) and Keeper (2016). The line-by-line mapping is in the lab report.

Security notes
Never commit private keys. .gitignore excludes *.key.
MFA.py contains a lab-only TOTP secret and test password. Do not reuse them anywhere real.
The certificates are self-signed and only for local testing on localhost.
Academic integrity
This is coursework for A7010E at Luleå University of Technology. Please do not copy it into your own submission; LTU's rules on plagiarism apply.


