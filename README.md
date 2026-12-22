# IHE Norge – nettsted

Startsett for https://github.com/IHE-Norway/web. Statisk Jekyll-nettsted på norsk bokmål. Dette er en prototype med faglig utkast, ikke en ferdig godkjent offisiell nettside.

## Publisering via nettleseren

1. Filene ligger i roten av repositoriet. Åpne repositoriet som administrator.
2. Åpne **Settings → Pages**, under Build and deployment velg **Deploy from a branch**, velg main og /(root), klikk Save. GitHub bygger Jekyll automatisk.
3. Se **Actions** for byggestatus og **Settings → Pages** for nettadressen. Åpne https://ihe-norway.github.io/web/ når bygget er grønt.

Alle filer i et offentlig repo er offentlige, også dokumentasjon ekskludert fra selve nettstedet. Ikke last opp pasientdata, hemmeligheter, personopplysninger, intern dokumentasjon eller upubliserte presentasjoner. Prototypen er også offentlig hvis Pages aktiveres.

## Mapper

- _config.yml: Jekyll-innstillinger, samlinger, nettadresse.
- _layouts: hovedmal, artikkel, kategorilandingsside, profilmal.
- _includes: felles navigasjon og sidefot.
- _data/navigation.yml: fire hovedkategorier, undermenyer og landingskort.
- _profiles: katalog for IHE-profiler (Markdown med metadata).
- _posts: nyheter, navngitt YYYY-MM-DD-tittel.md.
- _events: arrangementer (bruk layout: article, title, description, event_date: YYYY-MM-DD; event_end for flerdagersarrangementer).
- assets: CSS, JavaScript, logoer.
- om-oss, spesifikasjoner, testing, praksis, ehds, medlemskap, ressurser, nyheter: innhold.
- docs: designmanual, redaksjonell veiledning, driftsveiledning og validering. Ikke med i bygget.
- scripts: lenkesjekk, profilvakt, Gmail-varsling og lokale regresjonstester. Ikke med i bygget.
- _data/external_events.json: arrangementsvaktens eksterne arrangementsmetadata.
- _data/profile_status.json: godkjente status-, versjons- og datometadata fra profilvakten.

## Redaktører

Åpne en Markdown-fil på GitHub, klikk blyanten, rediger teksten under metadatafeltet, og opprett pull request for faglig kontroll. Etter godkjenning flettes endringen til main. Nye profiler og nyheter listes automatisk. Se docs/REDAKSJON.md.

## Automatisk vedlikehold

- Lenkesjekken kontrollerer eksterne lenker ukentlig og sender rapport til post@ihe-norge.no. Se [redaksjonell veiledning](docs/REDAKSJON.md#automatisk-lenkesjekk).
- Profilvakten kontrollerer publikasjonsstatus for eksisterende IHE-profiler og europeiske implementeringsguider hver mandag. Nye funn foreslås i en pull request og varsles på e-post; ingen endringer publiseres uten manuell godkjenning. Se [Profilvakt – drift og feilsøking](docs/PROFILVAKT.md).
- Arrangementsvakten henter daglig EURIDICEs iCal-feed og IHE Europes webinaroversikt. Eksterne arrangementer oppdateres automatisk; norske arrangementer vedlikeholdes redaksjonelt. Se [Arrangementsvakt – drift og feilsøking](docs/ARRANGEMENTSVAKT.md).
- Kontrollene bruker GitHub Actions og samme Gmail API-oppsett. Ingen separat server er nødvendig.

## Lokal utvikling (frivillig)

Med Ruby/Bundler installert: `bundle install`, deretter `bundle exec jekyll serve`. Åpne adressen terminalen oppgir. Gemfile bruker GitHub Pages-kompatible avhengigheter. Kjør Python-testene fra repoets rot med `python3 -m unittest discover -s scripts -p "test_*.py"`; testene sender ikke e-post eller gjør nettverkskall. Profilvaktens egne tester kjøres med `python3 -m unittest discover -s scripts -p "profilecheck_tests.py"` etter installasjon av `lxml==6.1.1`.

## Før lansering

- Bekreft grafisk profil og logoens friplass.
- Gjennomgå fagtekst, styre/vedtekter, medlemsvilkår, kontaktkanal og norske kilder.
- Fjern prototypenyheten og prototypemerking først etter godkjenning.
- Test alle lenker, sider, søkefilter, mobilvisning, tastatur/skjermleser.
- Godkjenn personverntekst, administratorroller og domene. Aktiver HTTPS.
- Beskytt main med krav om gjennomgang, og utvid eventuelt til GitHub Actions med egne automatiske kvalitetskontroller før produksjon.

Offisiell oppsettsveiledning: https://docs.github.com/en/pages/setting-up-a-github-pages-site-with-jekyll/creating-a-github-pages-site-with-jekyll

## Eget domene senere

Testen bruker `baseurl: "/web"` og alle interne lenker benytter Jekylls relative_url-filter. Når domenet kobles til dette repositoriet, sett url til den nye HTTPS-adressen og baseurl til tom streng dersom nettstedet skal ligge på roten av domenet. Konfigurer DNS og HTTPS i Pages etter gjeldende GitHub-veiledning.

## Søkemotoroptimalisering

Prototypen er konfigurert med noindex. Ikke endre indexable før nettstedet er godkjent og riktig HTTPS-domene er på plass. Ved lansering må url og production_url samsvare. Se [SEO-veiledningen](docs/SEO.md) for lanseringssjekk, Search Console og automatiske kvalitetskontroller.

## Gjeldende struktur
Om IHE Norge · Profiler og spesifikasjoner · IHE i praksis · Aktuelt. Testing og Gazelle ligger under IHE i praksis. Se [nettstedkart](docs/NETTSTEDKART.md). Profilkatalogen har uavhengige NO/EU-merker; kontakt er post@ihe-norge.no. Testnettstedet forblir noindex.
