import csv
import os
import random
from datetime import datetime, timedelta
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter

random.seed(42)

OUTPUT_DIR = os.path.dirname(os.path.abspath(__file__))

BASE_DATE = datetime(2026, 11, 25)

# Smart EV's 2 real cluster hubs in Gurugram (GGN) & Delhi-GGN border
HUBS = ["Kapashera (GGN)", "Gurugram Main (GGN)"]

INDIAN_NAMES = [
    "Amit Kumar", "Rahul Verma", "Suresh Yadav", "Vikramjeet Singh", "Deepak Sharma",
    "Manoj Tiwari", "Rajesh Kumar", "Sonu Yadav", "Anil Chauhan", "Pankaj Mishra",
    "Rakesh Gupta", "Sanjay Rawat", "Karan Singh", "Neeraj Kashyap", "Dinesh Pal",
    "Mohit Thakur", "Vinod Solanki", "Praveen Maurya", "Tarun Bisht", "Arjun Chauhan",
    "Rameshwar Das", "Harishankar Patel", "Kuldeep Rana", "Ajay Baisla", "Naveen Hooda",
    "Kamal Kishore", "Mukesh Saini", "Pawan Lohia", "Ravinder Sehrawat", "Ashok Negi",
    "Jitendra Nagar", "Sunil Tanwar", "Lalit Chauhan", "Nitin Bhardwaj", "Yogesh Panwar",
    "Satish Kaushik", "Gaurav Malik", "Sachin Dabas", "Pradeep Tomar", "Vikas Ahlawat",
    "Shailesh Gautam", "Rohit Bansal", "Mandeep Gill", "Tushar Khatri", "Umesh Joshi",
    "Rinku Prajapati", "Hemant Rawal", "Narendra Bhati", "Lokesh Solanki", "Ankit Yadav"
]


def phone_number(idx):
    prefixes = ["98", "99", "97", "96", "93", "88", "87", "78"]
    return f"+91-{random.choice(prefixes)}{81000000 + idx * 13729 % 89999999:08d}"


# --- 1. DRIVER ROSTER (50 drivers: Kapashera (GGN) 30, Gurugram Main (GGN) 20) ---
drivers = []

hub_driver_specs = {
    "Kapashera (GGN)": [
        # 30 drivers: 29 Active, 1 Inactive (1d), strong collections & high demand near border/Udyog Vihar
        *([("Active", 0, 0)] * 26),
        ("Active", 1, 380),
        ("Active", 2, 760),
        ("Active", 1, 410),
        ("Inactive", 2, 900),
    ],
    "Gurugram Main (GGN)": [
        # 20 drivers: 12 Active, 5 Inactive, 3 Churned -> High churn + Severe Revenue Leakage!
        *([("Active", 0, 0)] * 9),
        ("Active", 2, 750),
        ("Active", 4, 1500),
        ("Active", 5, 1950),
        ("Inactive", 6, 2300),
        ("Inactive", 7, 2900),
        ("Inactive", 9, 3850),    # Sonu Yadav
        ("Inactive", 11, 5100),   # Rajesh Kumar (still holds rented scooter)
        ("Inactive", 14, 6450),   # Vikramjeet Singh (still holds rented scooter)
        ("Churned", 12, 2600),
        ("Churned", 15, 3100),
        ("Churned", 18, 3450),
    ],
}

driver_idx = 0
active_drivers_by_hub = {h: [] for h in HUBS}
delinquent_assigned_drivers_by_hub = {h: [] for h in HUBS}

for hub in HUBS:
    specs = hub_driver_specs[hub]
    for status, days_inactive, dues in specs:
        driver_idx += 1
        d_id = f"DRV-{1000 + driver_idx}"
        name = INDIAN_NAMES[driver_idx - 1]

        # Ensure memorable recurring names for delinquent recovery demo
        if hub == "Gurugram Main (GGN)" and days_inactive == 14:
            name = "Vikramjeet Singh"
        elif hub == "Gurugram Main (GGN)" and days_inactive == 11:
            name = "Rajesh Kumar"
        elif hub == "Gurugram Main (GGN)" and days_inactive == 9:
            name = "Sonu Yadav"

        join_days_ago = random.randint(45, 290)
        join_date = (BASE_DATE - timedelta(days=join_days_ago)).strftime("%Y-%m-%d")
        last_ride = (BASE_DATE - timedelta(days=days_inactive)).strftime("%Y-%m-%d")

        drivers.append({
            "driver_id": d_id,
            "name": name,
            "phone": phone_number(driver_idx),
            "hub": hub,
            "status": status,
            "join_date": join_date,
            "last_ride_date": last_ride,
            "outstanding_dues_inr": dues,
            "days_inactive": days_inactive,
        })
        if status == "Active":
            active_drivers_by_hub[hub].append(d_id)
        elif hub == "Gurugram Main (GGN)" and status == "Inactive" and days_inactive >= 11:
            delinquent_assigned_drivers_by_hub[hub].append(d_id)


