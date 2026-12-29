# Reggia

Sito dimostrativo di un hotel con ristorante inventato: ci si cammina dentro, in 3D.

- **Scorri** per avanzare, **trascina** per guardarti intorno, oppure usa le frecce o il menu delle stanze.
- La luce della sala è calcolata in Blender (Cycles) e salvata in una mappa; il pavimento specchia la scena in tempo reale.
- Modalità festa. Con "riduci movimento" le stanze cambiano senza voli; senza WebGL resta la pagina con una foto della sala.

```
npm install
npm run dev      # http://localhost:8080
npm run build    # aggiorna js/
```

Testi e prezzi: `index.html`. Percorso e scena: `src/mondo.js`. Per rifare la sala: `blender/texture.py`, `blender/sala.py`, `blender/luce.py`. Materiali: [CREDITI.md](CREDITI.md).
