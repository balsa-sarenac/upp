---
title: "Camunda: Call Activity и Multi-Instance"
subtitle: "Управљање пословним процесима"
lang: sr-Cyrl
aspectratio: 169
fontsize: 9pt
---

## 1. Прошли час и зашто раздвајамо процес

На 5. часу модел коментара је порастао: објава, уклањање линка, подсјетник и рок чине цијелу цјелину за себе.

```{=latex}
{\centering
```

![](../class5/bpmn-class5/04-komentari-link.svg){height=54% aria-label="Потпун модел са 5. часа"}

```{=latex}
\par}
```

Два проблема: главни дијаграм је преширок, а логику објаве не може да поново користи други процес (нпр. рецензије или форум).

## 2. Call Activity: издвајање објаве

Пандан у коду: позив функције из друге библиотеке. Главни процес не зна *како* се коментар објављује — зна само улазе и излазе.

```{=latex}
{\centering
```

![](bpmn-class6/05-objava-komentara.svg){height=58% aria-label="Позвани процес: објава коментара"}

```{=latex}
\par}
```

- ID процеса: `publish-comment`. Deploy-ује се **засебно**, прије главног процеса.

## Главни процес са Call Activity

```{=latex}
{\centering
```

![](bpmn-class6/04-komentari-poziv.svg){height=56% aria-label="Главни процес који позива објаву коментара"}

```{=latex}
\par}
```

- Главни процес је опет кратак и читљив. У Operate-у кликом на call activity улазите у инстанцу позваног процеса.

## Call Activity у Modeler-у

На елементу „Објава коментара” (иконица кључа → *Call Activity*):

- *Called element* → *Process ID*: `publish-comment`
- *Propagate all child variables*: **искључено**
- *Inputs*: `comment` = `=comment`, `firstName` = `=firstName`, `lastName` = `=lastName`
- *Outputs*: `url` = `=url`, `followers` = `=followers`

- Позвани процес види само своје улазе; главни добија само излазе.
- Ако објава заврши без адресе (блокиран аутор или истекао рок), `url` је `null` → XOR „Објављен?” (`=url != null` / *Default flow*).
- **Embedded subprocess vs. Call Activity:** уграђени потпроцес кад само групишете кораке под заједнички рок/грешку у истом фајлу; **Call Activity** кад издвајате засебан, поново употребљив процес са уговором.

## Провјера на рачунару: Call Activity

1. Deploy-ујте четири форме из `primjer/forme`, затим `05-objava-komentara.bpmn`, па `04-komentari-poziv.bpmn`.
2. У терминалу покрените worker:
   `cd primjer/worker && ./mvnw spring-boot:run`
3. Покрените коментар са линком (нпр. `Погледај https://example.com`) и прихватите га.
4. У Operate-у отворите инстанцу главног процеса и кликните на **Call Activity** да видите дијете-инстанцу `publish-comment`.

## 3. Multi-Instance: зашто не `for` петља у Јави?

Пандан у коду: `for (String follower : followers) notifyFollower(follower);`

Зашто га онда моделирамо у BPMN-у?

- **Независан опоравак по ставци**: ако слање падне за 2. пратиоца, 1. и 3. су већ завршили. У Operate-у кликнете *Retry* само за 2. — остали не добијају дупли мејл.
- **Исто ради и за људске задатке**: нпр. три рецензента паралелно оцјењују рад, а процес чека да сви заврше.
- Кад су у питању хиљаде ситних ставки у меморији без чекања, обична `for` петља у коду је боља.
- **Напомена за паралелно гранање (`AND`):** у Camundi нема подешавања на самом `AND`-у, али паралелни worker-и дијеле исте промјенљиве процеса — пазите да два паралелна задатка не пишу у исто име промјенљиве.

## Multi-Instance у Modeler-у

На задатку „Обавјештење пратиоцу”:

