# Søkemotoroptimalisering – IHE Norge

## Prototypen skal ikke indekseres

Søkeindeksering er avslått i `_config.yml`:

```yaml
indexable: false
production_url: ""
```

Alle HTML-sider, inkludert profildokumenter, arrangementer, nyheter og 404, får `<meta name="robots" content="noindex, noimageindex">` med denne innstillingen. Hvis innstillingen mangler eller er feil, gis noindex som standard. Selv med indexable: true må url og production_url samsvare, bruke HTTPS og ikke være et github.io-testdomene. Prototypenyheten og 404-siden er eksplisitt unntatt indeksering også etter aktivering.

Nettstedet er offentlig tilgjengelig via direkte nettadresse. Noindex er en instruks til søkemotorer som respekterer den, ikke et passord eller en garanti om fjerning fra alle søkemotorer. Allerede indekserte sider må gjennomsøkes på nytt. Ikke sperr all crawling i robots.txt: Google må kunne lese noindex-taggen. På GitHub Pages-prosjektadressen /web/ er robots.txt under prosjektmappen, ikke vertsnavnets rot; HTML-metatagen er derfor den viktige kontrollen. Direkte bilde- og andre filadresser kan ikke sikres med HTML-metadata. Ikke last opp fortrolig informasjon.

Sitemap.xml beholdes for lenkesjekkeren i prototypen, men robots.txt annonserer den ikke før lansering. Ikke send inn prototypens sitemap til Google.

## Før lansering

1. Gjennomgå alt faglig og redaksjonelt innhold, medlemsinformasjon, kontakt, personvern og logo. Fjern prototypenyheten og prototypemerking.
2. Koble nettstedet til godkjent eget domene og HTTPS i GitHub Pages. Sett url til den kanoniske HTTPS-adressen (uten avsluttende skråstrek), baseurl til "" dersom nettstedet ligger i roten, og production_url til nøyaktig samme verdi som url.
3. Behold indexable: false mens domenet testes. Kontroller canonical, interne lenker, sitemap og at noindex er til stede. Test både mobil og desktop med Lighthouse/PageSpeed Insights og universell utforming.
4. Etter godkjent lanseringsbeslutning, endre indexable til true. GitHub Actions bygger og kontrollerer SEO. Bekreft deretter i faktisk publisert HTML at noindex er fjernet fra vanlige sider, men ikke 404/prototypenyheten. Pass på at robots.txt på det nye domenets rot annonserer riktig sitemap.
5. Opprett og verifiser domenet i [Google Search Console](https://search.google.com/search-console/) med DNS-verifisering. Send inn sitemap.xml fra det godkjente domenet. Bruk URL Inspection for forsiden og nøkkelsidene. Kontroller omdirigeringer fra gammel testadresse etter domenebyttet.
6. Følg opp indekseringsrapport, visninger, klikk og søkeord over tid. Ingen garanti for indeksering, plassering eller rike søkeresultater.

## Redaksjonell SEO

- Skriv én tydelig H1, relevante H2-overskrifter og presise, faglig godkjente tekster. Forklar forkortelser og lenk til autoritative kilder.
- Hver side har en title og description. Bruk seo_title og seo_description i front matter hvis søkeresultattittel og beskrivelse skal være annerledes enn den synlige sideteksten. Organisasjonens navn settes automatisk på vanlige sidetitler.
- Bruk seo_image og seo_image_alt sammen dersom en side har en godkjent, beskrivende delingsillustrasjon. Standard er IHE Norges logo. Bildet må være offentlig tilgjengelig og ha nødvendige rettigheter. 
- For arrangementer kan event_date, event_end, event_venue, event_city, event_country (landkode), event_organizer og event_organizer_url brukes når de er bekreftet og samsvarer med den synlige sideteksten. Ikke oppgi IHE Norge som arrangør for andres arrangementer.
- Hjemmesiden genererer Organization og WebSite (IHE Norge), øvrige sider BreadcrumbList, godkjente nyheter BlogPosting og arrangementer med nødvendige metadata Event. JSON-LD er beskrivende, ikke garanti for utvidede Google-resultater.
- Del relevante fagartikler med medlemsvirksomheter og samarbeidende organisasjoner. Tilby faglig nyttig, originalt og oppdatert innhold. Unngå søkeordstopping og uekte lenker.

Prioriter søketemaer som IHE Norge/IHE Norway, IHE-integrasjonsprofiler, XDS.b, XCA, MHD, interoperabilitet i helsetjenesten, IHE Connectathon, EHDS og dokumentdeling. Dette er faglige forslag, ikke målte søkevolumer.

## Automatiske kontroller

Workflowen «SEO-kontroll – IHE Norge» kjører ved push til main, pull requests mot main og manuelt. Den bygger Jekyll og kjører scripts/check_seo.py mot generert HTML; sjekker individuelle og dupliserte sidetitler/metabeskrivelser, H1, alt-attributter, canonical, social-metadata, JSON-LD-syntaks, sitemap og robots-/noindex-policy. Testene trenger ingen Google-nøkler og sender ikke e-post. Kontrollen må suppleres med faglig kvalitetssikring, visuell testing og Googles egne verktøy. Et rødt resultat i denne workflowen blokkerer ikke automatisk GitHub Pages-publisering uten obligatoriske statuskontroller og en tilpasset publiseringsprosess.

Lokalt etter Jekyll-bygg: `python3 scripts/check_seo.py _site`.

## Offisielle ressurser

- [Google SEO starter guide](https://developers.google.com/search/docs/fundamentals/seo-starter-guide)
- [Google: noindex](https://developers.google.com/search/docs/crawling-indexing/block-indexing)
- [Google: flytte nettsted](https://developers.google.com/search/docs/crawling-indexing/site-move-with-url-changes)
- [Google: Organization-data](https://developers.google.com/search/docs/appearance/structured-data/organization)
- [Google: Event-data](https://developers.google.com/search/docs/appearance/structured-data/event)
- [Rich Results Test](https://search.google.com/test/rich-results)
- [PageSpeed Insights](https://pagespeed.web.dev/)

Kontrollen sjekker også interne lenker og at alle genererte innholdssider kan nås fra forsiden. 404-siden er unntatt navigerbarhetskravet.
