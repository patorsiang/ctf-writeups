# droids0

## Metadata

- Platform: CyLab Academy (Challenge Library)
- Category: Reverse Engineering (mobile, Android)
- Difficulty: Hard on CyLab, but the first of the droids series
- Status: Solved (F-track, no AI solving, hint level 1); accepted on CyLab
- Started: 2026-12-17 09:49 (paused overnight)
- Completed: 2026-12-19 11:22 (over the 30 min box)
- Re-solve: not required (hint level 1)
- Files: [`download/zero.apk`](download/zero.apk)
- Skills Learned: decompiling an APK with jadx, finding an app's own code, spotting `native` code, reading `strings` on a `.so`, running an app in the Android emulator, reading logcat

## Problem Summary

The challenge gives one Android app, `zero.apk`. The app has a text box and a button, and the flag is hidden somewhere in what the button does.

Source: [CyLab Academy: droids0](https://learn.cylabacademy.org/library/11) (picoCTF 2019).

## First Observations

- `file` calls it a `Zip archive`, which is normal, because every APK is a zip file.
- Turning it back into Java with jadx gives 562 files, but almost all of them are Google's library code.

## Solve Log

1. Turn the app back into Java: `jadx -d out zero.apk`.
2. Find the app's package name: `grep -m1 'package=' out/resources/AndroidManifest.xml` gives `com.hellocmu.picoctf`.
3. List the app's own files: `find out/sources/com -name '*.java'` gives 4 files. `R.java` and `BuildConfig.java` are made by the build tools, so only two are worth reading.
4. Read `MainActivity.java`, where the button calls `FlagstaffHill.getFlag(...)` and shows its result.
5. Read `FlagstaffHill.java`, which shows that the flag goes to the **log** and not the screen:

   ```java
   public static native String paprika(String str);

   public static String getFlag(String input, Context ctx) {
       Log.i("PICO", paprika(input));
       return "Not Today...";
   }
   ```

6. `paprika` is `native`, so its code is in `lib/x86_64/libhellojni.so`, and `file` says that is a stripped x86-64 ELF library.
7. `strings` on the library shows the `Java_com_hellocmu_picoctf_FlagstaffHill_paprika` name and the alphabet, but **no flag**, so the flag must be built while the code runs.
8. Running the app is cheaper than reading stripped assembly, so start the emulator, install the app and watch the log:

   ```sh
   emulator -avd ctf &
   adb install zero.apk
   adb logcat -s PICO
   ```

9. Open the app, type anything and press the button. The screen says `Not Today...`, but the terminal shows the flag on a line tagged `PICO`.

## How the Flag Travels

The screen and the log get different text, and that is the whole trick.

```mermaid
flowchart LR
    B[Button pressed] --> G["getFlag(input)"]
    G --> P["paprika(input)<br/>native code in libhellojni.so"]
    P -->|the flag| L["Log.i(&quot;PICO&quot;, ...)<br/>logcat"]
    G -->|always| S["&quot;Not Today...&quot;<br/>on screen"]
```

## Reading the Java

| Code | What it does |
| --- | --- |
| `System.loadLibrary("hellojni")` | Loads `libhellojni.so`, because Android adds the `lib` and `.so` to the name. |
| `public static native String paprika(String str);` | `native` means the code is not in Java. It is C or C++ compiled to machine code, inside the `.so` file. |
| `Log.i("PICO", ...)` | Writes a line to logcat at info level, with the tag `PICO`. |
| `return "Not Today...";` | The only text the screen ever shows. |

The link between Java and the native code is called **JNI** (Java Native Interface). Android finds the C function by a name built from `Java_` + package + class + function. That is why `strings` still shows `Java_com_hellocmu_picoctf_FlagstaffHill_paprika`, even though the library is stripped.

## Static or Dynamic?

There were two ways to get what `paprika` returns.

| | Read it (static) | Run it (dynamic) |
| --- | --- | --- |
| What you do | Open the `.so` in a disassembler and work out `paprika` | Run the app and read the log |
| What you already have | The x86-64 basics | The exact log tag, `PICO` |
| The catch | Stripped native code, which could be long | You need an emulator |

`strings` showed that the flag is built at run time, and the log tag was already known, so running the app was the cheaper choice.

## Setting Up the Emulator on an Apple Silicon Mac

```sh
brew install --cask android-commandlinetools
sdkmanager "platforms;android-34" "system-images;android-34;google_apis;arm64-v8a"
avdmanager create avd -n ctf -k "system-images;android-34;google_apis;arm64-v8a" -d pixel_6
emulator -avd ctf &
adb wait-for-device shell 'while [ "$(getprop sys.boot_completed)" != "1" ]; do sleep 2; done'
```

- Pick an `arm64-v8a` image, because x86 images will not run on Apple Silicon.
- Homebrew's `sdkmanager` saves images in `/opt/homebrew/share/android-commandlinetools`, but the emulator in `~/Library/Android/sdk` does not look there, and it fails with `Cannot find AVD system path`. Linking the folder fixes it:

  ```sh
  ln -s /opt/homebrew/share/android-commandlinetools/system-images ~/Library/Android/sdk/system-images
  ```

## Hints Used

| Hint | Level | Counted? |
| --- | --- | --- |
| `/ctf-hint`: Android reverse engineering, with a static or a dynamic way in | 1 (category nudge) | Yes |
| How to read logs (`adb logcat`), and what `native`, JNI and `.so` mean | Tool and language help | No |
| Which `lib/` folder to pick, and how to set up the emulator | Tool help | No |

## Lessons Learned

- An app can show one thing on screen and write another to the log, so always check logcat while you use an app.
- Find the app's own code with the package name, and skip `android`, `androidx`, `R.java` and `BuildConfig.java`.
- `native` means the real code is in `lib/<cpu>/*.so`. Every CPU folder holds the same logic, so pick the one whose assembly you can read.
- If `strings` finds no flag, the flag is built at run time, so ask whether running the program is cheaper than reading it.
- In real apps, logging secrets or personal data to logcat is a security bug, which is why testers run `adb logcat` while they use an app.

## Flag

`academy{a.moose.once.bit.my.sister}`
