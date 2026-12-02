# Sedmi čas: Camunda + AI (LLM, validacija, DMN i ljudski pregled)

Nastavlja proces komentara sa 6. časa na Camunda 8.10.12 (REST). Umjesto
krute liste zabranjenih riječi (`banned-words.txt`), uvodimo LLM klasifikaciju
sa strukturiranim JSON izlazom, strogu validaciju u worker-u (razlika između
neispravnog AI izlaza i tehničkog pada), DMN tabelu za determinističku politiku
rutiranja i ljudski pregled (*human-in-the-loop*).

Starter projekat podrazumijevano radi u `llm.mode: mock` (Plan C — potpuno
offline i deterministički za vježbu i testiranje lošeg JSON-a / pada API-ja),
a promjenom jedne linije u `application.yaml` prelazi na `http` režim protiv
bilo kog OpenAI-kompatibilnog servera (lokalni `tools/llm-proxy.py`, Ollama,
OpenAI, Gemini).

## Ishodi učenja

Poslije časa student može da:

1. Poveže servisni zadatak sa OpenAI-kompatibilnim LLM endpoint-om i parsira
   strukturiran JSON izlaz u Java worker-u.
2. Validira AI izlaz (šema i opsezi) i razdvoji neispravan AI izlaz (BPMN
   greška `AI_INVALID_OUTPUT` → fallback na čovjeka) od tehničkog pada API-ja
   (retries → incident u Operate-u).
3. Podesi *Business Rule Task* sa DMN tabelom (`moderation-policy.dmn`) i
   razdvoji determinističku politiku od nedeterminističke AI procjene.
4. Prikaže AI obrazloženje i pouzdanost na formi za ljudski pregled i
   procijeni kada koristiti FEEL, DMN ili LLM.

## Plan časa (90 min)

| Okvirno | Dio časa | Šta rade studenti |
| --- | --- | --- |
| 5 min | Problem sa `banned-words.txt` | Daju primjere lažno pozitivnog i lažno negativnog komentara |
| 20 min | LLM worker, JSON ugovor i 2 vrste grešaka | Prate `LlmClient` i `AiModerationWorker` na `01-komentari-ai.bpmn` |
| 10 min | Provjera na računaru | Pokreću starter (`mock`), izazivaju `ai-bad-json.txt` (fallback) i `ai-down.txt` (incident + *Retry*) |
| 15 min | DMN (*Business Rule Task*) + FEEL vs. DMN vs. LLM | Čitaju gotovi `moderation-policy.dmn` (4 pravila), diskutuju razdvajanje pragova od koda |
| 25 min | Zadatak: validacija + DMN + forma (priprema za KT4) | Dopunjuju `TODO` u `AiModerationWorker`, dodaju *Business Rule Task* i XOR (*Default flow*), dopunjuju formu, testiraju 4 slučaja |
| 10 min | Šta ako...? + kriterijumi za KT4 | Diskutuju prompt injection, promjenu DMN praga, `429` i kriterijume KT4 |
| 5 min | Samoprovjera | Odgovaraju na 4 pitanja bez slajdova |

## Prije časa (lab infrastruktura za LLM)

- **Plan C (uvijek radi, default u starteru):** `llm.mode: mock`. Pokriva sve
  slučajeve bez interneta i bez API ključeva, uključujući `bad-confidence`
  (out-of-range), `ai-bad-json.txt` i `ai-down.txt`.
- **Plan A (ako je LAN u labu otvoren između računara):**
  1. Provjeriti na času: `ipconfig getifaddr en0` +
     `LLM_API_KEY=... python3 tools/llm-proxy.py` (sluša na `0.0.0.0:8090`).
  2. Studenti u `application.yaml` stave `llm.mode: http` i
     `llm.base-url: http://<IP-nastavnika>:8090/v1` (API ključ nikad ne napušta
     računar nastavnika).
  - Alternativa za 100% offline realni model: Ollama na nastavničkom laptopu
    (`OLLAMA_HOST=0.0.0.0 OLLAMA_NUM_PARALLEL=4 ollama serve`, model `qwen2.5:3b`)
    i `llm.base-url: http://<IP-nastavnika>:11434/v1`.
- **Plan B (ako LAN izolacija blokira portove):** privremeni API ključ sa
  tvrdim limitom od `$2–$5`, koji se obriše odmah poslije časa / KT4.

## Samoprovjera (odgovori)

1. **Loš JSON vs. HTTP `500`:** Loš JSON je semantički problem izlaza modela —
   beskonačno ponavljanje istog prompta često neće pomoći, pa ga hvatamo kao
   BPMN grešku `AI_INVALID_OUTPUT` i bezbjedno šaljemo čovjeku. HTTP `500` je
   prolazan tehnički kvar, pa Camunda radi *retries* i po potrebi otvara
   incident za *Retry* u Operate-u.
2. **Prag u DMN-u:** Poslovni/pravni tim može promijeniti prag (npr. `0.85` →
   `0.95`) i deploy-ovati novu verziju DMN tabele bez izmjene i rekompajliranja
   Jave i bez rizika da pokvari prompt.
3. **Default flow na ljudski pregled:** Princip *fail-safe* — ako nijedno
   pravilo ne odgovara ili se pojavi nepredviđena vrijednost, komentar nikad ne
   smije otići na automatsku objavu bez čovjeka.
4. **Gdje NE koristiti LLM:** Npr. sabiranje cijene, provjera roka, računanje
   popusta po fiksnoj tabeli ili provjera da li je autor na crnoj listi — tu
   idu FEEL, DMN ili obična baza/kod (brže, jeftinije, 100% deterministički).

## Odgovori na pitanja sa slajdova

### Šta ako...?

- **Prompt injection u komentaru.** Model može biti prevaren ako je slab
  prompt; odbrana je višeslojna: odvojen system/user prompt, stroga validacija
  izlaza, *human-in-the-loop* za rizične/važne tokove i determinističke
  provjere poslije AI-ja (npr. naš `publish-comment` i dalje blokira linkove
  i zabranjene autore nezavisno od LLM-a!).
- **Podizanje praga sa `0.85` na `0.95`.** Mijenja se samo jedna ćelija u
  `moderation-policy.dmn` i ponovo se deploy-uje DMN — Java kod i BPMN proces
  ostaju netaknuti.
- **HTTP `429 Too Many Requests`.** `LlmClient` baca `IOException`, Camunda
  smanjuje *retries* i ponavlja poziv; ako se limit ne oslobodi, nastaje
  incident u Operate-u.
- **DMN bez catch-all reda za `("none", 0.70)`.** Nijedno pravilo se ne
  poklapa, DMN vraća `null` za `action`, pa *Default flow* na XOR-u hvata taj
  slučaj i šalje komentar na људски преглед (bez incidenta!).

## Kriterijumi za KT4 (10 poena)

| Kriterijum | Poeni | Šta se provjerava |
| --- | --- | --- |
| Poziv LLM-a i JSON | 3 | Worker šalje zahtjev i parsira strukturiran JSON u Java tip |
| Validacija i fallback | 2 | Provjera dozvoljenih vrijednosti i opsega; `AI_INVALID_OUTPUT` vodi na ljudski pregled |
| DMN i forma | 3 | *Business Rule Task* / rutiranje sa *Default flow* na čovjeka + AI polja na formi |
| End-to-end rad | 2 | Prolaze sva 4 testa: auto-odluka, ljudski pregled, loš JSON, tehnički pad + *Retry* |
