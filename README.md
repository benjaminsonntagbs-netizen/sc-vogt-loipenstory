# Loipenstory SC Vogt Langlauf

Prüft von November bis April etwa alle 30 Minuten den Loipenbericht auf sc-vogt.de.
Nur ein geänderter Bericht erzeugt neue Story-Bilder.

- Ohne Variable `AUTOPOST` entsteht ein Entwurf als Issue. Gepostet wird erst nach Freigabe.
- Mit `AUTOPOST` = `ja` wird sofort gepostet.
- Der Instagram-Zugang liegt als Secret `IG_TOKEN` in GitHub und gilt 60 Tage. Er gehört nie in eine Datei.
