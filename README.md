# envoy
envoy lists every environment variable your session carries, lets you search them, and unpacks PATH-style lists so you can see which folders in them do not exist.

## The problem it solves

A command works in one terminal and fails in another, or a program started from a launcher cannot find a tool your shell can. Nine times in ten the cause is the environment: a variable missing, an old value, or a PATH with a directory that was deleted months ago. Printing the environment in a terminal gives you one long unsorted wall of text. envoy shows the same data sorted, searchable and with the broken entries marked.

## Reading the window

The top table has one row per variable, sorted by name without regard to case. Type in the search box to keep only rows where the name or the value contains your text, ignoring case. Newlines inside a value are displayed as the two characters `\n` so each variable stays on a single row.

Select a row for a list-style variable and the lower table fills in. Each entry gets a state: `directory`, `file` or `missing`, with the missing ones in red. The status line gives the count, for example "PATH: 14 entries, 2 missing".

Which variables count as lists? A built-in set of well-known names (PATH, PYTHONPATH, MANPATH, CLASSPATH, LD_LIBRARY_PATH, NODE_PATH, GOPATH and a few more) plus any variable whose value contains both the platform's separator and a path separator. That separator is a colon on Linux and macOS and a semicolon on Windows. Entries beginning with `~` or containing `$VAR` are expanded before the check.

## Worked example: a PATH that lies

Suppose a build script cannot find `cargo`. Open envoy, type `PATH` in the search box and click the PATH row. The lower table lists each folder in order. The first folder that contains the program wins, so an old toolchain earlier in the list can shadow a newer one, and a red `missing` row is often a leftover from an uninstalled tool. Fix the line in your shell profile, restart the terminal, launch envoy from it again and press F5 to confirm the entry is gone.

If nothing in the list looks wrong, compare the environment of two launch methods. Start envoy once from a terminal and once from your launcher, search for the same variable in each, and the difference will usually explain the failure.

## Searching tips

The search looks at names and values together, so typing a folder name finds every variable that mentions it, which is handy for hunting down where a stale path is being set. Typing `proxy` finds HTTP_PROXY and its lowercase twin at once. Clearing the box brings back the full list.

## Getting it running

```
python3 app.py
```

Alternatively, grab `envoy.pyz` from the Releases page and run `python3 envoy.pyz`. Any Python from 3.8 onward works, provided Tk is available. If `import tkinter` fails on a Debian-family system, `sudo apt install python3-tk` supplies it.

## Keys

| Key | Action |
| --- | --- |
| Ctrl+F | Jump to the variable filter |
| Ctrl+C | Copy the selected variable's value (typing inside the search box copies text as usual) |
| F5 | Reload from the current process environment |

## Exporting

Both export buttons write the variables currently shown, so you can search first and export only the matches.

- **.env** writes `NAME=value`, one per line. Values made of plain characters are left bare. Anything with spaces, quotes or other special characters is wrapped in double quotes, with backslashes, quotes and newlines escaped.
- **JSON** writes a single object with sorted keys and two-space indentation.

Environment dumps often hold tokens and passwords. The status line reminds you after each export, and it is worth deleting the file once you are done with it.

## Read-only, on purpose

envoy never modifies a variable, not even in its own process. Changing the environment of a running program does not change the shell that launched it, so an editor in this window would only mislead. Set variables where they are defined: your shell profile, the system settings on Windows, or the launcher's configuration.

## What you are looking at

The values shown are those of the envoy process itself, which inherits them from whatever started it. Starting it from a terminal shows that terminal's variables. Starting it from a desktop icon shows what the desktop session provided, which is often far shorter, and that difference is frequently the very thing you came to find out.

## Storage

Nothing is stored. The standard config folder helper (`~/.config/envoy`, or `%APPDATA%\envoy`) exists in the code but is unused so far.

## Shortcomings

- Variables are a snapshot taken when you open the window or press F5. Changes made elsewhere do not appear on their own.
- Case-insensitive names on Windows are shown the way the system reports them.
- Existence checks are quick `stat` calls. A slow network path will delay the window until the call returns.
- Relative entries in a PATH list are resolved against the folder envoy was started from, which may not be what your shell used.
- Very large values are shown in full, and the cell will be cut off visually, though Copy gets all of it.
- No sorting by column, and no grouping of related variables.

## Next

- Highlight duplicate entries in a PATH list.
- Compare two snapshots and show what changed.
- Click a column heading to sort.
- Mask values whose names look like secrets until revealed.

## License

MIT.
