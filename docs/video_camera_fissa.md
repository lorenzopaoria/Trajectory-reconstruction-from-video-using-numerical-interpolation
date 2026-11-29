# Clip dei passaggi

Il tracking copre i 4.000 frame di Sherbrooke e gli 8.501 di René-Lévesque.
Da ogni box si prende il centro del bordo inferiore come punto della traiettoria.

Le dodici clip locali mostrano nove pannelli sincronizzati: riferimento
rosso e otto algoritmi. Ritaglio e campioni nascosti sono uguali per tutti;
gli errori sono calcolati nelle coordinate originali. La selezione dei passaggi
usa movimento e distribuzione nel tempo, non l'errore degli interpolatori.

La consegna include una clip per scena. Le altre restano nella cartella
di lavoro, in `reports/generated/course/clips/`.

Fonte: [Urban Tracker](https://www.jpjodoin.com/urbantracker/dataset.html),
Jodoin, Bilodeau e Saunier, WACV 2014.
