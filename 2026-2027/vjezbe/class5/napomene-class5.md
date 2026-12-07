# Peti čas: servisni zadaci, greške i rokovi

Nastavlja proces komentara sa četvrtog časa na Camunda 8.10.12 (REST).
Prvi dio: skript zadatak (FEEL), servisni zadaci i mapiranje promjenljivih,
worker u Javi, tri vrste problema (XOR / BPMN greška / incident) i kratka
praktična provjera u Operate-u. Drugi dio: tajmeri na pregledu, granice
BPMN-a u odnosu na običan kod i zadatak sa uklanjanjem linka.

Izvorni kod, tipovi job-ova, kodovi grešaka i imena promjenljivih su na
engleskom, dok su prezentacija i labele u dijagramima/formama na srpskom.
Multi-instance je prebačen na šesti čas (uz Call Activity) da bi studenti
stigli da završe zadatak na času.

## Ishodi učenja

Poslije časa student može da:

1. Podesi servisni zadatak i mapiranje promjenljivih (`Inputs` / `Outputs`),
   i izabere između FEEL skript zadatka i Java worker-a.
2. Napiše ili dopuni Java job worker (`@JobWorker`, `@Variable`,
   `CamundaError.bpmnError`) povezan na Camundu 8.10 preko REST-a.
3. Razlikuje očekivan ishod provjere (XOR), poslovnu prepreku akciji
   (BPMN greška + boundary error) i tehnički pad (incident + *Retry* u Operate-u).
4. Primijeni prekidni i neprekidni boundary tajmer za eskalaciju i podsjetnik,
   i procijeni kada Camunda štedi posao u odnosu na običan kod.

## Plan časa (90 min)

| Okvirno | Dio časa | Šta rade studenti |
| --- | --- | --- |
| 5 min | Prethodni čas i 3 problema | Kažu šta procesu sa 4. časa fali u praksi |
| 25 min | Worker, FEEL, mapiranje, greške i incident | Prate na gotovom `02-komentari.bpmn`; Spring Boot i FEEL samo ključni detalji |
| 10 min | Provjera na računaru | Pokreću `02-komentari`, provjeravaju `Outputs` u Operate-u, izazivaju i rješavaju incident |
| 15 min | Tajmeri + kad Camunda a kad kod | Probaju `03-komentari-rok` (`PT1M`/`PT2M`), diskutuju granice BPMN-a |
| 25 min | Zadatak: uklanjanje linka sa rokom | Dopunjuju `TODO` u `PublishWorker`, prave formu i model, testiraju 3 slučaja |
| 5 min | Šta ako...? + Samoprovjera | Odgovaraju bez slajdova |
| 5 min | Sljedeći čas | Vide zašto model postaje preširok → najava Call Activity i Multi-Instance |

## Prije časa

- Camunda 8 Run **8.10.12** radi, autorizacija uključena kako je podešeno na
  4. času, a grupe `kupci`, `zaposleni` i `administratori` imaju bar po jednog
  korisnika.
- Java 21 (projekat koristi Spring Boot 4.1.3 i `camunda-spring-boot-starter`
  `8.10.12`, podrazumijevani REST na `http://localhost:8080`, bez gRPC-a).
- Prvo pokretanje `./mvnw spring-boot:run` preuzima zavisnosti — zamoliti
  studente da ga pokrenu prije časa ili pripremiti keš u laboratoriji.
- Obavezno naglasiti `cd primjer/worker` prije pokretanja (zbog
  `banned-words.txt`). Ako neko pokrene iz pogrešnog direktorijuma,
  incident u Operate-u ispisuje punu očekivanu putanju fajla.

## Samoprovjera (odgovori)

1. **XOR vs. BPMN greška:** „Provjera riječi” je zadatak provjere — `banned = true` je očekivan odgovor, pa ga vodi XOR. „Objava komentara” pokušava da izvrši akciju objave; link je poslovna prepreka koja prekida objavu i vodi na oporavak (uklanjanje linka).
2. **Outputs:** U procesu ostaje samo ono jedno polje navedeno u *Outputs*; ostala polja se odbacuju (kao `found` u našem primjeru). Bez *Outputs* bi sva tri polja ostala u procesu. Zato `url` = `=url` na „Objava komentara” nije obavezno (worker vraća samo `url`). Ostavljeno je da bude jasno šta proces dobija. Provjereno na 8.10.12.
3. **Pad baze:** Ne. To je tehnički pad, ne poslovni tok — worker baca izuzetak, Camunda ponavlja pokušaje i pravi incident koji se rješava i ponavlja (*Retry*) u Operate-u.
4. **Puna vs. isprekidana ivica:** Puna ivica prekida zadatak (korisnik ga više ne vidi, tok prelazi dalje); isprekidana ostavlja zadatak aktivnim i paralelno pokreće sporednu granu (podsjetnik).

## Odgovori na pitanja sa slajdova

### Šta ako...? (worker i greške)

- **Worker nije pokrenut.** Instanca stoji na servisnom zadatku, a job čeka u
  Camundi. Kad se worker pokrene, preuzima job i proces nastavlja bez gubitka.
- **Dva worker-a istog tipa.** Svaki job zaključava i odrađuje tačno jedan
  worker — tako se posao horizontalno skalira.
- **BPMN greška bez boundary error-a sa tim kodom.** Niko je ne hvata, pa
  Camunda pravi incident (neobrađena BPMN greška).

### Šta ako...? (rokovi i petlja)

- **Administrator ukloni link poslije 30 sati.** Prekasno — poslije 24 sata
  prekidni tajmer je ugasio zadatak i proces je završio sa „Није објављен”.
- **Administrator preda formu bez brisanja linka.** Ponovna objava opet baca
  `LINK` i zadatak se vraća administratoru sa novim tajmerima (rok kreće
  iz početka).
- **Zaposleni pregleda komentar poslije dan i po.** Stigne na vrijeme.
  Podsjetnik je poslat poslije jednog dana, ali zadatak nije prekinut; rok
  od dva dana još nije istekao.

### Zadatak: uklanjanje linka sa rokom — tačke za provjeru

Rješenje je u `bpmn-class5/04-komentari-link.bpmn`,
`rjesenje/remove-link.form` i `rjesenje/PublishWorker.java`.

- Povratak iz „Уклањање линка” ulazi u postojeći XOR prije objave, ne
  direktno u task.
- Na „Објава коментара” stoje oba boundary error-a: `AUTHOR_BLOCKED` i `LINK`.
- Podsjetnik (`PT12H`) je neprekidni tajmer, a rok (`P1D`) prekidni.
- Na XOR-u napomenuti *Default flow* (`/`): bez njega, kad nijedan uslov ne važi, Camunda pravi incident.
- Na slajdu o tajmerima kratko pomenuti da isti ISO 8601 radi i na samostalnom *Intermediate Timer*-u (čisto čekanje).
- Podsjetnik koristi isti `send-reminder` worker sa `group` = `="administratori"`.
- Forma `remove-link.form` mijenja promjenljivu `comment` (nije *read-only*).
- Worker se mora restartovati nakon izmjene Jave (za razliku od samog deploy-a BPMN-a).
