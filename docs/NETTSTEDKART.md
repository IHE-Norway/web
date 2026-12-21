# Nettstedkart – IHE Norge

Fire hovedkategorier. Nettadresser er relative til testnettstedet https://ihe-norway.github.io/web/. Tidligere ruter beholdes der det er mulig.

- Forside (`/`)
  - **Om IHE Norge** (`/om-oss/`)
    - Organisering (`/om-oss/organisering/`)
    - Internasjonalt samarbeid (`/om-oss/internasjonalt/`)
    - Medlemskap og deltakelse (`/medlemskap/`)
    - Kontakt (`/kontakt/`)
  - **Profiler og spesifikasjoner** (`/spesifikasjoner/`)
    - Hva er IHE? (`/spesifikasjoner/hva-er-ihe/`)
    - Profilkatalog (`/spesifikasjoner/katalog/`)
    - Norske tilpasninger (`/spesifikasjoner/norske-tilpasninger/`)
    - IHE og EHDS (`/ehds/`)
  - **IHE i praksis** (`/praksis/`)
    - Brukseksempler (`/praksis/brukseksempler/`)
    - Implementeringsveiledning (`/praksis/implementering/`)
    - Testing og Connectathon (`/testing/`)
    - Testverktøy og Gazelle (`/praksis/gazelle/`)
    - Kunnskap og ressurser (`/ressurser/`)
  - **Aktuelt** (`/nyheter/`)
    - Nyheter (`/nyheter/nyheter/`)
    - Kommende arrangementer (`/nyheter/kommende/`)
    - Tidligere arrangementer (`/nyheter/tidligere/`)
      - Pasientens journaldokumenter: `/praksis/pasientens-journaldokumenter/` (under Brukseksempler)

## Profilkatalog – generert fra samlingen
- ATNA (`/spesifikasjoner/atna/`) – NO, EU
- BALP (`/spesifikasjoner/balp/`) – EU
- BPPC (`/spesifikasjoner/bpd/`) – NO
- IDR (`/spesifikasjoner/idr/`) – EU
- IUA (`/spesifikasjoner/iua/`) – NO, EU
- MADO (`/spesifikasjoner/mado/`) – EU
- mCSD (`/spesifikasjoner/mcsd/`) – EU
- MHD (`/spesifikasjoner/mhd/`) – NO, EU
- MHDS (`/spesifikasjoner/mhdx/`) – EU
- MPD (`/spesifikasjoner/mpd/`) – EU
- NPFS (`/spesifikasjoner/npfs/`) – EU
- PDQ (`/spesifikasjoner/pdq/`) – NO
- PDQm (`/spesifikasjoner/pdqm/`) – NO, EU
- PIX (`/spesifikasjoner/pix/`) – NO
- PIXm (`/spesifikasjoner/pixm/`) – NO, EU
- QEDm (`/spesifikasjoner/qedm/`) – EU
- XCA (`/spesifikasjoner/xca/`) – NO, EU
- XCPD (`/spesifikasjoner/xcpd/`) – NO, EU
- XD-LAB (`/spesifikasjoner/xd-lab/`) – NO, EU
- XDR (`/spesifikasjoner/xdr/`) – NO
- XDS-I.b (`/spesifikasjoner/xds-i/`) – NO, EU
- XDS.b (`/spesifikasjoner/xds/`) – NO, EU
- XUA (`/spesifikasjoner/xua/`) – NO

## Nyheter, arrangementer og sidefot
- Nyhetsartikler fra `_posts/` med datobasert URL.
- Arrangementer fra `_events/` med dato og automatisk fordeling på kommende/tidligere ved bygg.
- Kontakt, personvern, tilgjengelighet; teknisk 404-side.
- Maskinlesbart nettstedkart genereres automatisk som `sitemap.xml`.

## Navigasjon
Meny og landingskort er generert fra `_data/navigation.yml`. Hver kategori har en klikkbar landingsside og en separat undermenyknapp. Lokal navigasjon og brødsmuler støtter orientering.