- Иконица кључа → **Parallel Multi-Instance** (**|||** — све одједном) или **Sequential** (**≡** — једно по једно)
- *Multi-instance* панел:
  - *Input collection*: `=followers`
  - *Input element*: `follower`
- Свака инстанца добија један `follower` (и чита `url` из процеса).

```java
@JobWorker(type = "send-notification")
public void notifyFollower(@Variable String follower, @Variable String url) {
  LOG.info("Notifying {}: new comment at {}", follower, url);
}
```

## 4. Задатак: обавјештења и опоравак једног пратиоца

Наставите почетни пројекат (`04-komentari-poziv.bpmn` и `NotificationWorker.java`):

1. У `04-komentari-poziv.bpmn`, на грани „Објављен? → да” додајте сервисни задатак **Обавјештење пратиоцу** (`type`: `send-notification`) као **Parallel Multi-Instance** над `=followers` (елемент `follower`).
2. У `NotificationWorker.java` завршите `TODO` (додајте `@JobWorker(type = "send-notification")`) и рестартујте worker.
3. Тестирајте два случаја:
   - **Све у реду**: прихваћен коментар → три реда `Notifying ...` у логу.
   - **Пад једног пратиоца**: направите празан фајл `primjer/worker/smtp-failure.txt` и пустите нов коментар. У Operate-у видите да су Ана и Јована успјеле, а само Марко има инцидент. Обришите `smtp-failure.txt` и кликните **Retry** — шаље се само Марку.

## Рјешење: дио модела и worker

```{=latex}
{\centering
```

![](bpmn-class6/07-komentari-mi-dio.svg){height=46% aria-label="Рјешење: позив објаве и multi-instance обавјештење"}

```{=latex}
\par}
```

```java
@JobWorker(type = "send-notification")
public void notifyFollower(@Variable String follower, @Variable String url) {
  if (follower.startsWith("marko") && Files.exists(FAILURE_FLAG)) {
    throw new IllegalStateException("SMTP delivery failed for " + follower);
  }
  LOG.info("Notifying {}: new comment at {}", follower, url);
}
```

Цио модел: `bpmn-class6/07-komentari-mi.bpmn`.

## Шта ако...?

- Листа `followers` је празна (`[]`).
- Главни процес deploy-ујете, а `publish-comment` не.
- Измијените `publish-comment` и поново га deploy-ујете. Коју верзију добијају нове, а коју већ покренуте инстанце?
- Ставите **Sequential (≡)** умјесто **Parallel (|||)** и Марко падне — шта се дешава са Јованом?

## 5. Само примјер: поруке и Event Subprocess

Аутор може повући коментар док чека преглед. Процес се тада прекида, гдје год да је. *(Није дио контролне тачке.)*

```{=latex}
{\centering
```

![](bpmn-class6/06-povlacenje.svg){height=42% aria-label="Event subprocess са поруком"}

```{=latex}
\par}
```

- **Event subprocess** (тачкаста ивица) нема улазну стрелицу — покреће га догађај у било ком тренутку.
- Порука `comment-withdrawn` налази тачну инстанцу преко *correlation key* `=commentId`.

## Слање поруке споља (REST у Camundi 8.10)

```text
curl -u demo:demo -X POST http://localhost:8080/v2/messages/publication \
  -H "Content-Type: application/json" \
  -d '{"name": "comment-withdrawn", "correlationKey": "c-42"}'
```

```java
client.newPublishMessageCommand()
    .messageName("comment-withdrawn")
    .correlationKey("c-42")
    .send().join();
```

## Самопровјера (без гледања слајдова)

1. Зашто на Call Activity искључујемо *Propagate all child variables*?
2. Како главни процес зна да позвани процес `publish-comment` није објавио коментар?
3. Када је BPMN Multi-Instance бољи избор од обичне `for` петље у worker-у?
4. У чему је разлика између **|||** и **≡** кад једна ставка изазове инцидент?
