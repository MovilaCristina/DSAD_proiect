# Calitatea vieții în 266 de orașe: ACP și CCA

1. Obiectiv/n
ACP a fost utilizat pentru a comprima cele 16 variabile numerice într-un număr redus de axe care să păstreze cât mai mult din varianța totală.
CCA a fost utilizat pentru a verifica existența unei relații liniare între profilul economic (setul X) și calitatea vieții (setul Y), și ce variabile contribuie cel mai mult la această legătură.

3. Date
Sursa: City Quality of Life Dataset
266 de orașe, 3 variabile descriptive (nume, țară, continent) și 17 scoruri numerice pe scara 0–10 (housing, cost of living, startups, venture capital, travel connectivity, commute, business freedom, safety, healthcare, education, environmental quality, economy, taxation and internet access)
Semnificația scorurilor: un scor mare înseamnă o situație mai bună

4. Pregătirea datelor
Nu există valori lipsă explicite și nici rânduri duplicate.
Zerourile din Veture Capital, Startups și Education sunt păstrate, deoarece lipsa VC local este o informație reală și frecventă, Education poate reflecta lipsa universităților de top și există orașe fără activitate startup raportată.
Zerourile din Cost of Living(18), Commute(11), Economy(3), Business Freedom(2), Leisure & Culture(2), Housing(1) și Healthcare(1) sunt tratate ca lipsă, deoarece se observă salturi mari între 0 și prima valoare pozitivă (la Healthcare următorul scor min. este 2.86). Zerourile sunt înlocuite cu mediana, ea fiind robustă la valori extreme (outlieri) și nu deplasează media sau variația atât de agresiv precum o valoare artificială de 0. Sunt afectate 22 de orașe.
Datele sunt standardizate (medie 0, abatere standard 1).

5. Outlieri (regula IQR)
<img width="500" height="368" alt="OutlierIQR" src="https://github.com/user-attachments/assets/200234b7-ccd3-4d9d-8f9a-b02a6a34d0cf" />

6. 
