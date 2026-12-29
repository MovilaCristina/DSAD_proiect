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

<img width="500" height="368" alt="OutlierIQR" src="https://github.com/user-attachments/assets/200234b7-ccd3-4d9d-8f9a-b02a6a34d0cf" />

<img width="811" height="189" alt="TopOutlier" src="https://github.com/user-attachments/assets/3473daf1-58a6-447c-bc63-7916233652c7" />

Păstrăm toate datele, deoarece outlierii sunt, de fapt, hub-uri economice.

**5. Matricea de corelație**
<img width="1141" height="967" alt="MatriceaDeCorelatii" src="https://github.com/user-attachments/assets/364ffef2-df9f-4aaa-bcbd-92a3a3ab4271" />

<img width="559" height="271" alt="CeleMaiPuterniceCorelatii" src="https://github.com/user-attachments/assets/1f3a7773-e78a-4ebd-8d59-37e8d2a1136a" />

**6. ACP. Teste: Bartlett, KMO**

Testul Bartlett: chi2 = 2522.67, df = 120, p-value < 0,001

KMO global: 0.8165

<img width="385" height="485" alt="KMOperVar" src="https://github.com/user-attachments/assets/0a787f46-1f4f-46f3-9b0b-3e0f1f398bef" />

Taxation este eliminat, deoarece are KMO sub 0,5.

**7. ACP**

