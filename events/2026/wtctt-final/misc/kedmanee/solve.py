"""Fix text that was typed with the Thai Kedmanee layout switched on by mistake.

Usage: python3 solve.py message.txt
"""
import sys

# Both lists use the same key order: first the plain keys, then the same keys with Shift.
ENGLISH = (
    "1234567890-=" "qwertyuiop[]" "asdfghjkl;'" "zxcvbnm,./"
    "!@#$%^&*()_+" "QWERTYUIOP{}" 'ASDFGHJKL:"' "ZXCVBNM<>?"
)
THAI = (
    "ๅ/-ภถุึคตจขช" "ๆไำพะัีรนยบล" "ฟหกดเ้่าสวง" "ผปแอิืทมใฝ"
    "+๑๒๓๔ู฿๕๖๗๘๙" '๐"ฎฑธํ๊ณฯญฐ,' "ฤฆฏโฌ็๋ษศซ." "()ฉฮฺ์?ฒฬฦ"
)

if __name__ == "__main__":
    with open(sys.argv[1], encoding="utf-8") as file:
        print(file.read().translate(str.maketrans(THAI, ENGLISH)))
