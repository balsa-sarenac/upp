---
title: "Camunda: сервисни задаци, грешке и рокови"
subtitle: "Управљање пословним процесима"
lang: sr-Cyrl
aspectratio: 169
fontsize: 9pt
---

## 1. Настављамо од претходног задатка

```{=latex}
{\centering
```

![](bpmn-class5/01-komentari-class4.svg){height=50% aria-label="Процес коментара са прошлог часа"}

```{=latex}
\par}
```

На 4. часу направили смо процес коментара.
Три проблема овог процеса, које данас обрађујемо:

- Запослени ручно одбијају очигледан спам.
- Коментар може да чека на преглед данима без подсјетника и ескалације.
- Прихваћен коментар се нигдје не објављује.

## Однос између Camunda-е и кода

Пандан у коду: ред послова (queue) и сервис који из њега узима послове.

- Camunda памти стање сваке инстанце, рокове и шта се чека.
- **Сервисни задатак** прави посао (**job**) са типом, нпр. `word-check`.
- **Job worker** је ваш код (Spring Boot, REST ка `localhost:8080`). Тражи послове тог типа, одради их и врати резултат.
- Ако worker не ради, послови чекају у Camundi. Ништа се не губи.

## Проширење процеса за данашњи час

```{=latex}
{\centering
```

![](bpmn-class5/02-komentari.svg){height=58% aria-label="Скрипт задатак, сервисни задаци и BPMN грешка"}

```{=latex}
\par}
```

- скрипт задатак (FEEL израз) - **Приоритет**,
- worker-и - **Провјера ријечи** и **Објава коментара**,
- BPMN грешка - **Аутор блокиран**.

## Скрипт задатак (FEEL израз)

- Рачунање над промјенљивим процеса, без Java кода:
  `=if string length(comment) > 200 then "high" else "normal"`
- У Modeler-у: *Implementation* → `FEEL expression`, *Result variable* → `priority`.
- Приоритет се приказује запосленом и администратору на форми.

Правило:

- **скрипт задатак** за кратку детерминистичку логику над промјенљивим процеса,
- **worker** чим треба нешто ван процеса (фајл, база, API).

## Сервисни задатак и мапирање промјенљивих

У Modeler-у на „Провјера ријечи”:

- *Task definition*: *Type* `word-check`, *Retries* `3`
- *Inputs*: `text` = `=comment`
- *Outputs*: `hasBannedWords` = `=banned`

- **Излази (Outputs) филтрирају шта процес преузима од worker-а**: worker враћа `found`, али пошто је нема у *Outputs*, процес је **не чува**.
- **Без *Outputs* процес чува све што worker врати.** Мапирање `url` = `=url` на „Објава коментара” није обавезно; ту само јасно каже шта процес добија.
- **Улази (Inputs) не крију остале промјенљиве од worker-а**: користимо их кад преименујемо промјенљиву (`comment` → `text`) или шаљемо константу.
Промјенљиве са истим именом (`firstName`, `lastName`) worker чита директно преко `@Variable`, без мапирања.

## Почетни пројекат: worker-и у Јави

Од Spring Boot пројеката за Camundu су битна само три детаља (`@JobWorker`, `@Variable`, `CamundaError.bpmnError`):

```java
@JobWorker(type = "word-check")
public Map<String, Object> checkWords(@Variable String text) throws IOException {
  String lower = text.toLowerCase();
  List<String> found = Files.readAllLines(WORDS_FILE).stream()
      .map(String::trim)
      .filter(w -> !w.isBlank() && lower.contains(w.toLowerCase()))
      .toList();
  return Map.of("banned", !found.isEmpty(), "found", found);
}
```

Camunda 8.10 подразумијевано користи **REST** (`rest-address: http://localhost:8080`, `demo`/`demo` у `application.yaml`).

## Три врсте проблема: XOR, BPMN грешка или инцидент

| Ситуација | Примјер | Шта радимо у Camunda-и |
| --- | --- | --- |
| Очекиван исход провјере | Провјера врати `banned = true` | **XOR** на излазу задатка |
| Пословна препрека акцији | Објава одбије блокираног аутора | **BPMN грешка** + boundary error |
| Технички пад | Фајл не постоји, сервис не ради | **Ништа се не црта** — worker баци изузетак, Camunda понови *retries* пута, па диже **инцидент** |

