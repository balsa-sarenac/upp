# Pravila za izradu materijala

**Cilj:** BPMN za master studente koji programiraju. Vide šta model
štedi u odnosu na kod koji bi pisali ručno i kada se ne isplati.

**Tok časa:** tekst zahtjeva → kratka diskusija kako bi to napravili
u kodu → „šta ako...?“ → isti proces kao dijagram → studenti modeluju
sami → rješenje → koristi i granice.

**Pravila:**

- Studenti pokušaju prije rješenja; model provjeravaju prolaskom kroz scenarije.
- Jedan poznat primjer po času. Ono što ne služi času ide u README ili na kasniji čas.
- Slajdovi ćirilicom, ijekavica; README i napomene latinicom, ijekavica. Izvorni kod, tipovi job-ova, kodovi grešaka i imena promjenljivih na engleskom; srpski samo za prezentaciju i labele u dijagramima/formama. Jednostavan jezik.
- Prvo plan, a kad nije jasno, pitati. Atomični commit-i koji objašnjavaju zašto. Izgrađeni HTML i PDF se commit-uju.

**Nova tema:**

- Redom: pandan u kodu → mali primjer koji radi → zadatak → rješenje → „šta ako...?“.
- Pandan u kodu samo kad pomaže i kad ga studenti poznaju; JS i async možda nisu učili. Kad je dijagram jasan, pandan nije potreban.
- Primjer pokazuje sve što zadatak traži. Zadatak kombinuje viđeno i ne uvodi novi element.
- Tekst zadatka i rješenje se poklapaju: svaki ishod iz teksta je u rješenju, bez apstraktnih zadataka.
- Prethodni čas samo podsjetnik u jednoj rečenici, ne nova tema.

**Pitanja:**

- Svako pitanje ima odgovor u jednoj rečenici, zapisan u napomenama. Bez njega pitanje ne ide na slajd.
- Kad je poenta tvrdnja, kaže se ili pokaže na primjeru, a ne pravi zagonetka.
- Bez pojmova koje studenti nisu vidjeli.

**Slajdovi i dijagrami:**

- Bez minuta i vremenskih okvira. Manje je bolje; dodatne teme se ne dodaju.
- Dio teme koji ne treba za kontrolnu tačku ide na kasniji čas. Npr. call activity unutar modula je na 3. času, a poziv iz drugog modula u Camundi.
- Strelice idu direktno, bez obilaženja. Dvije strelice ne ulaze u isti task: spajaju se u XOR.
- Kontrolna tačka: nekoliko manjih vježbi koje pokrivaju sve prethodne časove.

**Struktura časa:** slajdovi i napomene za nastavnika sa ishodima
učenja, planom za 90 minuta i samoprovjerom. Zadaci su na slajdovima,
bez posebnog fajla sa zadacima.

**Principi dizajna nastave:**

- **Usklađenost (ishodi → vježba → kontrolna tačka):** svaki ishod učenja
  mora biti uvježban kroz zadatak, ne samo prikazan. Što nije za KT,
  jasno se označi kao „samo primjer”.
- **Kognitivno opterećenje (2–3 nove ideje po času):** master studenti već
  znaju Javu, Spring Boot, ISO 8601 i osnove BPMN-a — preko toga preći u
  jednoj rečenici i fokusirati se samo na ono što je specifično za Camundu
  i izvršavanje procesa.
- **Aktivno učenje bez dugih pasivnih blokova:** najviše 20–30 minuta bez
  intervencije studenta (kratka izmjena u modelu/kodu, predviđanje ishoda
  ili mini-provjera u Operate-u), pa tek onda veći zadatak koji realno
  stane u čas.
- **Problem prvo, pa alat i granice:** svaka nova funkcionalnost kreće iz
  konkretnog nedostatka prethodnog procesa i završava pitanjem „kad Camunda
  štedi posao, a kad je običan kod bolji”. Primjeri moraju imati smisla
  programeru, ne biti vještački.
- **Aktivno prisjećanje:** samoprovjera na kraju časa (3–5 kratkih pitanja
  bez gledanja slajdova) ima svoje mjesto i u planu časa i na slajdu.
- **Usklađenost okruženja i alata:** verzija Camunde, startera, protokola
  i uputstva za pokretanje poklapaju se sa onim što je u laboratoriji; za
  manje očigledne opcije u Modeler-u dati kratak putokaz gdje se nalaze.

**Provjera kvaliteta časa (ocjena svakog časa po pravilima):**

Svaki čas prije nastave provjeriti po sljedećih 8 tačaka (`OK` / `Popraviti`):

1. *Ishodi i obim:* ima li najviše 3–4 ključna ishoda koji realno staju u 90 min?
2. *Predznanje:* da li preskače ono što master studenti već znaju (Java, Spring, ISO 8601) i gađa samo Camunda/BPMN suštinu?
3. *Aktivnost studenata:* da li studenti nešto sami mijenjaju ili rješavaju u prvih 30–40 minuta, i ostaje li dovoljno vremena za glavni zadatak?
4. *Usklađenost zadatka:* da li zadatak zaista vježba sve glavne ishode časa (bez „prikačenih” tema koje se ne provjeravaju)?
5. *Smisao primjera i granice:* da li primjeri imaju realan inženjerski razlog (ne vještački) i da li je jasno kada je BPMN bolji od običnog koda, a kada nije?
6. *Kontinuitet i KT:* da li se nadovezuje na prethodni čas bez dupliranja sa sljedećim i priprema za odgovarajuću KT?
7. *Tehnička ispravnost:* da li kod, forme, BPMN, verzija Camunde (8.10.12), putanje i komande rade iz prve bez zamki?
8. *Slajdovi i samoprovjera:* da li su dijagrami čitljivi na projektoru, bez grešaka u tekstu/terminologiji, a samoprovjera u planu i na slajdu?

**Šta nedostaje:**

- Pisani kriterijumi za kontrolne tačke, krenuvši od onoga što studenti moraju znati da urade.
- Napomene za nastavnika za prvi i drugi čas.
