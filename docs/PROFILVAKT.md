# Profilvakt – drift og feilsøking

Profilvakten er en GitHub Actions-workflow som følger publikasjonsstatus for eksisterende profiler og europeiske implementeringsguider i profilkatalogen. Formålet er å fange opp endringer i offisielle kilder uten løpende manuell overvåkning. Den krever ingen egen server, og publiserer aldri endringer uten redaksjonell godkjenning.

## Kjøring og rapport

Ukentlig kontroll mandager 06:37 UTC (07:37 norsk vintertid, 08:37 sommertid), samt manuell kjøring fra Actions → Profilvakt – IHE Norge → Run workflow. Kjøring utløses også når selve workflow-filen endres på main. GitHub kan forsinke planlagte kjøringer.

Åpne [Profilvakt i Actions](https://github.com/IHE-Norway/web/actions/workflows/profilecheck.yml) og velg en kjøring. Under **Summary** finnes kildefunn og eventuelle forslag. Rapporten (`profilecheck-report.txt` og `profilecheck-result.json`) lagres også som artifact `profilvakt-rapport` i 30 dager. En grønn kjøring betyr at automatikken har gjennomført kontrollen, ikke at alle kilder er entydige.

**Arbeidsflyt:** Offisielle kilder → sammenligning med godkjente metadata → rapport og eventuelt pull request/e-post → faglig godkjenning → merge til main → vanlig Jekyll/Pages-bygg.

## Godkjenning

1. Les GitHub Actions-rapporten og e-posten til post@ihe-norge.no.
2. Åpne pull request og kontroller diffen i `_data/profile_status.json` mot oppgitte offisielle kilder. Dette er objektive metadata, ikke en vurdering av regulatorisk samsvar.
3. Kontroller eventuelle statuspåstander i fagtekstene, og juster dem i samme pull request ved behov.
4. Velg **Merge pull request → Confirm merge** først når faglig kontroll er fullført. Ved avvisning velg **Close pull request**. Workflowen merger aldri og skriver aldri til main. Ikke aktiver auto-merge.
   Kontroller at Pages-bygget lykkes, og at metadataene vises i katalogen og på relevante profilsider.
5. Ved nye funn før et eldre forslag er godkjent: vurder det nyeste forslaget og lukk utdaterte forslag; GitHub varsler ved merge-konflikt. Identiske forslag dupliseres ikke. Et avvist forslag med samme innhold gjenopprettes ikke automatisk.

Første pull request etablerer en grunnmåling. Ingen status vises for profiler som ikke har godkjente metadata. Ved utfall som ikke kan fastslås entydig beholdes sist godkjente data. Feil eller usikkerhet vises i rapporten (og varsles per e-post); ved vedvarende feil kan varslet gjentas ukentlig.

## Kilder og avgrensninger

- IHE: domenenes publikasjonsoversikter og ITI Technical Framework Volume 1. Identifisering ved eksakt profilforkortelse. Publikasjonsstadier beholdes på engelsk. En alternativ versjon eller et supplement er ikke automatisk en ny status for grunnprofilen.
- FHIR: offisielle `package-list.json`-historikker når de finnes på konfigurerte kilder. Bare én entydig gjeldende, faktisk publisert pakke; CI-build forkastes. For IHE oppdages motstridende pakke- og domenestatus; ingen gjetning. For andre IHE-profiler hentes eventuell versjon og dato fra domenesiden. Datoen er publiserings-/revisjonsdato for den aktuelle oppføringen, ikke en verifisert klinisk implementeringsdato.
- EURIDICE: status i offisielle spesifikasjonskort og HL7 Europes separate versjonshistorikker, der tilgjengelig. Roadmap-status og pakkestatus er ikke det samme. Nye guider uten kartlegging gir varsel. Endringer i sidens markering eller navn kan kreve parserjustering.
- Bare eksisterende katalogoppføringer overvåkes. Nye profiler legges ikke til automatisk; utgåtte eller ukjente oppføringer skal gjennomgås.
- Norsk fagtekst, NO/EU-merking, forvaltningsansvar og kildevalg i teksten endres ikke automatisk. Eksisterende lenkesjekker dekker brutte lenker.
- E-post ved nye forslag, kilder som krever manuell kontroll eller teknisk feil. Ingen e-post ved uendret, feilfri kontroll. Samme Gmail-secrets som lenkesjekkeren.

## Teknisk oppsett og vedlikehold

| Fil | Funksjon |
| --- | --- |
| `.github/workflows/profilecheck.yml` | Tidsplan, test, kontroll, forslag, rapport og varsling |
| `scripts/profilecheck.py` | Henter, tolker og sammenligner offisielle kilder |
| `scripts/profilecheck_tests.py` | Regresjonstester før kildekontroll |
| `scripts/profilecheck_mail.py` | Varsling via Gmail API |
| `_data/profile_status.json` | Godkjente metadata som nettstedet leser |
| `_layouts/profile.html` og `spesifikasjoner/katalog/index.html` | Presentasjon av status i nettstedet |

Engangsoppsett i repositoriet **IHE-Norway/web**:

1. Under **Settings → Actions → General → Workflow permissions**, aktiver **Allow GitHub Actions to create and approve pull requests** og lagre. Workflowen ber om `contents: write` og `pull-requests: write` for å opprette forslag på en egen gren. Innstillingen åpner teknisk for PR-godkjenning, men profilvakten bruker ikke automatisk godkjenning.
2. E-post bruker eksisterende repository secrets: `GMAIL_CLIENT_ID`, `GMAIL_CLIENT_SECRET`, `GMAIL_REFRESH_TOKEN` og `GMAIL_FROM`. Ingen nye hemmeligheter eller SMTP-oppsett er nødvendig. Mottaker er post@ihe-norge.no. Se [Gmail-oppsett i redaksjonsveiledningen](REDAKSJON.md#e-postrapport-fra-lenkesjekken).
3. Kjør **Run workflow** på main, kontroller Summary, eventuelt PR-forslag og at varsel ved funn mottas. Ved en feilfri kontroll uten funn skal det ikke komme e-post.

Ved endring av katalogens innhold må det kontrolleres at nye oppføringer har korrekt kobling til kildene. Ved endring av kildeformat må parseren og regresjonstestene oppdateres. Status er ikke dokumentasjon på norsk implementering, EHDS-samsvar eller regulatorisk godkjenning.

## Vanlige feil

- Pull request avvist: Settings → Actions → General → Workflow permissions; sjekk at GitHub Actions har anledning til å opprette pull requests (Allow GitHub Actions to create and approve pull requests). Ingen automatisk godkjenning er implementert. Hvis policy hindrer opprettelse, må en administrator godkjenne innstillingen eller opprette PR fra automasjonens gren.
- Gmail-feil: Se eksisterende lenkesjekkerveiledning. Ikke skriv secrets i logg.
- Uventet HTML eller JSON: Undersøk kilde og oppdater parseren i `scripts/profilecheck.py`, med en test i `scripts/profilecheck_tests.py`.
- MPD: første kildekontroll viste sprik mellom domenets Public Comment-oppføring og FHIR-pakkens trial-use-status; dette er bevisst ikke automatisk korrigert.
- Kjør lokalt: `python3 -m pip install lxml==6.1.1`, `python3 -m unittest discover -s scripts -p "profilecheck_tests.py"` og `python3 scripts/profilecheck.py`. Sistnevnte skriver et lokalt forslag; ikke commit direkte til main. Rapportfilene skal ikke publiseres.

## Første verifisering – 22.12.2026

- [Første GitHub Actions-kjøring](https://github.com/IHE-Norway/web/actions/runs/51074551754) fant 29 metadataforslag (22 IHE-profiler og sju EU-guider) og én kildeusikkerhet (MPD).
- Kildekontrollen fungerte, men første opprettelse av pull request ble avvist på grunn av GitHub Actions-rettigheter. Innstillingen for opprettelse av pull requests ble deretter aktivert, og [PR #1](https://github.com/IHE-Norway/web/pull/1) ble opprettet manuelt fra automasjonens forslag.
- Ved ny kjøring av den feilede jobben fullførte alle steg, eksisterende PR ble identifisert uten duplikat, og Gmail API aksepterte e-postvarslet. Faktisk mottak i innboksen må bekreftes av mottaker. Opprettelse av en helt ny PR av workflowen etter rettighetsendringen er ennå ikke verifisert uavhengig av den eksisterende PR-en.
