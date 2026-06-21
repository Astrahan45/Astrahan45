# Șah 2D în Python

O aplicație desktop simplă, scrisă în Python, care simulează un joc de șah 2D și ține scorul în funcție de piesele capturate.

## Funcționalități

- tablă de șah 2D desenată cu `tkinter`;
- mutări pe rând pentru alb și negru;
- evidențierea piesei selectate, a mutărilor valide și a capturilor posibile;
- scor calculat automat după valoarea pieselor capturate:
  - pion = 1 punct;
  - cal = 3 puncte;
  - nebun = 3 puncte;
  - turn = 5 puncte;
  - regină = 9 puncte;
  - rege = 0 puncte;
- listă cu piesele capturate de fiecare jucător;
- buton pentru restartarea jocului.

## Rulare

```bash
python chess_game.py
```

Aplicația folosește doar biblioteca standard Python, deci nu necesită instalarea unor pachete externe.

## Limitări

Sunt implementate mutările de bază pentru piese și capturile, dar nu sunt incluse regulile avansate: șah, șah-mat, rocada, en-passant sau promovarea pionului.
