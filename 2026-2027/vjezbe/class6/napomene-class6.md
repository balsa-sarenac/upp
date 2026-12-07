# Šesti čas: Call Activity i Multi-Instance

Nastavlja tačno tamo gdje je peti čas stao: model sa kraja 5. časa postao
je preširok, pa izdvajamo objavu komentara (sa uklanjanjem linka i rokovima)
u poseban proces (`publish-comment`) koji pozivamo preko **Call Activity**,
a zatim dodajemo **Multi-Instance** za obavještenja pratiocima uz demo
nezavisnog oporavka po stavci u Operate-u. Na kraju (samo primjer, nije za
KT): poruke i dva event subprocess-a, povlačenje (prekida proces) i
dopuna (ne prekida proces).

## Ishodi učenja

Poslije časa student može da:

1. Izdvoji dio procesa u zasebno deploy-ovan proces i pozove ga preko
   Call Activity-ja sa eksplicitnim ulazima i izlazima (*Propagate all child
   variables* isključeno).
2. Obradi ishod pozvanog procesa u glavnom procesu (npr. `url != null`).
3. Podesi Multi-Instance (paralelni i sekvencijalni) nad listom iz
   promjenljive i objasni kada je bolji od `for` petlje u kodu.
4. Objasni (na nivou prepoznavanja) kako poruka pronalazi instancu preko
   *correlation key*-a, čemu služi *event subprocess* i kada on prekida
   proces, a kada ne.

## Plan časa (90 min)

| Okvirno | Dio časa | Šta rade studenti |
| --- | --- | --- |
| 5 min | Problem sa kraja 5. časa | Vide široki dijagram `04-komentari-link` i kažu koji dio ima smisla izdvojiti |
| 20 min | Call Activity + ugovor (I/O) | Prate `05-objava-komentara` i `04-komentari-poziv`; kratka razlika *Embedded Subprocess* vs. *Call Activity* |
| 10 min | Provjera na računaru | Deploy-uju oba procesa, puštaju komentar sa linkom, prate dijete-instancu u Operate-u |
| 10 min | Multi-Instance vs. `for` petlja | Diskutuju oporavak po stavci, primjenu na ljudske zadatke i napomenu za opseg promjenljivih kod `AND` |
| 25 min | Zadatak: obavještenja i pad jednog pratioca | Dodaju Multi-Instance u model, završavaju `TODO` u `NotificationWorker`, probaju `smtp-failure.txt` + *Retry* |
| 15 min | Samo primjer: poruke i event subprocess | Uporede sa provjerom u kodu, predvide ishod dopune i povlačenja, pa gledaju demo preko `curl` |
| 5 min | Šta ako...? + Samoprovjera | Odgovaraju bez slajdova |

*(Ako se na ovom času drži kontrolna tačka, skratiti demo povlačenja i
prebaciti zadatak sa `smtp-failure.txt` kao kratku provjeru od 15 min.)*

## Prije časa

- Camunda 8 Run **8.10.12** radi, grupe `kupci`, `zaposleni` i
  `administratori` postoje.
- Deploy redom: 4 forme iz `primjer/forme`, pa `05-objava-komentara.bpmn`
  (`publish-comment`), pa `04-komentari-poziv.bpmn`. Bez pozvanog procesa
  call activity pravi incident.
- Za demo povlačenja (`06-povlacenje.bpmn`): worker mora imati
  `WithdrawalWorker` (`notify-withdrawal`, `add-amendment`). Pokrenuti
  instancu iz Modeler-a sa promjenljivom `{"commentId": "c-42"}`, unijeti
  komentar, pa dok čeka pregled poslati prvo dopunu, a onda povlačenje.
  Poslije dopune osvježiti zadatak u Tasklist-u: komentar ima novi red
  „Допуна: ...”. Poslije povlačenja zadatak nestaje, a u logu je
  `Comment c-42 withdrawn, review canceled`.
- Za sljedeći demo uzeti nov `commentId` (npr. `c-43`): instanca `c-42`
  je završena.

## Samoprovjera (odgovori)

1. **Propagate all child variables isključeno:** Da pozvani proces ne bi
   slučajno prepisao ili zaprljao promjenljive glavnog procesa — eksplicitni
   ulazi i izlazi čine jasan ugovor, kao parametri i povratna vrijednost
   funkcije.
2. **Ishod objave:** Ako pozvani proces završi bez objave (blokiran autor
   ili istekao rok), `url` nije postavljena, pa izlaz call activity-ja daje
   `url = null`, što provjerava XOR.
3. **Multi-Instance vs. `for` petlja:** Kad svaka stavka može nezavisno da
   padne i traži svoj *Retry* u Operate-u bez ponavljanja ostalih, ili kad
   je stavka ljudski zadatak (npr. više recenzenata). Za hiljade brzih
   in-memory stavki bolja je obična petlja u kodu.
4. **Parallel vs. Sequential pri padu:** Kod paralelnog (**|||**) ostale
   stavke (npr. Jovana) završavaju normalno dok jedna stoji u incidentu;
   kod sekvencijalnog (**≡**) sve naredne stavke čekaju dok se incident ne
   riješi.

## Odgovori na pitanja sa slajdova

### Šta ako...?

- **Lista `followers` je prazna (`[]`).** Multi-instance se odmah završi bez
  izvršavanja worker-a i proces nastavlja na kraj.
- **Pozvani proces nije deploy-ovan.** Kad instanca stigne do call
  activity-ja nastaje incident; kad deploy-ujete `publish-comment`, *Retry*
  u Operate-u nastavlja izvršavanje.
- **Nova verzija pozvanog procesa.** Podrazumijevano call activity poziva
  posljednju verziju u trenutku poziva; već pokrenute instance ostaju na
  staroj verziji.
- **Sequential (≡) i Marko padne.** Ana je već obaviještena, Marko stoji u
  incidentu, a Jovana se uopšte ne pokreće dok se Marko ne riješi.

### Šta ako...? (poruke)

- **Ključ `c-43`, a instance nema.** Poruka ne nađe instancu i ništa se ne
  desi. Preko REST-a bez `timeToLive` poruka se odmah odbacuje.
- **Povlačenje prije starta instance.** Preko `curl` (REST, podrazumijevani
  TTL 0) poruka se izgubi i instanca radi normalno. Iz Jave (podrazumijevani
  TTL 1 sat) poruka čeka, pa se instanca povuče čim krene. Ista komanda,
  različit ishod: TTL zadati eksplicitno.
- **Dopuna dva puta.** Neprekidajući event subprocess se pokrene dvaput, pa
  komentar dobije oba reda „Допуна: ...”. **Povlačenje dva puta:** prvo
  završi instancu, a drugo nema koga da nađe i ne radi ništa.
- **Povlačenje poslije pregleda.** Instanca je već završena, pa poruka nema
  koga da nađe. Povlačenje objavljenog komentara mora riješiti drugi proces.
