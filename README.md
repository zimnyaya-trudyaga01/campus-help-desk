# Campus Help Desk

A local ticket board for a university IT help desk, built with Python, Flask,
HTML, CSS, and SQLite. Tickets have a category and move through Open,
In progress, and Resolved.

## Run locally

Open this folder in PowerShell with Python 3 installed.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m flask --app app run
```

Open [the local ticket board](http://127.0.0.1:5000/). The first run creates
`instance/tickets.sqlite` automatically. Tickets are kept between restarts.
This single-user demo is designed for local use and has no sign-in screen.

## Try the interface

![Ticket creation form and three sample tickets in different statuses](docs/ticket-board.png)

1. In **New ticket**, enter **Wi-Fi drops in Room 204**, choose **Wi-Fi**,
   and add a short description. Click **Create ticket**. The ticket appears
   in the board with the **Open** status.
2. On the ticket, choose **In progress** and click **Save status**.
3. Filter by **In progress** and **Wi-Fi** to find the ticket.
4. Change its status to **Resolved**, then apply the **Resolved** filter.