Правило:

- **XOR** кад је задатак успјешно одговорио на питање,
- **BPMN грешка** кад задатак не може да изврши акцију због пословног правила,
- **инцидент** за техничке грешке (не цртају се у моделу).

НАПОМЕНА: Честа грешка са **XOR у Camundi:** ако ниједан излазни услов не прође, настаје инцидент.
Означите једну грану као **Default flow** (коса црта `/`, иконица кључа на стрелици).

## BPMN грешка из worker-а

```java
@JobWorker(type = "publish-comment")
public Map<String, Object> publish(
    @Variable String text, @Variable String firstName, @Variable String lastName) {
  String author = (firstName + " " + lastName).trim();
  if (BLOCKED_AUTHORS.contains(author)) {
    throw CamundaError.bpmnError("AUTHOR_BLOCKED", "Author is blocked: " + author);
  }
  String url = "https://example.com/comments/" + UUID.randomUUID();
  return Map.of("url", url);
}
```

- У Modeler-у: на границу задатка додати *Error Boundary Event*, у *Error* панелу дефинисати глобалну грешку са *Code* `AUTHOR_BLOCKED`.
- Код грешке у Јави и у моделу мора бити исти.

## Инцидент и опоравак у Operate-у

- Кад worker баци обичан изузетак (`IOException`), Camunda смањи *retries* и покуша опет.
- На `0` настаје **инцидент**: инстанца стоји на том задатку и види се у Operate-у са поруком грешке.
- Након што поправите узрок (вратите фајл / подигнете сервис), у Operate-у кликните **Retry**. Инстанца наставља гдје је стала.

## Провјера на рачунару

1. Покрените Camunda 8 Run (8.10.12). Из Modeler-а deploy-ујте три форме из `primjer/forme` и `02-komentari.bpmn`.
2. У терминалу покрените почетни worker:
   `cd primjer/worker && ./mvnw spring-boot:run` (Windows: `mvnw.cmd spring-boot:run`).
3. Покрените инстанцу са коментаром који има забрањену ријеч (нпр. `spam`): у Operate-у провјерите да постоји `hasBannedWords`, а да **`found` није сачувана**.
4. Покрените инстанцу за аутора `Petar Petrovic` (или `Петар Петровић`) и прихватите коментар → видите путању BPMN грешке.
5. Преименујте `banned-words.txt`, пустите нову инстанцу, видите инцидент у Operate-у, вратите фајл и кликните **Retry**.

## Питања

Шта ако:

- Worker није покренут кад стигне коментар.
- Покренете два worker-а истог типа на двије машине.
- Worker баци BPMN грешку са кодом који нема ниједан boundary error.

## 2. Рокови и ескалација

```{=latex}
{\centering
```

![](bpmn-class5/03-komentari-rok.svg){height=58% aria-label="Рокови и подсјетник на прегледу коментара"}

```{=latex}
\par}
```

- **Испрекидана ивица (`P1D`)**: не прекида задатак — паралелно шаље подсјетник.
- **Пуна ивица (`P2D`)**: прекида задатак — запослени га више не види, прелази администратору (преко XOR спајања).

## Тајмери у Camundi

Пандан у коду: `ScheduledExecutorService` или cron — али овдје Camunda чува тајмер у бази па тиме тајмер преживљава рестарт сервера.

| Тип | ISO 8601 подсјетник | У Modeler-у (*Timer* панел) |
| --- | --- | --- |
| Трајање | `P2D`, `PT12H`, `PT1M` | *Type*: `Duration` |
| Датум и вријеме | `2026-12-07T09:00:00+01:00` | *Type*: `Date` |
| Понављање | `R3/PT10M` | *Type*: `Cycle` |

- Пребацивање у непрекидни тајмер: клик на boundary event → иконица кључа (*Change element*) → *Timer Boundary Event (non-interrupting)*.
- Исти ISO 8601 ради и на самосталном **Intermediate Timer** догађају кад процес само чека (нпр. сачекај 1 сат па пошаљи анкету).
- Подсјетник користи worker `send-reminder` са улазима `group` = `="zaposleni"`, `text` = `=comment`.

