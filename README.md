<<<<<<< HEAD
# Typing Combat

Typing Combat is a dynamic game where your typing speed becomes a weapon against monsters. The more accurately you type words, the more damage you deal to enemies. Mistakes reduce damage, while combos multiply it. You have limited time to type each word, or the enemy will attack.

---

## How to Play

### Controls

- **Typing**: Enter words to attack enemies.
- **Backspace**: Fix mistakes.
- **Enter**: Submit the typed word.
- **ESC**: Quit the game.
- **M**: Toggle music (in the menu).

### Rules

- **Accuracy**: Mistakes reduce the damage dealt.
- **Combo**: The longer you type words without mistakes, the higher your damage multiplier.
- **Timer**: If you fail to type a word in time, the enemy attacks.
- **HP**: Both you and the enemies have health. Reduce the enemies' health to zero to win.

---

## Project Structure

```
typing_combat/
├── font.ttf          # Font for text rendering
├── main.py           # Main game file
├── music.ogg         # Background music
├── README.md         # This file
├── sprites/          # Enemy images
│   ├── dark_mage.png
│   ├── dragon.png
│   ├── goblin.png
│   ├── orc.png
│   ├── troll.png
│   └── wraith.png
├── utils.py          # Utility functions and constants
└── words.json        # Lists of words for typing
```

---

## Graphics and Sound

- **Font**: Uses `font.ttf`. If missing, the game will use a system monospace font.
- **Music**: Background music in `music.ogg`. If the file is missing, the game will run without music.
- **Sprites**: Enemy images in the `sprites/` folder. If a sprite is missing, the enemy will be displayed as a geometric shape.

---

## Statistics

After the game ends, the following statistics are displayed:

- **WPM** (words per minute)
- **Accuracy** (typing accuracy, %)
- **Words submitted** (number of words typed)
- **Total mistakes** (total number of mistakes)
- **Damage dealt** (total damage dealt)
- **Enemies defeated** (number of enemies defeated)
=======
# Typing-Combat
Dynamic game where your typing speed becomes a weapon against monsters.
>>>>>>> a37c5a96e3bda7bd365c2388b99cec68d342d907
