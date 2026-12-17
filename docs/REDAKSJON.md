# Redaksjonell arbeidsflyt

1. Redaktør oppretter en gren og redigerer Markdown.
2. Opprett pull request med endringsbeskrivelse.
3. Fagansvarlig sjekker fakta, lenker, versjoner og nasjonale påstander.
4. Publiseringsansvarlig godkjenner og fletter til main.
5. Kontroller at Pages-bygget lykkes og at endringen vises.

## Ny profil
Kopier _profiles/mhd.md. Velg et unikt kort filnavn. Behold metadata title, short, domain, technology, description og source_url (offisiell kilde). Gi en kort forklaring, bruksområde og relaterte profiler. Menyen trenger ikke oppdateres.

## Nyhet
Ny Markdown-fil i _posts med dato i filnavnet, f.eks. YYYY-MM-DD-tittel.md. Metadata med title og description. Bruk ekte publiseringsdato. Fjern prototypenyheten før offisiell lansering.

## Arrangement
Opprett Markdown i _events med title, description og event_date (YYYY-MM-DD). Ikke publiser dato, sted eller påmelding før det er bekreftet.

## Forvaltning
Utpek minst to eiere i organisasjonen. Bruk personlige kontoer med tofaktorautentisering og minste nødvendige tilgang. Gjennomgå lenker og innhold kvartalsvis. Ikke lagre pasientdata, tilgangsnøkler eller interne dokumenter. Avklar lisens for tekst og kode; IHE-logoen har egne bruksregler og omfattes ikke av eventuell kode­lisens.


## Automatisk lenkesjekk

Sjekken kjøres hver mandag ca. kl. 07.17 (Europe/Oslo) i GitHub Actions, og kan kjøres manuelt under Actions → Lenkesjekk – IHE Norge → Run workflow. Den leser det publiserte nettstedets sitemap og navigerbare HTML-sider, tester eksterne HTTP(S)-lenker og registrerer hvilke sider de står på. Rapporten vises i kjøringens Summary, og en CSV med alle lenkene kan lastes ned fra Artifacts i 30 dager.

- **OK:** HTTP 2xx. **Omdirigert:** fungerende adresse som leder videre. Vurder å oppdatere lenken.
- **Brutt:** HTTP 404 eller 410. Kontroller i nettleseren og erstatt med korrekt kilde.
- **Må undersøkes:** f.eks. 403, 429, serverfeil eller tidsavbrudd. Det betyr ikke nødvendigvis at lenken er brutt.

Rapporten merker også ufullstendig dekning. Sjekken tester ikke om innholdet er faglig riktig, mailto-lenker eller fragmenter. Den stopper ikke Pages-publisering og endrer aldri lenker automatisk. Ved bytte til eget domene følger sjekken url/baseurl i _config.yml.

## E-postrapport fra lenkesjekken

Rapporten er adressert til post@ihe-norge.no og sendes etter hver kjøring, også hvis lenkesjekken finner feil. Den inneholder en oppsummering, lenke til kjøringen og CSV-vedlegg hvis tilgjengelig. Hvis SMTP ikke er konfigurert, vises dette i GitHub Actions-sammendraget uten at lenkesjekken stoppes. En SMTP-feil etter konfigurasjon markeres som mislykket utsending.

For å aktivere utsending må en administrator legge inn følgende repository secrets under Settings → Secrets and variables → Actions:

- SMTP_HOST: e-postleverandørens autentiserte SMTP-server.
- SMTP_USERNAME: brukernavn.
- SMTP_PASSWORD: app-passord eller SMTP-nøkkel (ikke vanlig kontopassord hvis leverandøren tilbyr separat nøkkel).
- SMTP_FROM: en avsenderadresse leverandøren godkjenner.

Valgfri repository variable SMTP_PORT: 465 (standard, TLS) eller 587 (STARTTLS). Verifiser at leverandøren tillater autentisert SMTP fra GitHub Actions. Leverandører som krever OAuth/API trenger en tilpasset integrasjon. Legg aldri passord/nøkler i koden, logger eller chat. Når verdiene er lagt inn, kjør lenkesjekk manuelt og bekreft i mottakerens innboks. SMTP-aksept alene bekrefter ikke faktisk levering. GitHub kan ikke sende e-post hvis hele runneren ikke starter eller kjøringen avbrytes før e-poststeget.
