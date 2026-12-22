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
      - Pasientens journaldokumenter (`/praksis/pasientens-journaldokumenter/`)
    - Implementeringsveiledning (`/praksis/implementering/`)
    - Testing og Connectathon (`/testing/`)
    - Testverktøy og Gazelle (`/praksis/gazelle/`)
    - Kunnskap og ressurser (`/ressurser/`)
  - **Aktuelt** (`/nyheter/`)
    - Nyheter (`/nyheter/nyheter/`)
    - Kommende arrangementer (`/nyheter/kommende/`)
    - Tidligere arrangementer (`/nyheter/tidligere/`)

## Profilkatalog – generert fra samlingen
- ATNA (`/spesifikasjoner/atna/`) – NO, EU
- BALP (`/spesifikasjoner/balp/`) – NO, EU
- BPPC (`/spesifikasjoner/bpd/`) – NO
- IDR (`/spesifikasjoner/idr/`) – EU
- IUA (`/spesifikasjoner/iua/`) – NO, EU
- MADO (`/spesifikasjoner/mado/`) – EU
- mCSD (`/spesifikasjoner/mcsd/`) – EU
- MHD (`/spesifikasjoner/mhd/`) – NO, EU
- MHDS (`/spesifikasjoner/mhdx/`) – NO, EU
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

## Europeiske implementeringsguider – egen seksjon på profilkatalogen
- EU Patient Summary (`/spesifikasjoner/katalog/#patient-summary`) – HL7 Europe
- EU Medication Prescription and Dispense (`/spesifikasjoner/katalog/#medication`) – HL7 Europe
- EU Laboratory Report (`/spesifikasjoner/katalog/#laboratory`) – HL7 Europe
- EU Imaging Report (`/spesifikasjoner/katalog/#imaging-report`) – HL7 Europe og IHE Europe
- Manifest-based Access to DICOM Objects (MADO) – europeiske tillegg (`/spesifikasjoner/katalog/#imaging-manifest`) – IHE International
- EU Hospital Discharge Report (`/spesifikasjoner/katalog/#hospital-discharge`) – HL7 Europe
- EU Health Data API (`/spesifikasjoner/katalog/#health-data-api`) – HL7 Europe og IHE Europe

## Nyheter, arrangementer og sidefot
- Nyhetsartikler fra `_posts/` med datobasert URL. Gjeldende: `/nyheter/2026/12/17/nettsted-prototype/` (prototypenyhet, fjernes før lansering).
- Arrangementer fra `_events/` og daglig importerte metadata i `_data/external_events.json`, med automatisk fordeling på kommende/tidligere ved bygg. Gjeldende: `/nyheter/arrangementer/connectathon-2027/`.
- Sidefot: `/kontakt/`, `/personvern/`, `/tilgjengelighet/`. Teknisk side: `/404.html`.
- Maskinlesbart nettstedkart genereres automatisk som `sitemap.xml`.

## Navigasjon
Meny og landingskort er generert fra `_data/navigation.yml`. Hver kategori har en klikkbar landingsside og en separat undermenyknapp. Lokal navigasjon og brødsmuler støtter orientering.
