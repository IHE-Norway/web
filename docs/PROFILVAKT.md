# Profilvakt – drift og feilsøking

Ukentlig kontroll mandager 06:37 UTC (07:37 norsk vintertid, 08:37 sommertid), samt manuell kjøring fra Actions → Profilvakt – IHE Norge → Run workflow. Første kjøring utløses ved oppsett av workflow-filen.

## Godkjenning

1. Les GitHub Actions-rapporten og e-posten til post@ihe-norge.no.
2. Åpne pull request og kontroller diffen i `_data/profile_status.json` mot oppgitte offisielle kilder. Dette er objektive metadata, ikke en vurdering av regulatorisk samsvar.
3. Kontroller eventuelle statuspåstander i fagtekstene, og juster dem i samme pull request ved behov.
4. Merge først når faglig kontroll er fullført. Workflowen merger aldri og skriver aldri til main.
5. Ved nye funn før et eldre forslag er godkjent: vurder det nyeste forslaget og lukk utdaterte forslag; GitHub varsler ved merge-konflikt. Identiske forslag dupliseres ikke. Et avvist forslag med samme innhold gjenopprettes ikke automatisk.

Første pull request etablerer en grunnmåling. Ingen status vises for profiler som ikke har godkjente metadata. Ved utfall som ikke kan fastslås entydig beholdes sist godkjente data. Feil eller usikkerhet vises i rapporten (og varsles per e-post); ved vedvarende feil kan varslet gjentas ukentlig.

## Kilder og avgrensninger

- IHE: domenenes publikasjonsoversikter og ITI Technical Framework Volume 1. Identifisering ved eksakt profilforkortelse. Publikasjonsstadier beholdes på engelsk. En alternativ versjon eller et supplement er ikke automatisk en ny status for grunnprofilen.
- FHIR: offisielle `package-list.json`-historikker når de finnes på konfigurerte kilder. Bare én entydig gjeldende, faktisk publisert pakke; CI-build forkastes. For IHE oppdages motstridende pakke- og domenestatus; ingen gjetning. For andre IHE-profiler hentes eventuell versjon og dato fra domenesiden. Datoen er publiserings-/revisjonsdato for den aktuelle oppføringen, ikke en verifisert klinisk implementeringsdato.
- EURIDICE: status i offisielle spesifikasjonskort og HL7 Europes separate versjonshistorikker, der tilgjengelig. Roadmap-status og pakkestatus er ikke det samme. Nye guider uten kartlegging gir varsel. Endringer i sidens markering eller navn kan kreve parserjustering.
- Bare eksisterende katalogoppføringer overvåkes. Nye profiler legges ikke til automatisk; utgåtte eller ukjente oppføringer skal gjennomgås.
- Norsk fagtekst, NO/EU-merking, forvaltningsansvar og kildevalg i teksten endres ikke automatisk. Eksisterende lenkesjekker dekker brutte lenker.
- E-post ved nye forslag, kilder som krever manuell kontroll eller teknisk feil. Ingen e-post ved uendret, feilfri kontroll. Samme Gmail-secrets som lenkesjekkeren.

## Vanlige feil

- Pull request avvist: Settings → Actions → General → Workflow permissions; sjekk at GitHub Actions har anledning til å opprette pull requests (Allow GitHub Actions to create and approve pull requests). Ingen automatisk godkjenning er implementert. Hvis policy hindrer opprettelse, må en administrator godkjenne innstillingen eller opprette PR fra automasjonens gren.
- Gmail-feil: Se eksisterende lenkesjekkerveiledning. Ikke skriv secrets i logg.
- Uventet HTML eller JSON: Undersøk kilde og oppdater parseren i `scripts/profilecheck.py`, med en test i `scripts/profilecheck_tests.py`.
- MPD: første kildekontroll viste sprik mellom domenets Public Comment-oppføring og FHIR-pakkens trial-use-status; dette er bevisst ikke automatisk korrigert.
- Kjør lokalt: `python3 -m pip install lxml==6.1.1`, `python3 -m unittest discover -s scripts -p "profilecheck_tests.py"` og `python3 scripts/profilecheck.py`. Sistnevnte skriver et lokalt forslag; ikke commit direkte til main. Rapportfilene skal ikke publiseres.
