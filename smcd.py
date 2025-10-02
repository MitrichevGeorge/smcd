#!/usr/bin/env python3
import os
import curses
import sys
import tempfile

def get_folders():
    return [f for f in sorted(os.listdir('.')) if os.path.isdir(f)]

def draw_menu(stdscr, folders, selected_idx, filter_text, scroll):
    stdscr.clear()
    h, w = stdscr.getmaxyx()

    stdscr.addstr(0, 0, f"Текущая директория: {os.getcwd()}"[:w-1])
    stdscr.addstr(1, 0, f"Фильтр: {filter_text}"[:w-1])
    stdscr.addstr(2, 0, "↑↓/Shift+↑↓ навигация | Enter войти | Del назад | Tab выбрать"[:w-1])

    visible_height = h - 4

    if selected_idx < scroll:
        scroll = selected_idx
    elif selected_idx >= scroll + visible_height:
        scroll = selected_idx - visible_height + 1

    for idx, folder in enumerate(folders[scroll:scroll + visible_height]):
        y = idx + 4
        if idx + scroll == selected_idx:
            stdscr.attron(curses.color_pair(1))
            stdscr.addstr(y, 0, folder[:w-3])
            stdscr.attroff(curses.color_pair(1))
        else:
            stdscr.addstr(y, 0, folder[:w-3])

    if len(folders) > visible_height and w > 2:
        bar_height = max(1, int(visible_height * visible_height / len(folders)))
        bar_start = int(visible_height * scroll / len(folders))
        for i in range(visible_height):
            if bar_start <= i < bar_start + bar_height:
                stdscr.addstr(i + 4, w-2, '█')
            else:
                stdscr.addstr(i + 4, w-2, '|')

    stdscr.refresh()
    return scroll

def run(stdscr):
    curses.curs_set(0)
    curses.init_pair(1, curses.COLOR_BLACK, curses.COLOR_CYAN)
    stdscr.keypad(True)

    folders = get_folders()
    filter_text = ""
    selected_idx = 0
    scroll = 0
    chosen_path = None

    while True:
        filtered = [f for f in folders if f.startswith(filter_text)]
        if not filtered:
            filtered = ["<no match>"]

        scroll = draw_menu(stdscr, filtered, selected_idx, filter_text, scroll)
        key = stdscr.getch()

        if key == curses.KEY_UP:
            selected_idx = max(0, selected_idx - 1)
        elif key == curses.KEY_DOWN:
            selected_idx = min(len(filtered) - 1, selected_idx + 1)
        elif key == curses.KEY_SR:  # Shift+Up
            selected_idx = max(0, selected_idx - 5)
        elif key == curses.KEY_SF:  # Shift+Down
            selected_idx = min(len(filtered) - 1, selected_idx + 5)
        elif key in (curses.KEY_ENTER, 10, 13):
            choice = filtered[selected_idx]
            if choice != "<no match>":
                os.chdir(choice)
                folders = get_folders()
                filter_text = ""
                selected_idx = 0
                scroll = 0
        elif key == curses.KEY_DC:  # Delete
            os.chdir("..")
            folders = get_folders()
            filter_text = ""
            selected_idx = 0
            scroll = 0
        elif key == 9:  # Tab
            choice = filtered[selected_idx]
            if choice != "<no match>":
                chosen_path = os.path.abspath(choice)
            else:
                chosen_path = os.getcwd()
            break
        elif key == 27:  # ESC
            break
        elif key in (curses.KEY_BACKSPACE, 127, 8):
            filter_text = filter_text[:-1]
            selected_idx = 0
            scroll = 0
        elif 32 <= key <= 126:
            filter_text += chr(key)
            selected_idx = 0
            scroll = 0

    return chosen_path

if __name__ == "__main__":
    path = curses.wrapper(run)
    if path:
        with open("/tmp/smcd_path", "w") as f:
            f.write(path)

