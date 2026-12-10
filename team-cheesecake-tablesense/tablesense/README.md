# TableSense AI

**Built by Team Cheesecake**

Smart waiting, service and occupancy management for **cafes, hospitals, schools and colleges, shops and banks**, using the CCTV cameras they already have. It runs in the browser: no server, no Python needed for the main demo.

## One engine, every sector

Use the **Venue** menu at the top. The engine only knows zones, people and timers; the venue type renames them and sets sensible alert rules (all editable):

| Venue | Zone | Person | Staff | Default alert |
|---|---|---|---|---|
| Cafe / Restaurant (demo) | Table | Guest | Waiter | No waiter after 5 min, not cleaned after 3 min |
| Hospital / Clinic | Bay (bed) | Patient | Nurse | No nurse after 10 min, bay turnover after 15 min |
| School / College / Library | Desk | Student | Staff member | No staff after 5 min |
| Shop / Bank / Office | Counter | Customer | Cashier | Not served after 3 min |
| Other (generic) | Zone | Person | Staff member | No staff after 5 min |

Hospital use is decision support for staff only. It counts people and never identifies them. The thresholds are demo defaults, not clinical standards.

## What it shows (cafe wording)

- **Green** = table free, **red** = guests seated, **amber** = guests left, needs cleaning
- For every seated table: **how many guests are sitting**, **what time they sat down**, **how long they have been seated** and **how long they have waited for a waiter** (it turns into "came after mm:ss" when the waiter arrives)
- **Staff alert** when a zone waits longer than your rule (default 5 min), **cleaning alert** when a vacated table stays dirty (default 3 min). Both are editable in the Setup card.
- **Waiting area**: draw a box where guests queue and see how many are waiting and for how long
- **Analytics** built from what the AI actually saw: guests per hour, average waiter response, average time at table, busiest hours, staffing suggestion
- **Waiters are never counted as guests** (guest roster + optional uniform colour)

## Two ways to feed it

| Tab | Use it for |
|---|---|
| **Live camera** | A laptop/USB webcam or phone-as-webcam, or any IP / CCTV camera (see SETUP.md) |
| **Uploaded video** | Drop in any recorded CCTV footage (mp4, webm, mov). You can also save your presentation video once and play it in one click |
| **Demo** | A built-in animated 2D cafe that runs through the same engine (about 90 seconds, shortened timings). Needs no camera or video |

There is no simulation and no speed multiplier: everything runs in real time on the real video or camera. The AI is TensorFlow.js COCO-SSD running in your browser; the first run downloads the model (about 10 MB), so it needs internet once.

## How it works

```
camera / video -> person detection -> tracking -> your table boxes -> state machine -> dashboard
```

| Signal | How it is detected |
|---|---|
| Guests seated | A tracked person's feet stay inside a table box for 8 s |
| Guest count | Roster of people who sat down (party joins within 30 s count), smoothed over 1.5 s |
| Waiter visit | A staff person (not on the roster, or in the uniform colour) is at the table for 4 s |
| Guests left | No guest at the table for 30 s: table becomes "needs cleaning" |
| Table cleaned | Someone works at the dirty table 10 s+, then steps away |
| Sat without cleaning | A non-uniform person stays on a dirty table 150 s+: treated as new guests |

## Known limitations (be upfront with judges)

- COCO-SSD is a small model: it can miss people who are far away, hidden, or in poor light. A high camera angle works best. Not yet tested on real restaurant footage in our sandbox.
- Waiter vs guest relies on the roster and the optional uniform colour. Pick the uniform colour for best results. A waiter who stands at a table within the first 30 s of a seating (without uniform colour) can be counted as a guest.
- Tables are drawn by hand per camera or video (saved on this computer for next time).
- Keep the browser tab open and visible: browsers slow down background tabs.
- Analytics are saved in this browser only. "Load sample week" fills the heatmap with clearly labelled sample data.
- Privacy: only counts and timers are kept. No faces are stored or identified, and video never leaves your computer.

## Files

```
index.html          the whole dashboard (single file, no build step)
backend/relay.py    optional: turns an RTSP / USB / file camera into a stream the browser can read
backend/requirements.txt
SETUP.md            step-by-step guide
presentation/       slide text + flow and tech-stack diagrams (PNG)
```

## 2-minute demo script

0. "We are Team Cheesecake, and this is TableSense AI."
1. Problem: restaurants lose money when tables sit idle, uncleaned or ignored.
1b. Show the **Venue** menu: Cafe now, Hospital / Education / Shop ready.
2. **Demo** tab: the animated 2D cafe plays by itself. Switch the Venue menu to show other sectors.
2b. **Uploaded video**: drop in CCTV footage, draw the tables, press Start AI.
3. Point at a table card: "2 guests, seated 03:10, waiter has not come yet".
4. Show an alert and press *Notify staff*.
5. **Analytics**: busiest hours and the staffing suggestion.
6. **Live camera**: connect a camera and show the same thing live.
7. Close: "No new hardware. It runs on the cameras you already own."
