# Nettstedkart – IHE Norge

**Status:** Struktur per 18. desember 2026. Kartet beskriver det eksisterende testnettstedet, ikke et forslag til ny informasjonsarkitektur.

**Omfang:** 18 innholdssider, inkludert forsiden, og én teknisk 404-side. Sidene er merket noindex mens nettstedet er en prototype.

- Nettsted: https://ihe-norway.github.io/web/
- Navigasjon: [`_data/navigation.yml`](../_data/navigation.yml)
- Ruter og samlinger: [`_config.yml`](../_config.yml)
- Maskinlesbart nettstedkart: [sitemap.xml](https://ihe-norway.github.io/web/sitemap.xml)

## Visuelt nettstedkart

```mermaid
flowchart LR
    H["Forside"]
    H --> A["Om oss"]
    H --> B["Spesifikasjoner"]
    B --> B1["MHD"]
    B --> B2["XCA"]
    B --> B3["XDS.b"]
    H --> C["Testing"]
    H --> D["IHE i praksis"]
    D --> D1["Pasientens journaldokumenter"]
    H --> E["IHE og EHDS"]
    H --> F["Medlemskap"]
    H --> G["Kunnskap og ressurser"]
    H --> N["Nyheter og arrangementer"]
    N --> N1["Forslag til nytt nettsted"]
    N --> N2["IHE-Europe Connectathon 2027"]
    H -.-> S["Sidefot (lenker)"]
    S --> S1["Kontakt"]
    S --> S2["Personvern"]
    S --> S3["Tilgjengelighet"]
    H -.-> T["404 – Siden ble ikke funnet"]
    classDef main fill:#f4f0f9,stroke:#330066,color:#330066;
    classDef child fill:#fff,stroke:#6600cc,color:#330066;
    classDef util fill:#f5f5f5,stroke:#777,color:#333;
    class H,A,B,C,D,E,F,G,N main;
    class B1,B2,B3,D1,N1,N2 child;
    class S,S1,S2,S3,T util;
```

Heltrukne linjer viser den redaksjonelle hovedstrukturen. Stiplede linjer viser sidefot og tekniske sider. Sidefot er en navigasjonsgruppe, ikke en egen side. Det finnes flere krysslenker enn de som vises i kartet.

## Komplett oversikt over sider

Nettadresser er relative til nettstedets baseadresse (`/web` på testdomenet). Tabellen kan brukes som grunnlag for diskusjon om å beholde, flytte, slå sammen eller etablere nye sider.

| Nivå | Side / menypunkt | Rute | Innhold og funksjon |
|---|---|---|---|
| 0 | Forside | [`/`](https://ihe-norway.github.io/web/) | Introduksjon, innganger til profiler, testing og praksis, EHDS, medlemskap, nyheter og kommende arrangementer |
| 1 | Om oss | [`/om-oss/`](https://ihe-norway.github.io/web/om-oss/) | Formål, arbeidsområder og organisering |
| 1 | Spesifikasjoner | [`/spesifikasjoner/`](https://ihe-norway.github.io/web/spesifikasjoner/) | Søkbar profilkatalog, teknologifilter og norske tilpasninger |
| 2 | MHD – Mobile access to Health Documents | [`/spesifikasjoner/mhd/`](https://ihe-norway.github.io/web/spesifikasjoner/mhd/) | FHIR-basert dokumentdeling, bruksområde, relaterte profiler, offisiell spesifikasjon |
| 2 | XCA – Cross-Community Access | [`/spesifikasjoner/xca/`](https://ihe-norway.github.io/web/spesifikasjoner/xca/) | Dokumentdeling mellom samhandlingsdomener, bruksområde og relaterte profiler |
| 2 | XDS.b – Cross-Enterprise Document Sharing | [`/spesifikasjoner/xds/`](https://ihe-norway.github.io/web/spesifikasjoner/xds/) | Dokumentdeling innenfor samhandlingsdomene, bruksområde og relaterte profiler |
| 1 | Testing | [`/testing/`](https://ihe-norway.github.io/web/testing/) | Connectathon, forberedelse og testressurser |
| 1 | IHE i praksis | [`/praksis/`](https://ihe-norway.github.io/web/praksis/) | Oversikt over brukseksempler |
| 2 | Pasientens journaldokumenter | [`/praksis/pasientens-journaldokumenter/`](https://ihe-norway.github.io/web/praksis/pasientens-journaldokumenter/) | Illustrativt samhandlingsbehov, relevante profiler og videre lesning |
| 1 | IHE og EHDS | [`/ehds/`](https://ihe-norway.github.io/web/ehds/) | Europeisk samarbeid, relevante tema og kilder |
| 1 | Medlemskap | [`/medlemskap/`](https://ihe-norway.github.io/web/medlemskap/) | Hvorfor delta, hvem som kan delta og veien videre |
| 1 | Kunnskap og ressurser | [`/ressurser/`](https://ihe-norway.github.io/web/ressurser/) | Hva IHE er, ordliste og eksterne ressurser |
| 1 | Nyheter og arrangementer | [`/nyheter/`](https://ihe-norway.github.io/web/nyheter/) | To innholdslister: nyheter og arrangementer |
| 2 | Forslag til nytt nettsted | [`/nyheter/2026/12/17/nettsted-prototype/`](https://ihe-norway.github.io/web/nyheter/2026/12/17/nettsted-prototype/) | Prototypenyhet som skal fjernes før lansering |
| 2 | IHE-Europe Connectathon 2027 | [`/nyheter/arrangementer/connectathon-2027/`](https://ihe-norway.github.io/web/nyheter/arrangementer/connectathon-2027/) | Dato, sted, målgruppe, Connectathon Week, påmelding |
| Sidefot | Kontakt | [`/kontakt/`](https://ihe-norway.github.io/web/kontakt/) | Kontaktinformasjon (foreløpig utkast) |
| Sidefot | Personvern | [`/personvern/`](https://ihe-norway.github.io/web/personvern/) | Personvern og behandling av opplysninger (utkast) |
| Sidefot | Tilgjengelighet | [`/tilgjengelighet/`](https://ihe-norway.github.io/web/tilgjengelighet/) | Mål og status for universell utforming (utkast) |
| Teknisk | Siden ble ikke funnet | [`/404.html`](https://ihe-norway.github.io/web/404.html) | Feilside med lenke tilbake til forsiden |

## Navigasjon og automatisk innhold

- Hovedmenyen har åtte menypunkter i rekkefølgen som er vist ovenfor. Logoen fører til forsiden.
- Sidefoten lenker til Kontakt, Personvern og Tilgjengelighet; toppfelt og sidefot inneholder også eksterne internasjonale IHE-lenker.
- Forsidens hurtiginnganger leder til Spesifikasjoner, Testing, IHE i praksis, IHE og EHDS samt Medlemskap. Den viser automatisk inntil to kommende/pågående arrangementer ved siste bygg og tre nyheter.
- Profilkatalogen genereres fra [`_profiles/`](../_profiles). Nyhetslisten fra [`_posts/`](../_posts), og arrangementslisten fra [`_events/`](../_events). Nye elementer får automatisk egne sider og dukker opp i de relevante listene.
- Datoledd i nyhetsruter og `/arrangementer/` er deler av nettadressen; de er ikke egne landingssider i dagens løsning. Overskrifter som «Organisering», «Ordliste», «Nyheter» og «Arrangementer» er seksjoner på eksisterende sider, ikke undersider.

## Spørsmål til neste strukturgjennomgang

1. Er åtte hovedmenypunkter riktig, eller bør noen samles under bredere temaer?
2. Bør Kontakt være synlig i hovedmenyen, eller holde til i sidefoten?
3. Hvilket skille ønsker vi mellom Spesifikasjoner, IHE i praksis og Kunnskap og ressurser?
4. Bør Testing og arrangementer være separate innganger, slik de er nå, eller knyttes tettere sammen?
5. Hvilke sider mangler for organisering, medlemskap, norske tilpasninger og arbeidsområder?

Dette er diskusjonspunkter, ikke vedtatte strukturendringer. Oppdater dette kartet når strukturen endres.

## Tekniske ressurser (ikke innholdssider)

- `/sitemap.xml` – maskinlesbart nettstedkart for søkemotorer og lenkesjekker.
- `/robots.txt` – regler for søkemotorenes gjennomsøking.
- `assets/` – stilark, JavaScript og logoer.
- `docs/`, `scripts/` og workflows – repository-dokumentasjon og drift; ikke del av nettstedets innholdsstruktur.
