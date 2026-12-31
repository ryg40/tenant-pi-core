# Pictures of the pages

The list, the gallery, and the details of `/artifactr` show one picture of each page: a JPEG of 1280 x 800 pixels. A page without a picture shows a tile with its file type.

## What the computer needs

The kit installs none of these programs.

| Program | Without it |
| --- | --- |
| Bubblewrap and PyQt6 with the system Python. On Fedora: `bubblewrap` and `python3-pyqt6-base` | No picture at all. `upload --thumb` stores the page without a picture and says so. `artifactr thumb` exits with code 2 and changes nothing. |
| A Chromium | No browser screenshot. servr uses the [fallback picture](#where-a-picture-comes-from). |

servr takes the Chromium of the key `artifactrBrowser`. Without the key, it takes `chromium`, `chromium-browser`, or `google-chrome` of the system, then the newest Chromium of Playwright in `~/.cache/ms-playwright`. A Chromium that runs only as a snap does not count. servr downloads no browser and uses no running browser and no browser profile.

The value of `artifactrBrowser` is the absolute path of the program file, not of a wrapper script. `false` turns the browser off. servr reads the key for each picture, so a change needs no restart. When the value names no such file, servr uses the fallback, and `artifactr doctor` ends with `doctor: FAIL`.

`artifactr doctor` names the browser in the line `picture browser:`. The words `found, not tested` mean that it did not start the browser. With a remote store, the line names the browser of HOST, because HOST makes the pictures.

## Where a picture comes from

1. **A picture that you gave** with `--thumb` or `artifactr thumb`. It fills the width. A tall picture shows its top, and a wide one sits in the middle on white. The store keeps only the new JPEG, never the bytes that you gave. servr never draws over it, but a new version of the page without `--thumb` drops it.
2. **A screenshot** of the first screen of the page. An HTML page looks as in the viewer, and a Markdown page has the theme Torch Light. The browser has no network, so a page that loads a library or data shows its state without them. A page that loads for a long time can show its loading state.
3. **The fallback**, without a browser or after a failure of it: the largest PNG, JPEG, or WebP image that an image element of the page holds inline, from 64 x 64 pixels up. An image in a script, a style, or a comment does not count. Without such an image, it is the top of the page as static text on white. No script of the page runs.

servr looks for new and changed pages every second and at its start, also for uploads that came while it was off. No upload and no list waits for an automatic picture. servr skips archived pages and tries each version once for each run. A restart tries missing pictures again. After an update that changes the form of the pictures, the first start replaces the old ones.

## Limits

| Limit | Value |
| --- | --- |
| Time for a screenshot | 20 seconds |
| Processes and threads of the browser | 512, on Linux 5.14 or newer |
| Each process of the browser | 1 GiB of private data and 20 seconds of processor time |
| All processes of the browser together | About 1 GiB. servr checks every 50 ms, so a page can go over it for a moment. |
| Free memory before the browser starts | 1.5 GiB on the computer, and in each control group of servr with `MemoryMax=` or `MemoryHigh=` |
| The step that writes the JPEG | 5 seconds, 3 seconds of processor time, and 512 MiB of private data |
| An image inside a page | 48 MiB decoded |
| A picture that you give | 10 MiB as a file, 128 MiB decoded |
| The stored JPEG | 256 KiB. The quality is 60, then 45, then 30 for a dense page. A larger picture is not stored. |

- With too little free memory, the page has no picture for now. servr tries again after 1 minute, then after longer waits of up to 10 minutes, and after each change of the store. A computer that can never have 1.5 GiB free uses the fallback.
- For a hard memory limit, see [the user service](user-service.md#give-the-service-variables-and-programs).

## What a page can reach

The script of a page runs in the browser, so servr treats the page as untrusted.

- The browser runs only in a new Bubblewrap sandbox: no network, no home folder, no store, no variable of the server, and a private `/tmp`. It can only read the page, the static files of servr, the browser, the system libraries, and the fonts. The own sandbox of Chromium stays on inside it. On a computer that does not permit that inner sandbox, the browser fails and the fallback counts.
- One browser runs at a time, with a low priority.
- The screenshot, a picture that you give, and the page of the fallback go to a second sandbox with no network, home, or store. Only that program decodes them. The server itself decodes nothing.
- A page that goes to an empty document or to an address outside the sandbox gives the fallback. A page that goes to a `blob:` address of its own gives the picture of that document.
