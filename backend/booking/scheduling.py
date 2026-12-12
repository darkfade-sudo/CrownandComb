import random
import string
from datetime import datetime, date, timedelta, time
from django.utils import timezone
from .models import SiteInfo, OpeningHour, Appointment, Stylist

def normalize_phone(phone_str):
    if not phone_str:
        return ""
    digits = "".join([c for c in phone_str if c.isdigit()])
    if len(digits) >= 9:
        return digits[-9:]
    return digits

def phones_match(p1, p2):
    n1 = normalize_phone(p1)
    n2 = normalize_phone(p2)
    if not n1 or not n2:
        return False
    return n1 == n2

def make_code():
    chars = string.ascii_uppercase + string.digits
    while True:
        code = "".join(random.choices(chars, k=6))
        if not Appointment.objects.filter(code=code).exists():
            return code

def get_buffer():
    sinfo = SiteInfo.objects.first()
    if sinfo:
        return sinfo.buffer_minutes
    return 10

def time_to_minutes(t):
    return t.hour * 60 + t.minute

def minutes_to_time(m):
    h = (m // 60) % 24
    minute = m % 60
    return time(hour=h, minute=minute)

def add_minutes(t, mins):
    total = time_to_minutes(t) + mins
    return minutes_to_time(total)

def intervals_overlap(start1, end1, start2, end2):
    return max(start1, start2) < min(end1, end2)

def get_availability(target_date_str, service_ids, stylist_param):
    try:
        dt = datetime.strptime(target_date_str, "%Y-%m-%d").date()
    except Exception:
        return None, "Malformed date"

    now_local = timezone.localtime(timezone.now())
    today_date = now_local.date()

    if dt < today_date:
        return None, "Date is in the past"
    if (dt - today_date).days > 60:
        return None, "Date is more than 60 days ahead"

    if not service_ids:
        return None, "No valid services given"

    from .models import Service
    services = list(Service.objects.filter(id__in=service_ids, active=True))
    if len(services) != len(service_ids):
        return None, "Some services are invalid"

    total_duration = sum([s.duration for s in services])
    total_price = sum([s.price for s in services])
    buffer = get_buffer()
    need = total_duration + buffer
    slot_step = 30

    weekday = dt.weekday()
    oh = OpeningHour.objects.filter(weekday=weekday).first()
    if not oh or oh.closed or not oh.opens or not oh.closes:
        return {
            "date": target_date_str,
            "duration": total_duration,
            "total_price": float(total_price),
            "open": False,
            "slots": []
        }, None

    opens_min = time_to_minutes(oh.opens)
    closes_min = time_to_minutes(oh.closes)

    all_stylists = list(Stylist.objects.filter(active=True))
    eligible_stylists = []
    for st in all_stylists:
        off_list = [int(x.strip()) for x in st.off_days.split(",") if x.strip().isdigit()]
        if weekday in off_list:
            continue
        st_serv_ids = set(st.services.values_list('id', flat=True))
        if all(sid in st_serv_ids for sid in service_ids):
            eligible_stylists.append(st)

    if not eligible_stylists:
        return {
            "date": target_date_str,
            "duration": total_duration,
            "total_price": float(total_price),
            "open": True,
            "slots": []
        }, None

    target_stylist = None
    if stylist_param and stylist_param != "any":
        try:
            st_id = int(stylist_param)
            target_stylist = next((st for st in eligible_stylists if st.id == st_id), None)
            if not target_stylist:
                return None, "Stylist is unknown or ineligible"
        except Exception:
            return None, "Stylist is unknown"

    check_stylists = [target_stylist] if target_stylist else eligible_stylists

    appointments = Appointment.objects.filter(appt_date=dt, status="confirmed")
    stylist_appts = {}
    for st in check_stylists:
        appts_for_st = []
        for appt in appointments.filter(stylist=st):
            astart = time_to_minutes(appt.start_time)
            aend = astart + appt.duration + get_buffer()
            appts_for_st.append((astart, aend))
        stylist_appts[st.id] = appts_for_st

    now_min = time_to_minutes(now_local.time()) if dt == today_date else -1

    slots = []
    current_min = opens_min
    while current_min + need <= closes_min:
        if dt == today_date and current_min < now_min + 30:
            current_min += slot_step
            continue

        slot_start_time = minutes_to_time(current_min)
        slot_end_min = current_min + need

        free_stylist_ids = []
        for st in check_stylists:
            busy = False
            for (astart, aend) in stylist_appts[st.id]:
                if intervals_overlap(current_min, slot_end_min, astart, aend):
                    busy = True
                    break
            if not busy:
                free_stylist_ids.append(st.id)

        if free_stylist_ids:
            slots.append({
                "time": slot_start_time.strftime("%H:%M"),
                "stylist_ids": free_stylist_ids
            })

        current_min += slot_step

    return {
        "date": target_date_str,
        "duration": total_duration,
        "total_price": float(total_price),
        "open": True,
        "slots": slots
    }, None

def assign_stylist_for_slot(dt, slot_time_str, service_ids, stylist_param):
    avail, err = get_availability(dt.strftime("%Y-%m-%d"), service_ids, stylist_param)
    if err or not avail or not avail["open"]:
        return None, "That time is no longer available"

    slot_obj = next((s for s in avail["slots"] if s["time"] == slot_time_str), None)
    if not slot_obj:
        return None, "That time is no longer available"

    free_ids = slot_obj["stylist_ids"]
    if not free_ids:
        return None, "That time is no longer available"

    if stylist_param and stylist_param != "any":
        try:
            st_id = int(stylist_param)
            if st_id in free_ids:
                return Stylist.objects.get(id=st_id), None
        except Exception:
            pass
        return None, "That time is no longer available"

    # fewest confirmed appointments that day, ties lowest id
    appts_today = Appointment.objects.filter(appt_date=dt, status="confirmed", stylist_id__in=free_ids)
    counts = {sid: 0 for sid in free_ids}
    for a in appts_today:
        if a.stylist_id in counts:
            counts[a.stylist_id] += 1

    sorted_stylists = sorted(free_ids, key=lambda sid: (counts[sid], sid))
    chosen_id = sorted_stylists[0]
    return Stylist.objects.get(id=chosen_id), None

def next_free():
    now_local = timezone.localtime(timezone.now())
    today_date = now_local.date()

    from .models import Service
    services = list(Service.objects.filter(active=True).order_by('duration'))
    if not services:
        return {"available": False}

    shortest_service = services[0]
    s_ids = [shortest_service.id]

    for day_offset in range(7):
        check_date = today_date + timedelta(days=day_offset)
        date_str = check_date.strftime("%Y-%m-%d")
        avail, err = get_availability(date_str, s_ids, "any")
        if err or not avail or not avail["open"]:
            continue
        slots = avail["slots"]
        if slots:
            first_slot = slots[0]
            f_time = first_slot["time"]
            f_stylist_ids = first_slot["stylist_ids"]
            if f_stylist_ids:
                st = Stylist.objects.filter(id=f_stylist_ids[0]).first()
                if st:
                    return {
                        "available": True,
                        "date": date_str,
                        "time": f_time,
                        "stylist": {"id": st.id, "name": st.name}
                    }

    return {"available": False}
