# Redaksjonell arbeidsflyt

1. Redaktør oppretter en gren og redigerer Markdown.
2. Opprett pull request med endringsbeskrivelse.
3. Fagansvarlig sjekker fakta, lenker, versjoner og nasjonale påstander.
4. Publiseringsansvarlig godkjenner og fletter til main.
5. Kontroller at Pages-bygget lykkes og at endringen vises.

## Ny profil
Kopier _profiles/mhd.md. Velg et unikt kort filnavn. Behold metadata title, short, domain, technology, description, relevance og source_url (offisiell kilde). Gi en kort forklaring, bruksområde og relaterte profiler. Menyen trenger ikke oppdateres.

## Nyhet
Ny Markdown-fil i _posts med dato i filnavnet, f.eks. YYYY-MM-DD-tittel.md. Metadata med title og description. Bruk ekte publiseringsdato. Fjern prototypenyheten før offisiell lansering.

## Arrangement
Opprett Markdown i _events med title, description og event_date (YYYY-MM-DD). Legg til event_end (YYYY-MM-DD) for arrangementer over flere dager. Forsiden viser inntil to kommende eller pågående arrangementer ved siste Jekyll-bygg; arrangementer blir liggende i full oversikt. Ikke publiser dato, sted eller påmelding før det er bekreftet.

## Automatisk arrangementsvakt

Eksterne arrangementer hentes daglig fra EURIDICEs iCal-feed og IHE Europes webinaroversikt. Redaksjonelle arrangementer i `_events/` beholdes; importer ligger i `_data/external_events.json`. Ved kildefeil beholdes sist kjente data for den berørte kilden, og post@ihe-norge.no varsles. Ikke rediger importfilen manuelt i normal drift. Se [driftsveiledning](ARRANGEMENTSVAKT.md).

## Forvaltning
Utpek minst to eiere i organisasjonen. Bruk personlige kontoer med tofaktorautentisering og minste nødvendige tilgang. Gjennomgå lenker og innhold kvartalsvis. Ikke lagre pasientdata, tilgangsnøkler eller interne dokumenter. Avklar lisens for tekst og kode; IHE-logoen har egne bruksregler og omfattes ikke av eventuell kode­lisens.


## Automatisk lenkesjekk

Sjekken kjøres hver mandag ca. kl. 07.17 (Europe/Oslo) i GitHub Actions, og kan kjøres manuelt under Actions → Lenkesjekk – IHE Norge → Run workflow. Den leser det publiserte nettstedets sitemap og navigerbare HTML-sider, tester eksterne HTTP(S)-lenker og registrerer hvilke sider de står på. Rapporten vises i kjøringens Summary, og en CSV med alle lenkene kan lastes ned fra Artifacts i 30 dager.

- **OK:** HTTP 2xx. **Omdirigert:** fungerende adresse som leder videre. Vurder å oppdatere lenken.
- **Brutt:** HTTP 404 eller 410. Kontroller i nettleseren og erstatt med korrekt kilde.
- **Må undersøkes:** f.eks. 403, 429, serverfeil eller tidsavbrudd. Det betyr ikke nødvendigvis at lenken er brutt.

Rapporten merker også ufullstendig dekning. Sjekken tester ikke om innholdet er faglig riktig, mailto-lenker eller fragmenter. Den stopper ikke Pages-publisering og endrer aldri lenker automatisk. Ved bytte til eget domene følger sjekken url/baseurl i _config.yml.

## E-postrapport fra lenkesjekken

Rapporten sendes med Gmail API over HTTPS til post@ihe-norge.no etter hver kjøring, også hvis lenkesjekken finner feil. Den inneholder en oppsummering, lenke til kjøringen og CSV-vedlegg hvis tilgjengelig. GitHub bruker OAuth 2.0 med bare sendetilgangen https://www.googleapis.com/auth/gmail.send. SMTP er ikke lenger i bruk. Det gamle SMTP-skriptet er fjernet fra aktiv kode; det kan finnes i Git-historikken.

### Engangsoppsett

1. Logg inn i Google Cloud Console med den dedikerte Gmail-kontoen og opprett et prosjekt. Aktiver Gmail API.
2. Konfigurer Google Auth Platform (External for vanlig Gmail; bruk den dedikerte kontoen som testbruker om nødvendig). For varig drift må appen ikke bli stående i Testing, der refresh-token normalt utløper etter sju dager.
3. Opprett en OAuth-klient av typen Web application, med autorisert redirect URI https://developers.google.com/oauthplayground.
4. Åpne OAuth 2.0 Playground. Velg Use your own OAuth credentials, Server-side, Offline og Consent Screen. Legg inn klient-ID og klienthemmelighet. Autoriser bare https://www.googleapis.com/auth/gmail.send med den dedikerte Gmail-kontoen og bytt autorisasjonskoden mot en refresh-token.
5. Legg inn følgende repository secrets i GitHub (Settings → Secrets and variables → Actions):

