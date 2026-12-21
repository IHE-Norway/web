---
seo_title: "IHE MHD – FHIR-basert dokumentdeling"
seo_description: "Lær hvordan Mobile access to Health Documents (MHD) bruker HL7 FHIR for publisering, søk og uthenting av dokumenter."
title: "Mobile access to Health Documents"
short: "MHD"
domain: ITI
technology: FHIR
description: "FHIR-basert dokumentdeling"
source_url: "https://profiles.ihe.net/ITI/MHD/"
relevance: ["NO", "EU"]
---

## Om profilen

MHD bruker HL7 FHIR og REST til å dele, søke etter og hente helsedokumenter. En klient kan søke i dokumentmetadata og hente selve dokumentet når det trengs. Profilen kan brukes som et FHIR-grensesnitt mot eksisterende dokumentinfrastruktur, for eksempel XDS.b og XCA, og er ikke begrenset til mobilapper. REST-API-et for Pasientens journaldokumenter støtter flere MHD-transaksjoner.

## Relevante profiler

- [XDS.b]({{ '/spesifikasjoner/xds/' | relative_url }})
- [XCA]({{ '/spesifikasjoner/xca/' | relative_url }})

## Europeisk relevans

Profilen er omtalt i [EURIDICEs spesifikasjonsoversikt](https://euridice.org/specifications/). Se kilden for konkret rolle og gjeldende status.


Se også [den europeiske implementeringsguiden]({{ '/spesifikasjoner/katalog/#health-data-api' | relative_url }}).

## Kilder

- [IHE International: MHD](https://profiles.ihe.net/ITI/MHD/)
- [NHN: PJD REST-API](https://utviklerportal.nhn.no/informasjonstjenester/kjernejournal/pasientens-journaldokumenter/rest-api/docs/integrationmd)
