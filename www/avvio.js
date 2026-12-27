/* Se l'app non riesce a partire (telefono con un browser interno troppo vecchio) lo dice la pagina, invece di restare bianca.
   Sta in un file suo, scritto in modo che lo capisca anche un browser vecchio: la regola di sicurezza della pagina non ammette script scritti dentro l'HTML. */
addEventListener('load', function () { if (!window.__partita) document.getElementById('nonparte').hidden = false; });