# --- 2. FLEET INVENTORY (80 scooters: Kapashera (GGN) 45, Gurugram Main (GGN) 35) ---
fleet_specs = {
    "Kapashera (GGN)": [
        # 45 total: 38 Rented (84.4%!), 2 Idle (4.4%), 3 Charging, 2 Repair -> Demand starved!
        *([("Rented", (78, 97), 0)] * 38),
        ("Idle", (88, 94), 1),
        ("Idle", (85, 92), 1),
        ("Charging", (78, 86), 0),
        ("Charging", (81, 89), 0),
        ("Charging", (76, 84), 0),
        ("Repair", (72, 79), 2),
        ("Repair", (70, 77), 3),
    ],
    "Gurugram Main (GGN)": [
        # 35 total: 17 Rented (2 held by overdue inactive drivers!), 12 Idle (34.3%!), 2 Charging, 4 Repair (low battery health!)
        *([("Rented", (75, 95), 0)] * 15),
        ("Rented", (76, 84), 11),  # Still assigned to Rajesh Kumar (11d overdue)
        ("Rented", (73, 81), 14),  # Still assigned to Vikramjeet Singh (14d overdue)
        *([("Idle", (84, 96), 4)] * 7),
        *([("Idle", (80, 91), 6)] * 5),
        ("Charging", (79, 88), 0),
        ("Charging", (82, 90), 0),
        ("Repair", (61, 65), 5),
        ("Repair", (63, 67), 6),
        ("Repair", (65, 68), 4),
        ("Repair", (71, 76), 3),
    ],
}

plate_prefixes = {
    "Kapashera (GGN)": "DL-09-EV",
    "Gurugram Main (GGN)": "HR-26-EV",
}

fleet = []
vehicle_counter = 0

for hub in HUBS:
    specs = fleet_specs[hub]
    assigned_pool = list(active_drivers_by_hub[hub])
    delinquent_pool = list(delinquent_assigned_drivers_by_hub[hub])

    for status, bat_range, days_ago in specs:
        vehicle_counter += 1
        plate_num = 1000 + (vehicle_counter * 73) % 8900
        v_id = f"{plate_prefixes[hub]}-{plate_num}"

        driver_assigned = ""
        if status == "Rented":
            if days_ago >= 10 and delinquent_pool:
                driver_assigned = delinquent_pool.pop(0)
            elif assigned_pool:
                driver_assigned = assigned_pool.pop(0)
            else:
                driver_assigned = random.choice(active_drivers_by_hub[hub])

        bat = random.randint(bat_range[0], bat_range[1])
        odo = random.randint(6500, 28500) if bat >= 70 else random.randint(29000, 46000)
        last_rented = (BASE_DATE - timedelta(days=days_ago)).strftime("%Y-%m-%d")

        fleet.append({
            "vehicle_id": v_id,
            "hub": hub,
            "status": status,
            "driver_assigned": driver_assigned,
            "battery_health_pct": bat,
            "odometer_km": odo,
            "last_rented_date": last_rented,
        })


# --- 3. HUB METRICS (7 days x 2 hubs = 14 rows) ---
metrics = []

day7_actuals = {}
for hub in HUBS:
    h_fleet = [v for v in fleet if v["hub"] == hub]
    h_drivers = [d for d in drivers if d["hub"] == hub]
    day7_actuals[hub] = {
        "total_fleet": len(h_fleet),
        "rented_out": sum(1 for v in h_fleet if v["status"] == "Rented"),
        "idle": sum(1 for v in h_fleet if v["status"] == "Idle"),
        "under_repair": sum(1 for v in h_fleet if v["status"] == "Repair"),
        "charging": sum(1 for v in h_fleet if v["status"] == "Charging"),
        "drivers_active": sum(1 for d in h_drivers if d["status"] == "Active"),
        "drivers_inactive": sum(1 for d in h_drivers if d["status"] in ("Inactive", "Churned")),
        "pending_dues_inr": sum(d["outstanding_dues_inr"] for d in h_drivers),
    }

trajectories = {
    "Kapashera (GGN)": {
        "rented": [36, 37, 38, 37, 39, 38, day7_actuals["Kapashera (GGN)"]["rented_out"]],
        "idle": [3, 2, 1, 2, 1, 2, day7_actuals["Kapashera (GGN)"]["idle"]],
        "repair": [3, 3, 2, 3, 2, 2, day7_actuals["Kapashera (GGN)"]["under_repair"]],
        "rev_per_scooter": 395,
        "dues_trend": [1900, 2100, 1850, 2300, 2050, 2200, day7_actuals["Kapashera (GGN)"]["pending_dues_inr"]],
        "active_drv": [29, 29, 30, 30, 29, 29, day7_actuals["Kapashera (GGN)"]["drivers_active"]],
        "inactive_drv": [1, 1, 0, 0, 1, 1, day7_actuals["Kapashera (GGN)"]["drivers_inactive"]],
    },
    "Gurugram Main (GGN)": {
        # Clear 7-day deterioration: rented drops 25 -> 17, idle rises 5 -> 12, dues climb to Rs.33,950!
        "rented": [25, 24, 22, 21, 19, 18, day7_actuals["Gurugram Main (GGN)"]["rented_out"]],
        "idle": [5, 6, 8, 9, 10, 11, day7_actuals["Gurugram Main (GGN)"]["idle"]],
        "repair": [3, 3, 3, 3, 4, 4, day7_actuals["Gurugram Main (GGN)"]["under_repair"]],
        "rev_per_scooter": 405,
        "dues_trend": [16500, 19200, 22400, 25800, 28900, 31400, day7_actuals["Gurugram Main (GGN)"]["pending_dues_inr"]],
        "active_drv": [17, 16, 15, 14, 13, 13, day7_actuals["Gurugram Main (GGN)"]["drivers_active"]],
        "inactive_drv": [3, 4, 5, 6, 7, 7, day7_actuals["Gurugram Main (GGN)"]["drivers_inactive"]],
    },
}

