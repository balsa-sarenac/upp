# Plan za generaciju 2027-2028 (nacrt)

Ovaj plan ugrađuje sve lekcije iz generacije 2026-2027:

1. **Nijedna kontrolna tačka isti dan kad se uči novo gradivo** — između
   učenja i provjere uvijek stoji bar jedna sedmica za vježbu kod kuće.
2. **Tri čiste, međusobno dopunjujuće kontrolne tačke (50 poena)** umjesto
   četiri nagurane: konceptualni BPMN → izvršna Camunda → AI + DMN.
3. **Jedinstven domen od 4. do 7. časa (`comment-review`)** sa engleskim
   tehničkim identifikatorima od prvog dana (`customers`, `employees`,
   `admins`, `firstName`, `lastName`, `comment`...), bez `.odp` fajla i bez
   preimenovanja između časova.
4. **Jedan starter projekat** (Spring Boot + Camunda starter + `mvnw`) koji
   se pokrene jednom, a zatim dopunjava kroz `TODO` vježbe iz časa u čas.
5. **Ugrađeni `mock` režim + lokalni proxy (`tools/llm-proxy.py`)** za 7. čas
   i KT3, da laboratorijska mreža nikad ne blokira nastavu.

## Raspored po sedmicama (9 sedmica, 50 poena)

| Sedmica | Tema i rad na času | Kontrolna tačka |
| --- | --- | --- |
| 1 | BPMN osnove: kod ili model, pool/lane/poruke, **XOR i AND**. Zadatak A. | |
| 2 | Događaji, tajmeri, potproces i greška, **petlja i Call Activity**. Zadatak B. | |
| 3 | Poruke između učesnika, Event-Based Gateway, Multi-Instance + **vježba za KT1** (uključujući nalaženje grešaka u AI nacrtu modela i praznina u opisu klijenta). | |
| 4 | **KT1 (45 min)** + **Camunda uvod (45 min):** Modeler, Tasklist, Operate, grupe (`customers`, `employees`, `admins`), forme i prvi deploy (`comment-review` osnova). | **KT1: BPMN modelovanje i analiza (18 poena)** |
| 5 | **Camunda 1 — Automatizacija, greške i rokovi:** FEEL skript zadatak, Java worker (REST, starter sa `TODO`), I/O mapiranje, XOR (*Default flow*) vs. BPMN greška vs. incident/*Retry*, prekidni i neprekidni tajmeri, *kad Camunda a kad kod*. | |
| 6 | **Camunda 2 — Modularnost i fan-out:** Call Activity (vs. Embedded Subprocess), Multi-Instance (`smtp-failure.txt` oporavak po stavci + napomena za `AND` i ljudske zadatke), demo poruka i Event Subprocess-a. | |
| 7 | **Camunda 3 — DMN i AI integracija:** *Business Rule Task* (gotova DMN tabela u starteru), poziv LLM-a iz worker-a, stroga JSON validacija, `AI_INVALID_OUTPUT` fallback na čovjeka, *FEEL vs. DMN vs. LLM*, *prompt injection*. | |
| 8 | Cijeli čas kontrolna tačka (starter projekat na novom domenu). | **KT2: Izvršni proces u Camundi (18 poena)** |
| 9 | Cijeli čas kontrolna tačka (starter projekat sa `mock` + proxy/LLM). | **KT3: AI + DMN integracija (14 poena)** |

*(Napomena: po želji, 4–6 poena može se odvojiti na kratku obaveznu predaju
završenog zadatka sa 5. ili 6. časa, da svima okruženje provjereno radi prije
KT2.)*

## Okvirni kriterijumi ocjenjivanja (50 poena)

### KT1 — BPMN modelovanje i analiza (18 poena, 45 min na 4. času)
- **10 poena:** Crtanje modela po opisu (učesnici/poruke, grananja, greške/rokovi, petlja/multi-instance).
- **4 poena:** Čitanje i tumačenje datog modela kroz konkretne scenarije.
- **4 poena:** Pregled AI nacrta / nepotpunog opisa klijenta — pronađene greške u modelu i formulisana pitanja klijentu *(zamjenjuje raniju posebnu KT2 iz 2026-2027)*.

### KT2 — Izvršni proces u Camundi (18 poena, 90 min na 8. času)
- **4 poena:** Forme, korisnički zadaci, grupe i ispravna FEEL grananja (sa *Default flow*).
- **5 poena:** Servisni zadatak, Java worker i I/O mapiranje promjenljivih.
- **5 poena:** BPMN greška sa boundary error-om + prekidni/neprekidni tajmer.
- **4 poena:** Call Activity ili Multi-Instance + end-to-end prolaz i oporavak od incidenta u Operate-u.

### KT3 — AI + DMN integracija (14 poena, 90 min na 9. času)
- **4 poena:** Worker poziva LLM i parsira strukturiran JSON u Java tip.
- **3 poena:** Validacija domena/opsega + `AI_INVALID_OUTPUT` fallback na ljudski pregled.
- **4 poena:** DMN tabela (*Business Rule Task*) + *Default flow* na čovjeka + prikaz AI polja na formi.
- **3 poena:** End-to-end prolaz sva 4 scenarija (auto-odluka, ljudski pregled, loš JSON, tehnički pad + *Retry*).

## Tehnički dug za srediti prije početka 2027-2028

1. **Prepisati 4. čas u Markdown (`class4.md` + `napomene-class4.md`)** umjesto `vezbe4.odp`: ćirilica ijekavica, Camunda 8.10+ slike, engleski ID-jevi grupa (`customers`, `employees`, `admins`) i promjenljivih (`firstName`, `lastName`, `comment`) od prvog dana.
2. **Prebaciti `class5`, `class6` i `class7` iz `2026-2027/`** u `2027-2028/vjezbe/` (uz prebacivanje `candidateGroups` sa `kupci`/`zaposleni`/`administratori` na `customers`/`employees`/`admins` čim se 4. čas ujednači).
3. **Parametrizovati `tools/bpmn/class5.py`, `class6.py`, `class7.py`** da prihvataju `--year 2027-2028` umjesto fiksne putanje `2026-2027`.
4. **Dopuniti `napomene-class1.md` i `napomene-class2.md`** (ishodi, plan za 90 min, samoprovjera) i ocijeniti svih 7 časova po 8 tačaka iz [pravila.md](pravila.md).
5. **Pripremiti nove domene za KT2 i KT3** (npr. prijava kvara / zahtjev za refundaciju / tiket podrške) kao gotove starter projekte sa `TODO` mjestima.
