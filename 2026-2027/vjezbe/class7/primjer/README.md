# Primjer: AI klasifikacija, validacija i DMN (Camunda 8.10.12)

Početni projekat za sedmi čas (i priprema za KT4):

- `bpmn-class7/05-objava-komentara.bpmn` — izdvojeni proces objave
  (`publish-comment`).
- `bpmn-class7/01-komentari-ai.bpmn` — početni glavni proces sa AI worker-om
  (`ai-classify`) i fallback granom `AI_INVALID_OUTPUT` ka ljudskom pregledu.
- `dmn/moderation-policy.dmn` — gotova DMN tabela (`moderation-policy`) sa 4
  pravila (`auto_approve`, `auto_reject`, `human_review`).
- `primjer/worker/` — Spring Boot 4.1.3 + `camunda-spring-boot-starter`
  `8.10.12` (REST na `http://localhost:8080`, Java 21 `HttpClient` za LLM).

## Pokretanje (Plan C — offline `mock` režim je podrazumijevan)

1. Iz Modeler-a deploy-ujte **ovim redom**:
   - 4 forme iz `forme/`
   - `../bpmn-class7/05-objava-komentara.bpmn`
   - `../bpmn-class7/01-komentari-ai.bpmn`
   - (za zadatak) `dmn/moderation-policy.dmn`
2. Pokrenite worker iz foldera `worker`:

   ```sh
   cd worker
   ./mvnw spring-boot:run
   ```

   Windows: `mvnw.cmd spring-boot:run`.
3. Pokrenite instancu iz Modeler-a ili Tasklist-a i pratite je u Operate-u:
   <http://localhost:8080/operate>.

## Prebacivanje na pravi LLM (`http` režim)

U `worker/src/main/resources/application.yaml` promijenite samo `llm.mode`
i `llm.base-url` (kod se ne mijenja):

- **Preko nastavničkog proxy-ja u laboratoriji (Plan A):**
  ```yaml
  llm:
    mode: http
    base-url: http://<IP-nastavnika>:8090/v1
    api-key: demo
    model: gpt-4o-mini
  ```
- **Preko lokalne Ollama instance:**
  ```yaml
  llm:
    mode: http
    base-url: http://localhost:11434/v1
    api-key: ollama
    model: qwen2.5:3b
  ```
- **Direktno ka OpenAI-kompatibilnom API-ju (Plan B):** postavite `llm.mode: http`,
  odgovarajući `base-url` / `model` i pokrenite sa env varijablom
  `LLM_API_KEY=sk-... ./mvnw spring-boot:run`.

## Simulacija grešaka i test slučajevi (`mock` režim)

- Čist komentar (npr. `Odličan članak!`) → `severity="none"`, `confidence=0.92` (`auto_approve`).
- Komentar sa `scam` / `idiot` / `mrznja` → `severity="high"`, `confidence=0.95` (`auto_reject`).
- Komentar sa `sarkazam` / `genije` / `mozda` → `severity="low"`, `confidence=0.65` (`human_review`).
- Komentar sa `bad-confidence` → vraća `confidence=1.5` (testira vašu `TODO` validaciju → `AI_INVALID_OUTPUT`).
- Napravite prazan fajl `worker/ai-bad-json.txt` → model vraća običan tekst umjesto JSON-a (`AI_INVALID_OUTPUT` → ljudski pregled).
- Napravite prazan fajl `worker/ai-down.txt` → simulira pad API-ja (retries → incident u Operate-u; obrišite fajl i kliknite *Retry*).

## Gdje je šta u Camunda Modeler-u (DMN i Business Rule Task)

| Šta podešavate | Gdje u Modeler-u |
| --- | --- |
| Otvaranje i deploy DMN tabele | *File → Open File* → `dmn/moderation-policy.dmn` → klik na ikonicu rakete (Deploy) |
| Pregled / izmjena pravila u DMN-u | Klik na ikonicu tabele u gornjem lijevom uglu kutije „Политика модерисања” |
| Business Rule Task u BPMN-u | Dodaj task → ikonica ključa (*Change element*) → *Business Rule Task* → *Implementation*: `DMN decision` |
| Povezivanje DMN tabele | *Called decision* → *Decision ID*: `moderation-policy`, *Result variable*: `action` |
| Default flow na XOR-u (`/` kosa crta) | Klik na strelicu ka „Преглед коментара” → ikonica ključa → *Default Flow* |
| Zadatak (`TODO`) | `worker/src/main/java/upp/comments/AiModerationWorker.java` + `forme/review-comment.form` |
