# Primjer: komentari sa worker-ima i rokovima (Camunda 8.10.12)

Početni projekat za peti čas. Nastavlja proces komentara sa četvrtog časa:

- `bpmn-class5/02-komentari.bpmn` — skript zadatak (`priority`), provjera
  riječi (`word-check`), objava komentara (`publish-comment`) i BPMN greška
  `AUTHOR_BLOCKED`.
- `bpmn-class5/03-komentari-rok.bpmn` — dodaje podsjetnik (`P1D`) i rok
  (`P2D`) na pregledu komentara.
- `primjer/worker/` — Spring Boot 4.1.3 + `camunda-spring-boot-starter`
  `8.10.12` (povezivanje preko REST-a na `http://localhost:8080`).

## Šta treba

- Camunda 8 Run **8.10.12** i Camunda Modeler
- Java 21 (`mvnw` sam preuzima Maven)
- Grupe `kupci`, `zaposleni` i `administratori` sa bar po jednim korisnikom

## Pokretanje

1. Iz Modeler-a deploy-ujte forme iz `forme/` (`submit-comment.form`,
   `review-comment.form`, `final-decision.form`) i model
   `../bpmn-class5/02-komentari.bpmn` (kasnije `03-komentari-rok.bpmn`).
2. Pokrenite worker **iz foldera `worker`** (bitno zbog `banned-words.txt`):

   ```sh
   cd worker
   ./mvnw spring-boot:run
   ```

   Windows: `mvnw.cmd spring-boot:run`.
3. Pokrenite instancu iz Modeler-a ili Tasklist-a i pratite je u Operate-u:
   <http://localhost:8080/operate>.

Podešavanja veze (`demo`/`demo`, `http://localhost:8080`) su u
`worker/src/main/resources/application.yaml`.

> Napomena za C#: postoji `Camunda.Orchestration.Sdk`, ali ga na času ne radimo.

## Šta probati

- **Output mapiranje:** komentar sa riječju iz `worker/banned-words.txt`
  (npr. `spam`) biva automatski odbijen. U Operate-u provjerite da postoji
  `hasBannedWords = true`, dok `found` nije sačuvana jer nije u *Outputs*.
- **BPMN greška:** unesite autora `Petar Petrovic` (ili `Петар Петровић`) i
  prihvatite komentar → na objavi puca `AUTHOR_BLOCKED` i ide na kraj
  „Одбијен: блокиран аутор”.
- **Incident i Retry:** preimenujte `worker/banned-words.txt`, pokrenite
  novu instancu → poslije 3 pokušaja nastaje incident u Operate-u (sa punom
  putanjom fajla). Vratite fajl i kliknite *Retry*.
- **Rokovi (`03-komentari-rok.bpmn`):** bez restartovanja worker-a, u Modeler-u
  promijenite `P1D` → `PT1M` i `P2D` → `PT2M`, deploy-ujte i ne pregledajte
  komentar. Poslije 1 min stiže podsjetnik u log, poslije 2 min zadatak prelazi
  administratoru.

## Gdje je šta u Camunda Modeler-u (brzi putokaz)

| Šta podešavate | Gdje u Modeler-u (Properties panel desno) |
| --- | --- |
| Tip i broj pokušaja worker-a | *Task definition* → *Type* (`word-check`), *Retries* (`3`) |
| Ulazne i izlazne promjenljive | *Inputs* / *Outputs* → `+` → *Local variable name* + *Variable assignment value* (`=comment`) |
| FEEL skript zadatak | Klik na task → ikonica ključa (*Change element*) → *Script Task* → *Implementation*: `FEEL expression` → *FEEL expression* + *Result variable* |
| BPMN greška na granici | Dodaj *Intermediate/Boundary Event* na ivicu taska → ikonica ključa → *Error Boundary Event* → *Error* → *Global error reference*: `<Create new>` → *Code* (`LINK`) |
| Neprekidni tajmer (isprekidana ivica) | Dodaj boundary event na ivicu taska → ikonica ključa → *Timer Boundary Event (non-interrupting)* → *Timer* → *Type*: `Duration`, *Value*: `PT12H` |
| Prekidni tajmer (puna ivica) | Isto, ali *Timer Boundary Event* (bez „non-interrupting”) → *Type*: `Duration`, *Value*: `P1D` |
| Default flow na XOR-u (`/` kosa crta) | Klik na izlaznu strelicu iz XOR-a → ikonica ključa → *Default Flow* (hvata „inače” granu bez incidenta) |
| Zadatak na času (`TODO`) | Otvoriti `worker/src/main/java/upp/comments/PublishWorker.java`, dopuniti `TODO` za `LINK`, pa restartovati worker |
