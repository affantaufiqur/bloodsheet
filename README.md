# Bloodsheet

A small, fast spreadsheet editor for Excel (`.xlsx`) and CSV files on macOS. It is a native app, written in
[Blood](https://blood-lang.org), and agents can work in it through MCP.

## Build and install

You need Blood 0.0.23 or later, the Xcode command line tools, and macOS 14 on Apple silicon.

```sh
git clone https://github.com/affantaufiqur/bloodsheet.git
cd bloodsheet
./build.sh             # makes build/Bloodsheet.app
./build.sh --install   # also copies it to /Applications
blood test             # runs the tests
```

The app has a local signature only. To use a certificate, set `SIGN_ID`. macOS stops a copy that you download, because
Apple did not check it. Open it once, then choose **System Settings > Privacy & Security > Open Anyway**. A copy that you
build yourself opens without this.

## What it does

- Opens and saves XLSX, XLSM, CSV and TSV files. What it does not know in an XLSX file, such as a chart, stays in the
  file when you save.
- 203 functions, with a list as you type and help for the arguments. Formulas that fill more than one cell work too.
- Number formats, colors, borders, merged cells, frozen rows and columns, filters, sorting, find and replace.
- Undo for all changes. A copy of changed documents every 30 seconds, for when the Mac or the app stops.
- Loads a file again when another app changes it.

## Speed

Measured on an 8-core Mac with 16 GB of memory, without the window, on files from `bench/make_csv.py` with 6 columns.
The memory is what the app uses after each step. The window adds about 45 MB: 14 MB for its picture on a Retina screen, and
most of the rest for AppKit.

| | 1 million rows, 55 MB | 100 million rows, 5.9 GB |
| --- | --- | --- |
| Open | 0.1 s, 4 MB | 12 s, 106 MB |
| Read 200 rows anywhere | 0.8 ms | 0.8 ms |
| Write cells | less than 0.1 ms | less than 0.1 ms |
| Insert or delete rows | 0.1 ms | 1.7 ms |
| Format a column | 2 ms | 5 ms |
| Sum of a column, and again after each edit in it | 7 ms | 0.7 s |
| Sort by a number | 0.04 s, 71 MB | 6 s, 2.8 GB |
| Undo the sort | 7 ms | 0.5 s |
| Save | 0.02 s | 23 s |

```sh
python3 bench/make_csv.py 1000000 test.csv
python3 bench/profile.py test.csv
```

A large CSV file is not copied into memory. The app maps a clone of the file, which takes no room on the disk, and notes
where each 16th line starts. It reads the fields of a line when someone looks at them. Only rows that change get cells of
their own, and a sort only keeps a new order.

## Keys

| To | Press |
| --- | --- |
| Edit a cell | Type, F2, Control-U, or double-click |
| Put a new line in a cell | Option-Return or Command-Return |
| Change `A1` to `$A$1` in a formula | Command-T or F4 |
| Go to a cell | Control-G, or click the name at the top left |
| Go to the edge of the data | Command-arrow |
| Fill down or right | Command-D, Command-R |
| Sum | Command-Shift-T |
| Filter | Command-Shift-F |
| Insert rows above or below | Command-Option-Up, Command-Option-Down |
| Delete rows | Command-Option-Delete |
| Paste values, paste formatting | Command-Shift-V, Command-Option-V |
| Go to the next or previous sheet | Command-Option-Right, Command-Option-Left |

The menus show the other keys. Drag the small square at the corner of the selection to continue a series.

## Agents (MCP)

Add Bloodsheet to Claude Code:

```sh
claude mcp add --scope user bloodsheet -- /Applications/Bloodsheet.app/Contents/MacOS/Bloodsheet mcp
```

For other agents, use the command `/Applications/Bloodsheet.app/Contents/MacOS/Bloodsheet` with the argument `mcp`.
**Help > Copy Setup Command for Claude Code** copies the command above.

An agent works in the open app, so you see each change, and Undo takes it back. If the app is closed, it opens. With
`mcp --headless`, the agent works on files without the app.

The tools are `list_documents`, `open_document`, `create_document`, `read_range`, `write_cells`, `copy_cells`,
`format_cells`, `insert_rows_or_columns`, `delete_rows_or_columns`, `sort_range`, `filter_rows`, `update_layout`,
`manage_sheets`, `find`, `save_document`, `close_document` and `undo`.

The app and the agent talk through a socket in `~/Library/Application Support/Bloodsheet`. Nothing goes to the network.

## Command line

```sh
Bloodsheet convert in.xlsx out.csv   # converts between .xlsx, .csv and .tsv
Bloodsheet audit file.xlsx           # compares its results with those saved in the file
```

## Limits

- Charts, pictures, pivot tables and conditional formats stay in the file, but do not show.
- A formula with a function that Bloodsheet does not know keeps its last result.
- It cannot print, run macros, or open files with a password.
- The decimal mark is always a point: `1.5`, not `1,5`.
- VoiceOver does not read the cells.
- A CSV file can have up to 134,217,728 rows and 20 GB. An XLSX file can have 1,048,576 rows.
- Filters, and new or deleted columns, need memory for each row. Do not use them on a file with 100 million rows.
- Documents with more than 400,000 cells get no copy every 30 seconds.

## Code

| Files | For |
| --- | --- |
| `book`, `edit`, `calc` | The document, its changes with undo, and when to calculate what |
| `formula`, `eval`, `functions`, `simple`, `special` | Formulas and functions |
| `rows`, `store`, `bulk`, `mapped` | Where rows are in memory, and work on many of them at a time |
| `csv`, `xlsx_read`, `xlsx_write`, `xml`, `pack`, `files` | Files |
| `value`, `input`, `numfmt`, `date`, `ref` | Values, what they show, and the names of cells |
| `agent`, `mcp` | The tools and the protocol for agents |
| `native`, `ink`, `layout`, `view` | AppKit, text, and drawing |
| `typing`, `act`, `menu`, `app`, `start` | Editing, commands, menus, windows, and the start of the app |

## License

[MIT](LICENSE)
