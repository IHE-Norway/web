# Kontrollstatus

- YAML for konfigurasjon, navigasjon og front matter er kontrollert.
- Interne lenker med relative_url, navigasjonsruter og layoutreferanser er kontrollert mot planlagt Jekyll-rutestruktur.
- JavaScript har passert Node-syntakskontroll; CSS-klammebalanse er kontrollert.
- De to logoene ble eksportert fra original AI/PDF til PNG uten endring av proporsjoner.
- Full Jekyll-bygging ble ikke gjennomført lokalt fordi Ruby/Jekyll mangler. Nettleserens kjørbare binærfil var heller ikke tilgjengelig, så faktisk mobilvisning, søk og meny er ikke funksjonstestet.
- Ved første deploy: se Actions for byggefeil; test ruter, mobilmeny, søk, filter, skjermleser, zoom og kontrast manuelt. Faglig innhold og juridiske/organisatoriske opplysninger må godkjennes før offisiell lansering.

## Vedlikeholdsgjennomgang 18.12.2026

- Gjennomgått alle tekstbaserte kildefiler, innholdsmaler, CSS, JavaScript og aktive workflows.
- Lenkesjekken støtter tom baseurl ved flytting til eget domene; ugyldige lenkeadresser stopper ikke resten av gjennomgangen.
- Nye arrangementer hentes fra samlingen på forsiden og teknologifilteret fra profilmetadata. Nyhets- og arrangementsrader deler en mal.
- Seks nettverksfrie Python-regresjonstester, YAML/front matter og JavaScript-syntaks er kontrollert lokalt. Testene kjøres også før lenkesjekken i GitHub Actions.
- Full Jekyll-bygging og nettlesertest kan ikke kjøres lokalt i dette miljøet. GitHub Pages-bygg og manuell kontroll av publisert nettsted er fortsatt nødvendig. Faglig innhold, personvern og organisasjonsinformasjon er fortsatt utkast.

## Strukturendring 21.12.2026
Oppdatert meny og profilkatalog. Valider med SEO-workflow og kontroller undermeny, filtre og intern navigasjon på desktop/mobil. Tidligere kontrollresultater gjelder tidligere versjoner.

SEO-kontrollen inkluderer en test av interne mål, ankre og navigerbarhet fra forsiden.

## Profilvakt – 22.12.2026

- Ukentlig workflow, regresjonstester, kildekontroll, rapport og Gmail-varsling er kjørt i GitHub Actions. Første kjøring fant 29 metadataforslag og én kildeusikkerhet (MPD).
- Etter korrigert Actions-innstilling fullførte ny kjøring; eksisterende pull request ble gjenbrukt, og Gmail API aksepterte varselet. Ny automatisk PR-opprettelse etter rettighetsendringen og faktisk e-postmottak gjenstår å bekrefte.
- Se [driftsveiledning for profilvakten](PROFILVAKT.md) for kjørelogg, avgrensning og godkjenningsrutine.

## Arrangementsvakt – 22.12.2026

- Sju nettverksfrie regresjonstester for iCal, HTML, dato/tid, avlysning, kildevalidering, historikk og duplikater er bestått lokalt. [Første GitHub Actions-kjøring](https://github.com/IHE-Norway/web/actions/runs/51087927597) bestod: begge kilder svarte, to kommende arrangementer ble importert, datafilen ble committet og Pages-bygg ble satt i kø. SEO-kontrollen bestod. En foreldet IHE Europe-kunngjøring er fjernet fra arkivet; kun kommende IHE-webinarer importeres videre. Feilvarsel er ikke utløst under denne feilfrie kjøringen. Se [arrangementsvakt](ARRANGEMENTSVAKT.md).
