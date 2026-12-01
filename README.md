# Data Structures and Algorithms in Python

Two projects that apply classic data structures and algorithms to simulated systems, written in Python with object-oriented design.

| Project | What it simulates | Main data structures and algorithms |
|---|---|---|
| [Firewolf Browser System](firewolf-browser-system/) | A web browser: navigation history, downloads, saved passwords, nested pages | Stacks, queues, linked lists, hash tables with resizing, binary search, BFS, iterators |
| [Campus Exploration System](campus-exploration-system/) | A campus modelled as a graph: locations, routes, rewards, player leaderboards | Binary search tree, max heap, hash table (separate chaining), merge sort, greedy search, recursion |

Each folder has its own README with the features of every module.

## Highlights

- **Choosing the right structure:** rewards that change often are kept in a max heap, so taking the best one and updating one both cost O(log n), instead of re-sorting the whole list each time.
- **Range and Top-K queries:** locations are stored in a binary search tree, so a score range or the top K locations can be found without scanning every location.
- **Merging rankings:** two leaderboards are combined with merge sort.
- **Graph search:** greedy exploration with a stamina limit, and a recursive search for the longest path reward.

## Repository structure

```text
Data-Structures-and-Algorithms/
├── firewolf-browser-system/
│   ├── navigation_manager.py
│   ├── download_manager.py
│   ├── password_manager.py
│   └── page_manager.py
└── campus-exploration-system/
    ├── campus.py
    ├── exploration.py
    ├── leaderboard.py
    ├── location_manager.py
    ├── reward_seeker.py
    └── reward_structure.py
```

## Note

This repository contains only the modules I implemented. The supporting data structure library and test framework were provided by the course and are not included, so the code is here to read rather than to run as is.

## Tools

Python 3, object-oriented programming, Git
