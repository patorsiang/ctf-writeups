# droids1

## Metadata

- Platform: CyLab Academy (Challenge Library)
- Category: Reverse Engineering (mobile, Android)
- Difficulty: Hard on CyLab
- Status: Solved (F-track, no AI solving, hint level 0); accepted on CyLab
- Started: 2026-12-19 12:22
- Completed: 2026-12-19 12:47 (25 min, inside the 30 min box)
- Re-solve: not required (hint level 0)
- Files: [`download/one.apk`](download/one.apk)
- Skills Learned: following an Android resource ID from a number to its name and then to its value, reading `strings.xml`

## Problem Summary

The challenge gives one Android app, `one.apk`. Like [droids0](../droids0/), it has a text box and a button, but this time the button wants a password.

Source: [CyLab Academy: droids1](https://learn.cylabacademy.org/library/14) (picoCTF 2019).

## Solve Log

1. Turn the app back into Java with `jadx -d out one.apk`, then read the app's own files under `out/sources/com/hellocmu/picoctf/`.
2. `FlagstaffHill.java` compares what you type with a stored password:

   ```java
   public static native String fenugreek(String str);

   public static String getFlag(String input, Context ctx) {
       String password = ctx.getString(R.string.password);
       return input.equals(password) ? fenugreek(input) : "NOPE";
   }
   ```

3. The password is not in the Java itself. The code only holds a resource ID, `0x7f0b002f`, so look that number up to get its name:

   ```sh
   grep -rn '0x7f0b002f' out/
   # public.xml: <public type="string" name="password" id="0x7f0b002f" />
   ```

4. Look up the name in the app's text file to get its value:

   ```sh
   grep -n 'name="password"' out/resources/res/values/strings.xml
   # <string name="password">opossum</string>
   ```

5. Run the app in the emulator, type `opossum` and press the button. This time the flag appears **on the screen**, in the bottom text field.

## From Number to Name to Value

Android gives every string, image and layout in an app a number. The code uses the number, but the text lives in `res/values/strings.xml`.

```mermaid
flowchart LR
    N["0x7f0b002f<br/>(number in the code)"] -->|R.java or public.xml| M["password<br/>(resource name)"]
    M -->|strings.xml| V["opossum<br/>(the value)"]
    V -->|type it in the app| F["fenugreek() runs<br/>flag on screen"]
```

## droids0 and droids1 Side by Side

Both apps load the same native library, but each one hides the flag in a different way.

| | droids0 | droids1 |
| --- | --- | --- |
| Where the secret is | Built at run time by native code | Stored as plain text in `strings.xml` |
| Where the flag appears | Logcat, with the tag `PICO` | The screen |
| Key step | Run the app and read the log | Find the password, then type it in |

## Hints Used

| Hint | Level | Counted? |
| --- | --- | --- |
| How to turn a resource ID into its name and value (`public.xml`, `strings.xml`) | Tool help | No |
| Fixing the shell path and the missing `grep` file name | Tool help | No |

## Lessons Learned

- Resource IDs like `0x7f0b002f` lead to real text, so follow them from the number to the name and then to the value.
- Anything stored inside an APK is public, including passwords in `strings.xml`.
- The same library can hide the flag in different ways, so read each app's Java before you assume anything.
- In real apps, hard-coded passwords and API keys are among the most common mobile security findings.

## Flag

`academy{pining.for.the.fjords}`
