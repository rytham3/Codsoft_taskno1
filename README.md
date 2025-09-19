# Light Themed To-Do List (Python + Tkinter)

A simple, clean, light-themed To-Do List application built with Python's Tkinter. It supports adding, editing, completing, deleting tasks, clearing completed tasks, and filtering by All/Active/Completed. Tasks are saved to a JSON file so they persist between runs.

## Features

- Add, edit, delete tasks
- Toggle complete with double-click or button
- Clear all completed tasks
- Filter: All, Active, Completed
- Auto-persistence to `tasks.json`
- Light color palette and modern layout

## Requirements

- Python 3.9+

Tkinter comes bundled with standard Python on Windows. No extra packages are required.

## How to Run

1. Open a terminal in the project directory:
   - `D:\Skills\Data Science\CodeSoft Internship (Python)\ToDo`
2. Run:

```bash
python main.py
```

If you have multiple Python versions installed, you may need:

```bash
py -3 main.py
```

## Usage Tips

- Press Enter in the input to add quickly
- Double-click a row to toggle completion
- Press Enter with a row selected to edit its title
- Use the filter buttons to view All/Active/Completed

## Data Storage

- Tasks are stored in `tasks.json` next to `main.py`.
- If the file is missing or becomes invalid, it will be recreated automatically.

## Screenshots

You can take a screenshot after running locally to include here.

## License

MIT
