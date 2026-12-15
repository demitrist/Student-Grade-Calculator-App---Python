# Student Grade Calculator

A Python desktop application that calculates final student grades using the
official Eduvos assessment weighting (10/20/50/20). Built as a university
project for my BSc IT: Software Engineering at Eduvos.

Lecturers can capture, search, update and delete student marks through a
Tkinter interface, with results stored in CSV files.

## Features

- **Official weighting:** final marks are calculated with the Eduvos
  10/20/50/20 weighting.
- **Full record management:** capture, search, update and delete student marks.
- **Threaded bulk recalculation:** recalculates many records in the background
  so the interface stays responsive.
- **Defensive validation:** invalid input is rejected, and a missing or damaged
  data file never crashes the app.
- **Tested:** 23 automated unit tests covering normal use and edge cases such as
  blank marks, duplicates and missing files.

## Project structure

The code is split into three modules, keeping responsibilities separate:

| Module | Responsibility |
| ------ | -------------- |
| Data | Reading and writing the CSV records |
| Grading | Applying the weighting and calculating results |
| GUI | The Tkinter interface |

## Built with

Python · Tkinter · CSV · threading · unittest

## Screenshots

<img width="406" height="200" alt="image" src="https://github.com/user-attachments/assets/530370b3-172c-4ad5-b421-068d3d42e926" />