## Проба рокова

1. Deploy-ујте `03-komentari-rok.bpmn` (worker већ ради — **не треба га рестартовати**).
2. У Modeler-у привремено промијените `P1D` → `PT1M` и `P2D` → `PT2M`, па поново deploy-ујте.
3. Покрените инстанцу и **немојте** прегледати коментар:
   - послије 1 мин: подсјетник у логу worker-а, задатак је и даље код запосленог,
   - послије 2 мин: задатак нестаје код запосленог и појављује се администратору.

## Кад Camunda, а кад обичан код?

Поставите два питања:

1. **Да ли процес чека?** (човјека данима, рок, спољни сервис који може да падне)
2. **Да ли треба видјети гдје је тачно запела свака инстанца и наставити је?**

- **Да** на бар једно → **Camunda** штеди табеле стања, cron-ове, редове и админ-екране.
- **Не** на оба (синхрони CRUD, обична скрипта) → **обичан код**. Camunda је само вишак.

## 3. Задатак: уклањање линка са роком

Наставите почетни пројекат (`03-komentari-rok.bpmn` и `PublishWorker.java`):

Коментар који садржи `http://` или `https://` систем не објављује, већ баца BPMN грешку `LINK`.
Тада администратор добија задатак да уклони линк, након чега систем поново покушава објаву.

Администратор има **1 дан** (`P1D`) да уклони линк.
Ако не стигне, коментар се не објављује и процес завршава са „Није објављен”.
Ако послије **12 сати** (`PT12H`) још није завршио, систем му шаље подсјетник (исти `send-reminder` worker, `group` = `="administratori"`), а задатак остаје код њега.

- Допуните `TODO` у `PublishWorker.java` (и рестартујте worker), направите форму `remove-link.form` и допуните модел.
- Тестирајте три случаја (за рок ставите `PT1M` и `PT2M`):
  1. коментар без линка → објављен;
  2. коментар са линком који администратор уклони → објављен;
  3. коментар са линком на који администратор не реагује на вријеме → подсјетник, па „Није објављен”.

## Рјешење: дио модела за објаву

```{=latex}
{\centering
```

![](bpmn-class5/04-komentari-link-dio.svg){height=62% aria-label="Дио рјешења: објава, уклањање линка, подсјетник и рок"}

```{=latex}
\par}
```

- Модел за deploy: `bpmn-class5/04-komentari-link.bpmn`.

## Рјешење: `PublishWorker.java` и форма

```java
@JobWorker(type = "publish-comment")
public Map<String, Object> publish(
    @Variable String text, @Variable String firstName, @Variable String lastName) {
  String author = (firstName + " " + lastName).trim();
  if (BLOCKED_AUTHORS.contains(author)) {
    throw CamundaError.bpmnError("AUTHOR_BLOCKED", "Author is blocked: " + author);
  }
  if (text.contains("http://") || text.contains("https://")) {
    throw CamundaError.bpmnError("LINK", "Comment contains a link");
  }
  String url = "https://example.com/comments/" + UUID.randomUUID();
  return Map.of("url", url);
}
```

Форма `remove-link.form` има поље са кључем `comment` (није *read-only*), па поновна објава аутоматски добија измијењен текст.

## Питања

Шта ако:

- Администратор уклони линк тек послије 30 сати.
- Администратор преда форму, али заборави да обрише линк.
- Запослени прегледа коментар послије дан и по.

## Провјерите се:

1. Зашто је „забрањена ријеч” моделирана као XOR, а „коментар има линк при објави” као BPMN грешка?
2. Worker врати три поља, а у *Outputs* пише само једно. Шта остаје у процесу?
3. Нестала је веза са базом у worker-у. Да ли за то цртамо boundary error event? Зашто?
4. Која је разлика између пуне и испрекидане ивице на boundary тајмеру?

## Сљедећи час

Модел са краја овог часа постао је широк и тежак за читање — сљедећи час га сређујемо:

- **Call activity**: објава (са уклањањем линка и роковима) постаје засебан процес `publish-comment`.
- **Multi-instance**: обавјештење сваком пратиоцу, и зашто је боље од `for` петље у Јави кад један мејл падне.
- Поруке (*correlation key*) и *event subprocess*.
