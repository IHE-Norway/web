# Digital designmanual – IHE Norge

Status: forslag, 17.12.2026. Grunnlag: IHE Regional LOGO guide s. 2–4 og de to originale AI-filene fra prosjektet. Logoene er eksportert til transparent PNG, med uendrede proporsjoner. Originalfilene beholdes utenfor det offentlige repositoriet.

## Farger

| Bruk | Verdi |
|---|---|
| Primær | #330066 |
| Aksent og fokus | #6600CC |
| Oransje (grafiske detaljer) | #FF6600 |
| Lys bakgrunn | #F4F0F9 |
| Hvit | #FFFFFF |
| Brødtekst | #24212B |
| Sekundærtekst | #5F5969 |

Logoens eksisterende farger beholdes. Manualen angir både RGB og HEX for lilla, men de er ikke helt samstemmende for primærfargen. Nettpaletten bruker HEX-verdiene i guiden; oransje er forslag til digital aksent. Bekreft med profilansvarlig før lansering. Oransje brukes ikke som vanlig tekst på hvit bakgrunn.

## Logo
- Norsk logo på bokmålssidene; engelsk variant tilgjengelig ved eventuell oversettelse.
- Ingen forvrengning, omfarging, endring av teksten eller rearrangering.
- Fri plass rundt logoen minst 1/2 X iht. originalguide. Kontroller ved endelig implementering.
- Minste trykkbredde 2,5 cm; nettstedet bruker ca. 210–270 CSS-piksler, responsivt.
- Hvit bakgrunn, tydelig tekstalternativ. Ingen ekstern logo uten tillatelse.

## Typografi og layout
Helvetica Neue, Arial, sans-serif. Brødtekst 17 px og linjehøyde 1,65. H1 38–64 px, H2 23–32 px. Lesbar artikkelbredde maksimalt 850 px, hovedcontainer maks. 1160 px. Bruk overskrifter semantisk, en H1 per side. Kort, gjenbrukbare artikkelmaler og primærknapper. Lenker skal kunne identifiseres uten farge alene.

## Komponenter
Toppfelt med logo, global meny, brødsmuler, hero, kort, informasjonsboks, primær/sekundær lenkeknapp, profiloversikt, sidefot. Mobilmeny med aria-expanded og tastaturstøtte; uten JavaScript vises alle menylenker.

## Tilgjengelighet
WCAG 2.1 AA som mål. Verifiser kontrast, alternativ tekst, tastaturfokus, zoom, mobilvisning og skjermleser før produksjon. Ikke bruk bilder av tekst utover selve logoen. Ingen automatisk avspilling eller avhengighet av musepeker.

## Redaksjonell stil
Bruk norsk bokmål, presise faguttrykk og forklar forkortelser ved første bruk. Lenke til autoritative kilder i stedet for å kopiere profiler. Merk illustrasjoner og status; unngå påstander om konkrete installasjoner, medlemsvilkår eller regelverkskrav uten verifisering.

## Navigasjon og komponenter (21.12.2026)
Fire hovedkategorier, generert fra _data/navigation.yml. Kategoritekst og tydelig chevron står samlet på én visuell menyflate uten ramme rundt pilen. Teksten går til landingssiden; chevronen åpner undermenyen med et separat treffområde på minst 44 × 48 px. Aktiv og åpen kategori markeres med lilla understrek og lys bakgrunn ved interaksjon. Megamenyen har en kategoriintroduksjon og to kolonner med lenker på desktop; mobil har trekkspill. Forsiden har en lys hero med klinisk illustrasjonsfoto, kompakt samhandlingsdiagram og fire inngangskort; undersider har lokal navigasjon og brødsmuler. NO (varm) og EU (blå) er tekstmerker med uavhengig betydning, ikke statusmerker.

## Forvaltningsansvar for europeiske guider

Bruk originale organisasjonslogoer med uendret sideforhold og alternativ tekst. «Forvaltes av» står over logoene; logoene erstatter ikke NO/EU-relevansmerking av IHE-profiler. Europeiske guider skal være tydelig adskilt fra internasjonale IHE-profiler, på samme katalogside.

## Forside og illustrasjonsfoto

Forsiden bruker en lys, todelt komposisjon, med hovedbudskap og handlingslenker til venstre. Ett KI-generert illustrasjonsfoto vises til høyre med diskret synlig merking. Fotoet viser fiktive helsepersonell, ikke en dokumentert norsk virksomhet. Bildet er generert med ChatGPT, 21.12.2026, lagret lokalt i WebP-format og skal ikke fremstilles som et virkelig pasient- eller personalsituasjonsfoto. Bruksgrunnlag: [OpenAIs europeiske bruksvilkår](https://openai.com/policies/eu-terms-of-use/) og [retningslinjer for kreditering](https://openai.com/brand/). Kontroller lisens og nødvendige tillatelser ved utskifting med eksterne fotografier.

«Fra standard til samhandling» plasseres under bildet, som en horisontal HTML/CSS-figur. På smal skjerm går flyten vertikalt. Tekst, navigasjon og diagram skal ikke være innbakt i bildefilen. Oransje brukes som aksent, med mørk tekst på oransje primærknapp. Følg samme hierarki ved senere designendringer. Ingen ekstra JavaScript eller eksterne bildeavhengigheter.

## Virksomheter representert i styret

Logobruk avklart med prosjektansvarlig 22.12.2026. Bruk originale fargelogoer i en nøytral, hvit rute med luft rundt og uendret sideforhold. Alternativ tekst angir virksomhetens fulle navn. Logoene er lagret under `assets/img/board/` og viser styrerepresentasjon, ikke et selvstendig godkjennings- eller sertifiseringsmerke.

Originalkilder for logofiler:
- [Helse Nord RHF](https://www.helse-nord.no/om-oss/logo-og-profil) – bokmål, RGB, PNG.
- [Helse Midt-Norge RHF](https://www.helse-midt.no/om-oss/profil) – RGB, PNG.
- [Helse Vest RHF](https://www.helse-vest.no/om-oss/logo-og-profilprogram/) – RGB, PNG.
- [Helse Sør-Øst RHF](https://www.helse-sorost.no/om-oss/media/logo-og-profilprogram) – RGB, PNG.
- [Norsk helsenett SF](https://www.nhn.no/om-oss/presse) – RGB, mørkegrønn, SVG fra offisiell logopakke.
- [Helsedirektoratet](https://www.helsedirektoratet.no/om-oss/visuell-profil) – norsk fargelogo, SVG fra offisiell logopakke.

## Internasjonalt samarbeid

Tre organisasjonskort velger innhold for IHE International, IHE Europe eller IHE Norge. Originale logoer som allerede finnes i repositoriet gjenbrukes på hvit bakgrunn. Radioknapper med tilknyttede etiketter og synlig tastaturfokus styrer panelene med CSS; faglige oversikter bruker `details`/`summary`. Ingen ekstra JavaScript eller eksterne biblioteker. På små skjermer vises kortene vertikalt.

Internasjonale domener, komiteer og arbeidsgrupper ligger under IHE International; europeiske Task Forces og PRISM EHDS under IHE Europe, med EURIDICE som felles IHE Europe/HL7 Europe-initiativ forankret i PRISM. Bruk direkte lenker til offisielle komitésider for oppdatert informasjon om deltakere, møter, status og arbeidsplaner. Ved endringer i organisasjonenes struktur kan navn og navigasjonslenker revideres; lenkesjekkeren fanger opp brutte lenker, ikke faglige endringer.
