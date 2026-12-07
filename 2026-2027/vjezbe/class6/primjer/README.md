# Primjer: Call Activity i Multi-Instance (Camunda 8.10.12)

Početni projekat za šesti čas:

- `bpmn-class6/05-objava-komentara.bpmn` — izdvojeni proces objave
  (`publish-comment`, sa uklanjanjem linka, podsjetnikom i rokom).
- `bpmn-class6/04-komentari-poziv.bpmn` — glavni proces (`comment-review`)
  koji poziva `publish-comment` preko Call Activity-ja.
- `bpmn-class6/06-povlacenje.bpmn` — samo primjer: poruke `comment-withdrawn`
  (prekida proces) i `comment-amended` (ne prekida proces) u dva event
  subprocess-a. Worker: `WithdrawalWorker.java`.
- `primjer/worker/` — Spring Boot 4.1.3 + `camunda-spring-boot-starter`
  `8.10.12` (REST na `http://localhost:8080`).

## Pokretanje

1. Iz Modeler-a deploy-ujte **ovim redom**:
   - 4 forme iz `forme/` (`submit-comment.form`, `review-comment.form`,
     `final-decision.form`, `remove-link.form`)
   - `../bpmn-class6/05-objava-komentara.bpmn`
   - `../bpmn-class6/04-komentari-poziv.bpmn`
2. Pokrenite worker iz foldera `worker`:

   ```sh
   cd worker
   ./mvnw spring-boot:run
   ```

   Windows: `mvnw.cmd spring-boot:run`.
3. Pokrenite instancu iz Modeler-a ili Tasklist-a i pratite oba procesa u
   Operate-u: <http://localhost:8080/operate>.

## Zadatak na času

1. U `04-komentari-poziv.bpmn` dodajte Parallel Multi-Instance servisni
   zadatak „Обавјештење пратиоцу” (`send-notification`) na grani
   `Објављен? → да`.
2. U `worker/src/main/java/upp/comments/NotificationWorker.java` dovršite
   `TODO` (dodajte `@JobWorker(type = "send-notification")`) i restartujte
   worker.
3. Probajte normalan prolaz (3 reda `Notifying ...` u logu), a zatim
   napravite prazan fajl `worker/smtp-failure.txt` i pokrenite nov komentar:
   u Operate-u Ana i Jovana su zelene, samo Marko ima incident. Obrišite
   `worker/smtp-failure.txt` i kliknite *Retry* — šalje se samo Marku.

## Gdje je šta u Camunda Modeler-u (brzi putokaz)

| Šta podešavate | Gdje u Modeler-u (Properties panel desno) |
| --- | --- |
| Call Activity | Klik na task → ikonica ključa (*Change element*) → *Call Activity* → *Called element* → *Process ID* (`publish-comment`) → isključiti *Propagate all child variables* |
| Ulazi / izlazi poziva | *Inputs* / *Outputs* na Call Activity-ju (`comment` = `=comment`, `url` = `=url`, `followers` = `=followers`) |
| Parallel Multi-Instance | Klik na task → ikonica ključa → *Parallel Multi-Instance* (**\|\|\|**) → *Multi-instance* → *Input collection*: `=followers`, *Input element*: `follower` |
| Sequential Multi-Instance | Isto, ali *Sequential Multi-Instance* (**≡**) |