- GMAIL_CLIENT_ID: OAuth-klientens ID.
- GMAIL_CLIENT_SECRET: OAuth-klientens hemmelighet.
- GMAIL_REFRESH_TOKEN: refresh-token fra Google, ikke access-token.
- GMAIL_FROM: full Gmail-adresse til den autoriserte kontoen.

6. Kjør lenkesjekken manuelt og bekreft mottak i innboksen. Fjern gamle SMTP-innstillinger og tilbakekall det ubrukte app-passordet når ny løsning er bekreftet.

Ikke legg nøkler eller tokens i kode, logger eller chat. Hvis konfigurasjon mangler, beholdes lenkerapporten og e-poststeget gir en merknad. Feil ved OAuth eller Gmail markeres som feil i kjøringen uten at hemmeligheter logges. Ved invalid_grant kan en ny autorisering og refresh-token være nødvendig. Gmail-aksept bekrefter ikke faktisk levering. GitHub kan ikke sende e-post hvis runneren ikke starter eller kjøringen avbrytes før e-poststeget. Ved uavklart sendefeil gjøres ikke automatisk nytt sendeforsøk, for å unngå duplikater.


Se også [Lenkesjekker – drift og feilsøking (Word)](IHE_Norge_Lenkesjekker_Drift_og_feilsoking.docx) for fullstendig driftsveiledning, oppsett og feilhistorikk.

## Automatisk profilvakt

Profilvakten følger offisielle kilder for IHE-profilene og de europeiske implementeringsguidene som allerede er i katalogen. Den sjekker publikasjonsstatus, versjon og dato når kildene gir entydige opplysninger. Dette reduserer behovet for manuell kildekontroll, men erstatter ikke faglig vurdering.

- Kjøres hver mandag kl. 07.37 norsk vintertid / 08.37 sommertid (planlagt 06.37 UTC) og manuelt under [Actions → Profilvakt – IHE Norge](https://github.com/IHE-Norway/web/actions/workflows/profilecheck.yml).
- Nye endringsforslag, kildeusikkerhet og feil varsles til post@ihe-norge.no via samme Gmail API som lenkesjekken. Ingen e-post ved feilfri kontroll uten endringer.
- Åpne foreslått pull request, les rapporten og kontroller endringene under **Files changed**. Sammenhold med kildene og vurder om tilhørende fagtekst må oppdateres.
- Godkjenn med **Merge pull request → Confirm merge** først etter faglig kontroll. Avvis med **Close pull request** hvis forslaget ikke skal brukes. Ikke aktiver automatisk merge.
- Kontroller etter sammenslåing at Pages-bygget lykkes og at statusen vises i katalogen. Automatikken endrer bare `_data/profile_status.json`, ikke fagtekst, NO/EU-merking eller hvilke profiler som presenteres.

Se [Profilvakt – drift og feilsøking](PROFILVAKT.md) for kildegrunnlag, oppsett, kjørelogg og feilhåndtering.

## SEO og lansering

Følg [SEO-veiledningen](SEO.md). Bruk unike, beskrivende titler og metabeskrivelser, eventuelt seo_title og seo_description i front matter. Prototypen er merket noindex; aktivering krever eksplisitt indexable: true og at url og production_url samsvarer på godkjent HTTPS-domene. Ikke send prototypens sitemap til søkemotorene. Kontroller SEO-workflowen ved endringer og deretter faktisk publiserte sider.

## Struktur og profilrelevans
Meny og kort styres i _data/navigation.yml. Nye profiler listes automatisk i Profilkatalog. Sett relevance: ["NO"], ["EU"] eller ["NO", "EU"] etter dokumentert relevans. EU inkluderer EURIDICE/EHDS; NO betyr norsk faglig relevans, ikke nødvendigvis produksjon. Oppgi konkret kilde og status i profilteksten. Ved datoendringer i _events/ må nettstedet bygges på nytt.

## Europeiske implementeringsguider

Oppdater `_data/eu_guides.json` for tekst, lenker, relaterte profiler og forvaltningsansvar. Katalogen viser disse i egen seksjon med logoer. Kontroller forvaltningsansvar mot [EURIDICE](https://euridice.org/specifications/); ikke kopier publiseringsstatus som kan bli utdatert. Logoene er hentet fra EURIDICE og lagret lokalt i `assets/images/maintainers/`.
