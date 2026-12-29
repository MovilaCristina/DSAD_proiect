# Calitatea vieții în 266 de orașe: ACP și CCA

**1. Obiectiv**
   
ACP a fost utilizat pentru a comprima cele 16 variabile numerice într-un număr redus de axe care să păstreze cât mai mult din varianța totală.

CCA a fost utilizat pentru a verifica existența unei relații liniare între profilul economic (setul X) și calitatea vieții (setul Y), și ce variabile contribuie cel mai mult la această legătură.

**2. Date**

Sursa: [City Quality of Life Dataset](https://www.kaggle.com/datasets/orhankaramancode/city-quality-of-life-dataset/data)

266 de orașe, 3 variabile descriptive (nume, țară, continent) și 17 scoruri numerice pe scara 0–10 (housing, cost of living, startups, venture capital, travel connectivity, commute, business freedom, safety, healthcare, education, environmental quality, economy, taxation and internet access).

Semnificația scorurilor: un scor mare înseamnă o situație mai bună.

**3. Pregătirea datelor**

Nu există valori lipsă explicite și nici rânduri duplicate.

Zerourile din Veture Capital, Startups și Education sunt păstrate, deoarece lipsa VC local este o informație reală și frecventă, Education poate reflecta lipsa universităților de top și există orașe fără activitate startup raportată.

Zerourile din Cost of Living(18), Commute(11), Economy(3), Business Freedom(2), Leisure & Culture(2), Housing(1) și Healthcare(1) sunt tratate ca lipsă, deoarece se observă salturi mari între 0 și prima valoare pozitivă (la Healthcare următorul scor min. este 2.86). Zerourile sunt înlocuite cu mediana, ea fiind robustă la valori extreme (outlieri) și nu deplasează media sau variația atât de agresiv precum o valoare artificială de 0. Sunt afectate 22 de orașe.

Datele sunt standardizate (medie 0, abatere standard 1).

**4. Outlieri (regula IQR)**

<img width="350" height="258" alt="OutlierIQR" src="https://github.com/user-attachments/assets/200234b7-ccd3-4d9d-8f9a-b02a6a34d0cf" />

<img width="700" height="163" alt="TopOutlier" src="https://github.com/user-attachments/assets/3473daf1-58a6-447c-bc63-7916233652c7" />

Păstrăm toate datele, deoarece outlierii sunt, de fapt, hub-uri economice.

**5. Matricea de corelație**

<img width="600" height="508" alt="MatriceaDeCorelatii" src="https://github.com/user-attachments/assets/364ffef2-df9f-4aaa-bcbd-92a3a3ab4271" />

.

<img width="400" height="194" alt="CeleMaiPuterniceCorelatii" src="https://github.com/user-attachments/assets/1f3a7773-e78a-4ebd-8d59-37e8d2a1136a" />

**6. ACP. Teste: Bartlett, KMO**

Testul Bartlett: chi2 = 2522.67, df = 120, p-value < 0,001

KMO global: 0.8165

<img width="250" height="315" alt="KMOperVar" src="https://github.com/user-attachments/assets/0a787f46-1f4f-46f3-9b0b-3e0f1f398bef" />

Taxation este eliminat, deoarece are KMO sub 0,5 (0.35113).

**7. ACP**

<img width="500" height="165" alt="RezumatACP" src="https://github.com/user-attachments/assets/ce1b4f68-ed97-4fa7-b3b1-3c816e8ab480" />

Deși conform criteriului Kaiser se rețin 4 componente princiipale (cumulat 69.74% ~ 70%), vizualizarea grafică este realizată în planul PC1-PC2 (50.7%), întrucât acestea sunt componente cu cea mai mare putere explicativă și permit reprezentarea bidimensională a datelor. 

<img width="700" height="341" alt="ScreePlot_VarExplicat" src="https://github.com/user-attachments/assets/bb9fdaba-c3c1-4767-849e-afcef380edde" />

**8. PCA. Încărcături factoriale**

<img width="340" height="380" alt="CorelatiiVarPC1PC2" src="https://github.com/user-attachments/assets/c6aaa106-0687-45a0-9a9f-b0335b5bccfd" />

PC1 (33.61%): Opune puternic variabilele de accesibilitate financiară (Cost of Living, Housing) de variabilele de dezvoltare instituțională și calitate a vieții (Education, Business Freedom, Healthcare, Environmental Quality, Economy, Internet Access).

PC2 (17.09%): Opune variabilele ce descriu dinamica antreprenorială și viața urbană (Startups, Venture Capital, Leisure & Culture) de cele de siguranță și liniște (Commute, Safety, Healthcare, Tolerance).

**9. PCA. Cercul corelațiilor**

<img width="499" height="492" alt="CerculCor" src="https://github.com/user-attachments/assets/906cbefe-8ce1-4936-8919-9c990eab8036" />

PC1: Un scor mare la Cost of Living și Housing indică un oraș accesibil. Prin urmare, axa separă orașele mai ieftine, dar cu infrastructură educațională, medicală și de afaceri mai slabă, de orașele scumpe, dar foarte dezvoltate economic, educațional și ecologic.

PC2: Axa separă hub-urile globale orientate spre inovație, investiții și cultură (unde traficul poate fi mai aglomerat și siguranța percepută mai mică), de orașele mai sigure, tolerante, cu servicii medicale bune și navetă confortabilă, dar mai puțin axate pe startup-uri.

**10. PCA. Proiecția orașelor după continent**

<img width="654" height="450" alt="ProiectiePlanPrincipal" src="https://github.com/user-attachments/assets/86b75d2a-a32f-4584-a9b8-e21d91b73fe6" />

Oceania și Europa ocupă zona orașelor dezvoltate, sigure, tolerante și cu servicii medicale și de mediu de calitate (cadranul 4). America de Nord se situează în aceeași zonă de dezvoltare pe PC1, dar se separă net de Europa pe PC2 (cadranul 1), grupând hub-uri dinamice orientate spre startup-uri, investiții și cultură, însă cu o percepție mai redusă a siguranței și confortului. Cadranele 2 și 3 concentrează Africa și America de Sud, care adună orașe mai accesibile financiar, dar cu scoruri mai slabe la dezvoltare instituțională, educație și mediu.

**11. CCA. Wilks' Lambda**

Setul X (economie, afaceri): Housing, Cost of Living, Startups, Venture Capital, Business Freedom, Economy, Taxation, Internet Access.

Setul Y (calitatea vieții, social, mediu): Safety, Healthcare, Education, Environmental Quality, Commute, Travel Connectivity, Leisure & Culture, Tolerance, Outdoors.

<img width="610" height="200" alt="WilksLambda" src="https://github.com/user-attachments/assets/f88c0670-0f0f-4a8c-bb19-29f3daa15d82" />

Testul Wilks' Lambda demonstrează existența unei legături puternice între cele 2 seturi de variabile. Pentru prima pereche canonică rezultatul de 0.041487 arată că 95.85% din variația comună se explică prin dependența setului X (profilul economic) și setului Y (calitatea vieții).

Perechile CC1-CC6 au toate p < 0.05, ceea ce presupune că legătura dintre cele 2 seturi nu este unidimensională, ci se menifestă pe mai multe axe independente.

<img width="712" height="387" alt="CorCanon" src="https://github.com/user-attachments/assets/94d39c35-e445-4d60-8da4-cc414292f914" />

Relevanța practică se concentrează pe primele 3 perechi (0.894, 0.707, 0.599). Deși celelalte perechi sunt semnificative statistic, în continuare vor fi interpretate primele 3.

**12. CCA. Încărcări canonice. Indice de redundanță**

<img width="330" height="398" alt="IncarcariCanonice" src="https://github.com/user-attachments/assets/119f6485-d379-4293-ac1f-6ebace61ca96" />

<img width="527" height="101" alt="RedundantaCCA" src="https://github.com/user-attachments/assets/f2a62ee4-d9fd-485d-a7d4-602b6aabe437" />

CC1 (U1-V1): surprinde o relație puternică între prosperitatea economică și calitatea serviciilor publice. Singură, CC1 explică 30.13% din varianța setului X prin V1 și 20.39% din varianța setului Y prin U1.

CC2 (U2-V2): orașele cu startup-uri și capital de risc oferă o viață culturală și de agrement bogată, dar tind să înregistreze scoruri mai scăzute la percepția de siguranță, toleranță și sistem medical comparativ cu orașele mai liniștite. Redundanța: CC2 explică 10.37% din varianța lui X și 6.94% din cea a lui Y.

CC3 (U3-V3):  orașele cu economii foarte puternice nu sunt automat și cele mai bine conectate la nivel de transport sau cele mai bogate în opțiuni culturale. Contribuția sa la redundanță este mai modestă (2.84% pentru X și 6.31% pentru Y).

**13. Grafic prima pereche canonică cu dreapta de regresie**

<img width="690" height="450" alt="PrimaPerecheCanon" src="https://github.com/user-attachments/assets/e3b669bd-c100-4ebc-932e-578e7b2f80b0" />

Observăm că orașele se aliniază strâns în jurul dreptei de regresii, iar banda îngustă de încredere confirmă stabilitatea relației.

**Concluzii**

Analiza realizată prin ACP și CCA asupra celor 266 de orașe a evidențiat că profilul urban global nu este aleatoriu, ci urmează tipare economice, sociale și geografice.