for d_offset in range(6, -1, -1):
    date_str = (BASE_DATE - timedelta(days=d_offset)).strftime("%Y-%m-%d")
    day_idx = 6 - d_offset
    for hub in HUBS:
        traj = trajectories[hub]
        rented = traj["rented"][day_idx]
        paying_rented = rented - 2 if hub == "Gurugram Main (GGN)" else rented
        rev = paying_rented * traj["rev_per_scooter"] + random.randint(-150, 200)

        metrics.append({
            "date": date_str,
            "hub": hub,
            "total_fleet": day7_actuals[hub]["total_fleet"],
            "rented_out": rented,
            "idle": traj["idle"][day_idx],
            "under_repair": traj["repair"][day_idx],
            "revenue_collected_inr": rev,
            "pending_dues_inr": traj["dues_trend"][day_idx],
            "drivers_active": traj["active_drv"][day_idx],
            "drivers_inactive": traj["inactive_drv"][day_idx],
        })


# --- 4. DAILY BRIEFINGS HEADERS ---
briefing_headers = [
    "date",
    "generated_at",
    "trigger_source",
    "focus_hub",
    "overall_health_status",
    "executive_summary",
    "red_alerts",
    "rebalancing_opportunities",
    "revenue_leakage",
    "hub_ranking",
    "action_items",
]


def write_csv(filename, headers, rows):
    path = os.path.join(OUTPUT_DIR, filename)
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=headers)
        writer.writeheader()
        for r in rows:
            writer.writerow(r)
    return path


fleet_headers = list(fleet[0].keys())
driver_headers = list(drivers[0].keys())
metrics_headers = list(metrics[0].keys())

write_csv("Fleet Inventory.csv", fleet_headers, fleet)
write_csv("Driver Roster.csv", driver_headers, drivers)
write_csv("Hub Metrics.csv", metrics_headers, metrics)
write_csv("Daily Briefings.csv", briefing_headers, [])


# --- 5. BUILD SINGLE MULTI-TAB EXCEL WORKBOOK ---
wb = openpyxl.Workbook()
wb.remove(wb.active)

header_fill = PatternFill(start_color="0F172A", end_color="0F172A", fill_type="solid")
header_font = Font(color="FFFFFF", bold=True, size=11)

tabs = [
    ("Fleet Inventory", fleet_headers, fleet),
    ("Driver Roster", driver_headers, drivers),
    ("Hub Metrics", metrics_headers, metrics),
    ("Daily Briefings", briefing_headers, []),
]

for tab_name, headers, rows in tabs:
    ws = wb.create_sheet(title=tab_name)
    ws.append(headers)
    for col_idx in range(1, len(headers) + 1):
        cell = ws.cell(row=1, column=col_idx)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center", vertical="center")

    for r in rows:
        ws.append([r[h] for h in headers])

    for col_idx, h in enumerate(headers, start=1):
        max_len = max([len(str(h))] + [len(str(r[h])) for r in rows[:45]])
        ws.column_dimensions[get_column_letter(col_idx)].width = min(max_len + 4, 36)

    ws.freeze_panes = "A2"

xlsx_path = os.path.join(OUTPUT_DIR, "SmartE_Multi_Hub_Ops_Data.xlsx")
wb.save(xlsx_path)

print("=== Smart EV 2-Hub (GGN) Dummy Data Generated ===")
print(f"Workbook: {xlsx_path}")
print(f"Fleet Inventory: {len(fleet)} scooters | Driver Roster: {len(drivers)} drivers | Hub Metrics: {len(metrics)} rows")
for h, s in day7_actuals.items():
    idle_pct = round(s["idle"] / s["total_fleet"] * 100, 1)
    rent_pct = round(s["rented_out"] / s["total_fleet"] * 100, 1)
    print(f"  {h:22s} | Fleet:{s['total_fleet']:2d} | Rented:{s['rented_out']:2d} ({rent_pct:4.1f}%) | Idle:{s['idle']:2d} ({idle_pct:4.1f}%) | Repair:{s['under_repair']:2d} | Pending Dues: Rs.{s['pending_dues_inr']}")
