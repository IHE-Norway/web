# Arrangementsvakt – drift og feilsøking

## Kilder og tidsplan

- EURIDICE: [iCalendar-feed](https://euridice.org/?post_type=tribe_events&ical=1&eventDisplay=list), offisiell kalender. Importerer tittel, UID, datoer, tidssone når oppgitt, sted og offisiell lenke. All-day sluttdato i iCal er eksklusiv.
- IHE Europe: [webinaroversikt](https://www.ihe-europe.net/IHE_Europe_Webinars), leser daterte kunngjøringer i HTML-blokkene før arkivet. Kildens tittel beholdes på engelsk; klokkeslett vises kun når tidssonen er klart oppgitt.
- Daglig 05:23 UTC (06:23 norsk vintertid, 07:23 sommertid). Kjør manuelt via Actions → Arrangementsvakt – IHE Norge → Run workflow på main.

## Hva publiseres?

Eksisterende norske og redaksjonelle arrangementer i `_events/` påvirkes ikke. Eksterne arrangementer ligger i `_data/external_events.json` og vises i samme kronologiske oversikt, på forsiden og i tidligere arrangementer. Forsiden viser inntil to kommende arrangementer med samme kortmal, dato, logo og norsk omtale som arrangementsoversikten. Kilde merkes, og titler lenker til arrangørens side. Kun metadata importeres, ikke tredjeparts artikler, bilder eller presentasjoner. Eksterne arrangementer med samme dato og tilsvarende tittel slås sammen med EURIDICE først; Connectathon 2027 har også lenke til den redaksjonelle artikkelen. Dobbeltsjekk ved større tittel- eller datoendringer på tvers av kildene.

EURIDICE-arrangementer som er registrert beholdes som historikk når datoen er passert (dette bekrefter ikke at arrangementet faktisk ble gjennomført). IHE Europes HTML-annonser kan inneholde utdaterte datoer; bare kommende eller pågående webinarer vises fra denne kilden. Bruk det offisielle webinararkivet for tidligere webinarer. Et kommende arrangement som forsvinner fra en vellykket kildekontroll fjernes. Ved kildefeil beholdes siste kjente data for den kilden. Automatikken kan ikke tolke alle avlysninger eller endringer som ikke finnes i kildenes metadata. Gjentakelsesregler i iCal krever manuell oppfølging. Nye metadata publiseres uten PR; dette gjelder bare arrangementer, ikke profilvakten.

## Teknisk drift

- `.github/workflows/eventwatch.yml`: tidsplan, test, import, commit, Pages-bygg og varsling.
- `scripts/eventwatch.py`: henter og validerer kilder og oppdaterer datafilen per kilde.
- `scripts/eventwatch_tests.py`: nettverksfrie regresjonstester.
- `scripts/eventwatch_mail.py`: feilvarsling til post@ihe-norge.no med samme Gmail API-secrets som lenkesjekker og profilvakt.
- `_includes/event-list.html`, `_includes/event-card.html`, `_includes/list-row.html`, `index.html`: viser metadata.
- `_data/event_copy.yml`: korte norske, kildebaserte redaksjonelle omtaler og gjenbrukbare serieomtaler, holdt separat fra automatisk datafil. For arrangementer uten spesifikk omtale brukes en generell forklaring av kjent arrangementstype dersom tilgjengelig. Nye, unike arrangementsbeskrivelser oversettes ikke automatisk. Dato, sted og status forvaltes fortsatt av arrangementsvakten.

Workflowen bruker GitHub Actions-token med contents: write og pages: write. Den committer bare den genererte datafilen ved endringer. Den ber deretter om et nytt Pages-bygg med Pages REST API, også ved uendret kalender, slik at datoavhengige lister oppdateres. Første API-kall er verifisert: GitHub returnerte status queued. Ved senere overgang til egendefinert Pages-workflow må denne byggeforespørselen erstattes av tilsvarende bygg/deploy.

## Feilsøking

1. Åpne kjøringen under Actions, sjekk Summary, rapportartifakt og eventuelle varsler.
2. Ved kildefeil: sjekk at offisiell kalender/webinaroversikt fortsatt kan leses. Oppdater parser og tester dersom kilden har endret struktur. Ikke tøm data manuelt ved midlertidig feil.
3. Ved push-feil: kontroller Actions-rettigheter og branch protection, eller om en annen commit kom samtidig. Kjør på nytt; ingen force-push.
4. Ved Pages-feil: sjekk Settings → Pages og Actions. En push med GITHUB_TOKEN trigger ikke automatisk branch-basert Pages. Hvis API-forespørsel ikke støttes av repoets token/oppsett, må Pages bygges gjennom en egen GitHub Actions-publiseringsworkflow eller godkjent alternativ.
5. Ved e-postfeil: se [Gmail-oppsettet](REDAKSJON.md#e-postrapport-fra-lenkesjekken). Rapport beholdes i 30 dager; ingen e-post ved feilfri kjøring.

Lokalt: `python3 -m pip install lxml==6.1.1`, `python3 -m unittest discover -s scripts -p 'eventwatch_tests.py'`, `python3 scripts/eventwatch.py`. Sistnevnte skriver en lokal datafil; ikke commit uverifiserte resultater.

Første versjon har to verifiserte kalenderoppføringer som startdata (HL7 Europe Working Group Meeting og Connectathon 2027). De erstattes av faktiske UID-er ved vellykket import. Sju nettverksfrie regresjonstester er kjørt lokalt. Se [første kjøring](https://github.com/IHE-Norway/web/actions/runs/51087927597): begge kilder kunne leses (to EURIDICE-arrangementer, én eldre IHE Europe-kunngjøring). Datafilen ble automatisk oppdatert, og GitHub Pages aksepterte forespørselen om bygg. Eldre IHE-kunngjøringer utelates fra importen etter første test fordi kilden kan beholde opprinnelige datoer. [SEO-kontrollen](https://github.com/IHE-Norway/web/actions/runs/51087927525) bestod. Faktisk e-postvarsel ved feil er ikke testet for arrangementsvakten; første kjøring hadde ingen feil.
